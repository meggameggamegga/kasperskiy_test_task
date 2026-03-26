FROM python:3.11-slim

WORKDIR /src

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Установка системных зависимостей
RUN apt-get update -y && \
    apt-get upgrade -y && \
    apt-get install --no-install-recommends -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Установка Poetry
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir poetry

# Копирование файлов зависимостей
COPY pyproject.toml poetry.lock ./

# Установка зависимостей проекта
RUN poetry config virtualenvs.create false && \
    poetry install --no-root --no-interaction --no-ansi

# Копирование кода приложения
COPY alembic.ini ./
COPY app ./app
