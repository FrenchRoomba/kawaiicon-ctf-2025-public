import io
import os
import secrets
import shutil
import subprocess
from pathlib import Path
from typing import Annotated

from litestar import Litestar, get, MediaType, post
from litestar.params import Body
from litestar.datastructures import UploadFile
from pydantic import BaseModel, ConfigDict
from litestar.enums import RequestEncodingType
from magika import Magika

m = Magika()


class FileUploadFormData(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    file: UploadFile | None


def exec_function(file_path: str | Path) -> str:
    file_path = str(file_path)
    try:
        print(f"Executing {file_path}")
        shell = subprocess.run(file_path, shell=True, capture_output=True)
        return shell.stdout.decode()
    except Exception as e:
        return f"Server threw {e.__class__.__name__}"


def is_filename_allowed(filename: str) -> bool:
    return (
        "." in filename
        and filename.count(".") == 1
        and filename.split(".", 1)[1].lower() in {"png", "jpg", "jpeg", "zip", "svg"}
    )


@get("/", name="index", media_type=MediaType.HTML)
async def get_file_upload() -> str:
    return """
    <!doctype html>
    <title>Upload File</title>
    <h1>Upload File</h1>
    <form method=post enctype=multipart/form-data>
      <input type=file name=file>
      <input type=submit value=Upload>
    </form>
    """


@post("/", media_type=MediaType.TEXT)
async def post_file_upload(
    data: Annotated[
        FileUploadFormData, Body(media_type=RequestEncodingType.MULTI_PART)
    ],
) -> str:
    file = data.file
    file_data: bytes = await file.read()
    if is_filename_allowed(file.filename) is False:
        return "File name not allowed!"

    res = m.identify_bytes(file_data)
    file_ext = file.filename.rsplit(".", 1)[1].lower()
    if file_ext not in res.output.extensions:
        return "Invalid file extension!"

    filename = secrets.token_urlsafe(4) + "." + file_ext
    upload_folder = Path(os.getcwd()) / "uploads"
    if upload_folder.exists():
        shutil.rmtree(upload_folder)

    upload_folder.mkdir(exist_ok=True)
    original_file_path = upload_folder / filename

    with open(original_file_path, "wb") as f:
        f.write(file_data)

    if filename.endswith(".zip"):
        # Unzip the files and delete the zip itself
        subprocess.run(["unzip", original_file_path, "-d", "uploads"])
        Path(original_file_path).unlink()
        output = io.StringIO()
        output.write("Output per line is per file\n")
        for unziped_file in upload_folder.rglob("*"):
            file_ext = unziped_file.name.rsplit(".", 1)[1].lower()
            if is_filename_allowed(unziped_file.name) is False:
                return f"File name `{unziped_file.name}` not allowed!"
            res = m.identify_bytes(unziped_file.read_bytes())
            if file_ext not in res.output.extensions:
                return "Invalid file extension!"

            exec_result = exec_function(str(unziped_file.absolute()))
            output.write(f"File `{unziped_file}` returned `{exec_result}`\n")

        return output.getvalue()

    else:
        return exec_function(original_file_path)


app = Litestar([get_file_upload, post_file_upload])

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", reload=True)
