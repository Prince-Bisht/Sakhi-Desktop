
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import PROVIDERS
from conversation import handle_conversation
from database import initialize_database
from usage import get_usage_summary
from scoring import rank_providers
from router import ACTIVE_PROVIDERS


app = FastAPI(
    title="Sakhi AI Engine",
    version="0.3.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:1420",
        "http://127.0.0.1:1420",
        "tauri://localhost",
        "http://tauri.localhost",
        "https://tauri.localhost"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=10000
    )

    language: str = Field(
        default="Hinglish",
        max_length=30
    )

    assistant_name: str = Field(
        default="Sakhi",
        max_length=40
    )


@app.get("/")
def home():

    return {
        "application": "Sakhi",
        "status": "running",
        "version": "0.3.0"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",

        "configured_providers": sum(
            PROVIDERS[p].configured
            for p in ACTIVE_PROVIDERS
        ),

        "total_providers": len(
            ACTIVE_PROVIDERS
        ),

        "local_tools_ready": True,

        "local_model_ready": False
    }


@app.get("/providers")
def providers():

    rankings = rank_providers(
        "general",
        ACTIVE_PROVIDERS
    )

    scores = {
        item["provider"]: item
        for item in rankings
    }

    return [
        {
            "id": provider_id,

            "name": PROVIDERS[
                provider_id
            ].name,

            "model": PROVIDERS[
                provider_id
            ].model,

            "configured": PROVIDERS[
                provider_id
            ].configured,

            "statistics": scores.get(
                provider_id
            )
        }

        for provider_id in ACTIVE_PROVIDERS
    ]


@app.get("/usage")
def usage():

    return get_usage_summary()


@app.post("/chat")
def chat(request: ChatRequest):

    return handle_conversation(
        message=request.message,
        assistant_name=request.assistant_name,
        language=request.language
    )


initialize_database()
