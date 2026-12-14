FROM python:3.11-slim

RUN pip install --no-cache-dir poetry

WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-root --only main

COPY . .
RUN poetry install --no-interaction --only-root

EXPOSE 4444

ENTRYPOINT ["rat-server"]
