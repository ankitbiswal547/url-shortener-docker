import os
import string
import hashlib
import time

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
import redis

app = FastAPI(title="URL Shortener")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

pool = redis.ConnectionPool(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


def get_redis() -> redis.Redis:
    return redis.Redis(connection_pool=pool)


# ── Base62 encoding ──────────────────────────────────────────────

BASE62_CHARS = string.digits + string.ascii_letters  # 0-9a-zA-Z


def base62_encode(num: int) -> str:
    if num == 0:
        return BASE62_CHARS[0]
    result = []
    while num:
        num, rem = divmod(num, 62)
        result.append(BASE62_CHARS[rem])
    return "".join(reversed(result))


def generate_short_id(url: str) -> str:
    """Create a short ID by hashing the URL + a timestamp seed."""
    raw = f"{url}{time.time_ns()}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    num = int(digest[:12], 16)  # first 12 hex chars → 48-bit integer
    return base62_encode(num)


# ── Request / Response models ────────────────────────────────────

class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_url: str
    short_id: str


# ── Endpoints ────────────────────────────────────────────────────

@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten_url(payload: ShortenRequest):
    r = get_redis()
    short_id = generate_short_id(str(payload.url))

    # Collision guard – regenerate if the ID already exists
    while r.exists(f"url:{short_id}"):
        short_id = generate_short_id(str(payload.url))

    r.set(f"url:{short_id}", str(payload.url))

    return ShortenResponse(
        short_url=f"{BASE_URL}/{short_id}",
        short_id=short_id,
    )


@app.get("/{short_id}")
def redirect(short_id: str):
    r = get_redis()
    original_url = r.get(f"url:{short_id}")
    if not original_url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return RedirectResponse(url=original_url, status_code=307)


@app.get("/health")
def health():
    return {"status": "ok"}
