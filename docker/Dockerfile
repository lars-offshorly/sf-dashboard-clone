FROM python:3.10 as python-base
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV VIRTUAL_ENV=/opt/venv
RUN python3 -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
WORKDIR /code
COPY . /code/
RUN apt-get update

RUN chmod +x docker/entrypoint.sh && \
    chmod +x docker/start_fastapi.sh && \
    chmod +x docker/start_listener.sh

RUN python3 -m pip install --upgrade pip setuptools wheel

RUN pip3 install poetry

RUN poetry install

ENTRYPOINT ["/code/docker/entrypoint.sh"]
