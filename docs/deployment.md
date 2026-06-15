# Deployment Guide

## Local Development

### Prerequisites
- Python 3.11+
- pip

### Setup

```bash
# Clone the repository
git clone <repo-url>
cd Loop_Engineering

# Install runtime dependencies
pip install -r requirements.txt

# Install development dependencies (includes pytest)
pip install -r requirements-dev.txt

# Run the application
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Docker Deployment

### Prerequisites
- Docker 20.10+
- Docker Compose v2+

### Quick Start

```bash
# Build and run with docker-compose
docker-compose up --build

# Run in background
docker-compose up -d --build

# Stop the application
docker-compose down
```

Open http://localhost:8501 in your browser.

### Manual Docker Commands

```bash
# Build the image
docker build -t todo-app:latest .

# Run the container
docker run -p 8501:8501 -v $(pwd)/data:/app/data todo-app:latest
```

## Data Persistence

The SQLite database (`todos.db`) is stored at `/app/data/todos.db` inside the container.
When using docker-compose, it is persisted via the `todo-data` named volume mounted at `/app/data`.

For local development, `data/todos.db` is created in the project root directory.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `STREAMLIT_SERVER_PORT` | `8501` | Port the app listens on |
| `STREAMLIT_SERVER_ADDRESS` | `0.0.0.0` | Bind address |
| `STREAMLIT_SERVER_HEADLESS` | `false` | Set to `true` in production to hide the deploy button |

## Security

The Docker container runs as a non-root user (`appuser`) for security.
Do not expose the container directly to the internet without a reverse proxy.

For production, restrict the Docker port binding to localhost and place a reverse proxy in front:

```yaml
# In docker-compose.yml, change:
#   - "8501:8501"
# To:
#   - "127.0.0.1:8501:8501"
```

## Production Checklist

- [ ] Set `STREAMLIT_SERVER_HEADLESS=true` to disable the deploy button
- [ ] Mount a persistent volume for the SQLite database
- [ ] Configure a reverse proxy (nginx/Caddy) for HTTPS
- [ ] Set resource limits in docker-compose.yml
- [ ] Enable Docker content trust for image signing

## Running Tests

> **Note:** Tests must be run on the host, not inside the Docker container. The `tests/` directory is excluded from the Docker image via `.dockerignore`.

```bash
# Run all tests with coverage
pytest tests/ -v --cov=. --cov-report=term-missing

# Run specific test files
pytest tests/test_models.py -v
pytest tests/test_database.py -v
pytest tests/test_app.py -v
```

## Troubleshooting

### Port already in use

```bash
# Check what's using port 8501
lsof -i :8501

# Run on a different port
streamlit run app.py --server.port 8502
```

### Database issues

```bash
# Check database exists
ls -la data/

# Run the app fresh (data will be lost)
rm -f data/todos.db && streamlit run app.py
```
