FROM python:3.13-slim-trixie

WORKDIR /web

RUN pip3 install Flask gunicorn \
    fast-autocomplete[levenshtein] requests "setuptools<81"

COPY . .

CMD [ "gunicorn", "-w", "1", "app:app", "--bind=0.0.0.0:80" ]
