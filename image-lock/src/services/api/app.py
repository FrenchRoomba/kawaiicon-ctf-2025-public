from fastapi import FastAPI, UploadFile, HTTPException
from typing import Optional
from PIL import Image
from facenet_pytorch import InceptionResnetV1
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import torch
import os
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

EXPECTED_SIZE = (112, 112)

class UnlockResponse(BaseModel):
    similarity: float
    required: float
    flag: Optional[str] = None

# Allow the pytorch device to be set, for theoretical GPU support
device = os.getenv('TORCH_DEVICE')

model_file = os.getenv('TORCH_FILE', default='/app/model/20180402-114759-vggface2.pt')
target_image =  os.getenv('TARGET_IMG', default='/app/model/target.jpeg')
flag = os.getenv('FLAG')
threshold = float(os.getenv('THRESHOLD', 0.99))

model = InceptionResnetV1()
state_dict = torch.load(model_file)
model.load_state_dict(state_dict, strict=False)
model = model.eval().to(device)

def get_image(path):
    img = Image.open(path)
    imgdata = np.array(img).astype(np.uint8)
    return imgdata

def embed(imgdata):
    imgdata = np.array(imgdata).astype(np.float32)
    imgdata = torch.from_numpy(imgdata).permute(2, 0, 1).unsqueeze(0).to(device)

    # Calculate embedding (unsqueeze to add batch dimension)
    with torch.no_grad():
        embedding = model(imgdata).to('cpu').detach().numpy()
    return embedding

# Find the embedding which we will compare everything submitted against
target_embedding = embed(get_image(target_image))

# APP

torch.set_num_threads(1)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
)

@app.get("/")
def index():
    return "OK"

@app.post("/unlock")
def read_item(image: UploadFile):
    if image is None:
        raise HTTPException(status_code=400, detail="Image missing")
    img = Image.open(image.file)
    if img.size == EXPECTED_SIZE:
        embedding = embed(img)
        similarity = cosine_similarity(target_embedding, embedding)[0,0]

        result = UnlockResponse(similarity=similarity, required=threshold)
        if similarity >= threshold:
            result.flag = flag
        return result
    else:
        raise HTTPException(status_code=400, detail="Image dimensions must be 112x112")
