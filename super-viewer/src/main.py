import io
import os
import secrets
import shutil
import subprocess
from pathlib import Path
from typing import Annotated, List

from pydantic import BaseModel, ConfigDict
from pydantic_core import from_json

from litestar import Litestar, get, MediaType, post, Request, Response
import litestar.static_files
from litestar.params import Body
from litestar.datastructures import UploadFile
from litestar.enums import RequestEncodingType
from litestar.contrib.jinja import JinjaTemplateEngine
from litestar.template.config import TemplateConfig
from litestar.response import Template
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR

class FileUploadFormData(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    file: UploadFile | None

class SuperheroStats(BaseModel):
    civilian_name: str
    hero_name: str
    pronouns: str
    strength: int
    speed: int
    durability: int
    powers: List[str]

def is_filename_allowed(filename: str) -> bool:
    return (
        "." in filename
        and filename.count(".") == 1
        and filename.split(".", 1)[1].lower() in {"zip"}
    )

def render_superhero(path : Path) -> Template:
    stats_file = path / "stats.json"
    if not stats_file.exists():
        return "Invalid hero file - no stats.json"
    stats = SuperheroStats.model_validate(from_json(stats_file.read_text()))
    backstory_file = path / "backstory.txt"
    if not backstory_file.exists():
        return "Invalid hero file - no backstory.txt"
    backstory = backstory_file.read_text()
    
    return Template(template_name="superhero.html.jinja2", context={"name": stats.hero_name, "stats": stats, "backstory": backstory}, media_type="text/html")

static = litestar.static_files.create_static_files_router('/', ['public'], html_mode=True)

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

    file_ext = file.filename.rsplit(".", 1)[1].lower()

    random_id = secrets.token_urlsafe(4)
    filename = random_id + "." + file_ext
    upload_folder = Path(os.getcwd()) / "uploads"

    upload_folder.mkdir(exist_ok=True)
    original_file_path = upload_folder / filename

    with open(original_file_path, "wb") as f:
        f.write(file_data)

    zip_folder = upload_folder / random_id
    zip_folder.mkdir(exist_ok=True)

    result = ""
    try:
        # Unzip the files
        subprocess.run(["unzip", original_file_path, "-d", str(zip_folder)])

        ## Get and return character data
        result = render_superhero(zip_folder)
    finally:
        # Delete the zip and unpacked path
        Path(original_file_path).unlink()
        for root, dirs, files in zip_folder.walk(top_down=False):
            for name in files:
                (root / name).unlink()
            for name in dirs:
                (root / name).rmdir()
        zip_folder.rmdir()

    return result

def internal_server_error_handler(request: Request, exc: Exception) -> Response:
    return Response(
        media_type=MediaType.TEXT,
        content=f"server error: {exc}",
        status_code=500,
    )

app = Litestar(
    route_handlers = [static, post_file_upload],
    template_config = TemplateConfig(
        directory = "templates",
        engine=JinjaTemplateEngine,
    ),
    exception_handlers={
        HTTP_500_INTERNAL_SERVER_ERROR: internal_server_error_handler,
        ValueError: internal_server_error_handler,
    },
)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", reload=True)
