FROM python:3.11-slim


RUN apt-get update && apt-get install -y git \
    curl zip wget build-essential

# System deps:
RUN pip install poetry==1.8.2

# Don't create virtual environment (we're in a container)
RUN poetry config virtualenvs.create false

# Enviropnment variables
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=0 \
    POETRY_VIRTUALENVS_CREATE=0 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

# Copy only requirements to cache them in docker layer
WORKDIR /code
COPY pyproject.toml .

# Project initialization:
RUN poetry install --no-interaction --no-ansi


# Creating folders and files for a project:
COPY tools ./tools
COPY run.py .

ENV PYTHONUNBUFFERED=1

RUN chmod +x run.py
CMD ["python", "run.py"]