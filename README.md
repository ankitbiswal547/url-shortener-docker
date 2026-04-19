# URL Shortener

A minimal URL shortener built with **FastAPI** and **Redis**, fully Dockerized.

## Project Structure

```
url-shortener/
├── app/
│   └── main.py          # FastAPI application
├── Dockerfile           # Multi-stage Python image
├── docker-compose.yml   # Orchestrates app + Redis
├── requirements.txt     # Python dependencies
└── README.md
```

## How to Run

```bash
# 1. Navigate to the project directory
cd url-shortener

# 2. Build and start the containers
docker-compose up --build -d

# 3. Verify both containers are running
docker-compose ps
```

The API will be available at **http://localhost:8000**.

## Usage

**Shorten a URL:**

```bash
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/some/long/path"}'
```

Response:

```json
{
  "short_url": "http://localhost:8000/a1B2c3",
  "short_id": "a1B2c3"
}
```

**Redirect via short URL:**

```bash
curl -L http://localhost:8000/a1B2c3
```

## Stopping

```bash
docker-compose down            # stop containers
docker-compose down -v         # stop and remove Redis data volume
```
