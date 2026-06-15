# streamlit-todo-app

A production-ready Todo app built with Python and Streamlit, backed by SQLite.

## Features

- Add, edit, delete, and complete tasks
- Set priority (High / Medium / Low)
- Search tasks by title or description
- Filter by status (All / Pending / Completed) and priority
- Persistent storage via SQLite
- Docker support

## Local Setup

**Prerequisites:** Python 3.10+, pip

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

## Docker Setup

**Prerequisites:** Docker 20.10+, Docker Compose v2+

```bash
# Build and start
docker compose up --build

# Run in background
docker compose up -d --build

# Stop
docker compose down
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

Data is persisted in a named Docker volume (`todo-data`) so tasks survive container restarts.

### Manual Docker (without Compose)

```bash
docker build -t streamlit-todo-app:latest .
docker run -p 8501:8501 -v $(pwd)/data:/app/data streamlit-todo-app:latest
```

## Running Tests

```bash
# Install dev dependencies first
pip install -r requirements-dev.txt

# Run all tests with coverage
pytest tests/ -v --cov=app --cov=database --cov=models --cov-report=term-missing
```

> Tests must be run on the host — the `tests/` directory is excluded from the Docker image.

## Project Structure

```
.
├── app.py              # Streamlit UI
├── database.py         # SQLite database layer
├── models.py           # Task data model
├── requirements.txt    # Runtime dependencies
├── requirements-dev.txt# Dev/test dependencies
├── Dockerfile
├── docker-compose.yml
└── tests/
    ├── test_models.py
    ├── test_database.py
    └── test_app.py
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `STREAMLIT_SERVER_PORT` | `8501` | Port to listen on |
| `STREAMLIT_SERVER_ADDRESS` | `0.0.0.0` | Bind address |
| `STREAMLIT_SERVER_HEADLESS` | `false` | Set `true` in production |

## Troubleshooting

**Port already in use:**
```bash
streamlit run app.py --server.port 8502
```

**Reset the database:**
```bash
rm -f data/todos.db && streamlit run app.py
```
# streamlit-todo-app-by-loop-engg
