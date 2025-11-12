FROM python:3.13

WORKDIR /code

COPY ./requirements.txt /code/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY main.py pyproject.toml uv.lock /code/
COPY public /code/public
COPY templates /code/templates

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]
