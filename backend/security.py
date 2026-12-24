import os
import secrets

from pathlib import Path
from dotenv import load_dotenv

from fastapi import Request
from fastapi.responses import JSONResponse


load_dotenv(
    Path(__file__).resolve().parent / ".env"
)

LOCAL_TOKEN = os.getenv(
    "SAKHI_LOCAL_TOKEN", ""
).strip()

if len(LOCAL_TOKEN) < 32:
    raise RuntimeError(
        "Configure SAKHI_LOCAL_TOKEN in backend/.env"
    )


async def authenticate_request(request: Request, call_next):

    if request.method == "OPTIONS":
        return await call_next(request)

    if request.url.path in ("/", "/health"):
        return await call_next(request)

    supplied_token = request.headers.get(
        "X-Sakhi-Token", ""
    )

    if not secrets.compare_digest(
        supplied_token.encode("utf-8"),
        LOCAL_TOKEN.encode("utf-8")
    ):
        return JSONResponse(
            status_code=401,
            content={
                "detail": "Unauthorized Sakhi request"
            }
        )

    return await call_next(request)