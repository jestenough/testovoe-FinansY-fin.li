FROM python:3.11

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /code

COPY requirements/ /code
RUN pip install --no-cache-dir --upgrade -r app.txt

COPY src/ /code

RUN mkdir -p /code/data
