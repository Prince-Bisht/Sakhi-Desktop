from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Sakhi AI Engine",
    version="0.1.0"
)


class ChatRequest(BaseModel):
    message: str
    language: str = "Hinglish"
    assistant_name: str = "Sakhi"


@app.get("/")
def home():
    return {
        "application": "Sakhi",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "connected_providers": 0,
        "total_providers": 5,
        "local_model_ready": False
    }


@app.post("/chat")
def chat(request: ChatRequest):
    return {
        "success": False,
        "message": request.message,
        "language": request.language,
        "assistant_name": request.assistant_name,
        "answer": "AI providers are not connected yet.",
        "verified": False
    }