FROM python:3.13

COPY pyproject.toml poetry.lock /app/
WORKDIR /app

RUN pip install poetry
RUN poetry install --no-root && rm -rf /root/.cache/pypoetry/cache /root/.cache/pypoetry/artifacts

ADD . /app/
CMD ["poetry", "run", "uvicorn", "--host", "0.0.0.0", "--limit-concurrency", "15", "app:app"]
