import json
import os
import uuid
from contextlib import asynccontextmanager
from typing import Annotated, Any

import aiosqlite
import bleach
from fastapi import FastAPI, Form, HTTPException
from fastapi.staticfiles import StaticFiles
import httpx


db: Any = None


@asynccontextmanager
async def get_db(app):
    global db
    async with aiosqlite.connect("/db/survey.db") as db_connection:
        db = db_connection
        await db.execute(
            "CREATE TABLE IF NOT EXISTS surveys (id TEXT PRIMARY KEY, data TEXT)"
        )
        yield


app = FastAPI(lifespan=get_db)
api = FastAPI()

app.mount("/api", api)

app.mount("/", StaticFiles(directory="static", html=True), name="static")


@api.get("/")
def read_root():
    return {"Hello": "World"}


def sanitise_survey(survey: dict, key="") -> dict:
    # Traverse the json and sanitise all string values for xss
    if isinstance(survey, dict):
        return {k: sanitise_survey(v, key=k) for k, v in survey.items()}
    elif isinstance(survey, list):
        return [sanitise_survey(x) for x in survey]
    elif isinstance(survey, str) and "html" in key.lower():
        return bleach.clean(survey)
    else:
        return survey


@api.post("/survey")
async def create_survey(survey: Annotated[str, Form()]):
    survey = json.loads(survey)
    survey = sanitise_survey(survey)  # type: ignore
    survey_id = str(uuid.uuid4())
    await db.execute(
        "INSERT INTO surveys (id, data) VALUES (?, ?)",
        (
            survey_id,
            json.dumps(survey),
        ),
    )
    await db.commit()
    async with httpx.AsyncClient() as client:
        await client.post(
            f"{os.environ['MARVIN_ENDPOINT']}",
            json={"url": f"http://web:80/view.html?surveyId={survey_id}"},
            headers={"X-SSRF-Protection": "1"},
        )
    return survey_id


@api.get("/survey/{survey_id}")
async def get_survey(survey_id: str):
    cursor = await db.execute("SELECT data FROM surveys WHERE id = ?", (survey_id,))
    row = await cursor.fetchone()
    if row:
        survey_data = json.loads(row[0])
        return survey_data
    raise HTTPException(status_code=404, detail="Survey not found")
