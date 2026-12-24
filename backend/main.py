
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import PROVIDERS
from conversation import (
    handle_conversation,
    CONVERSATION_LOCK
)
from database import initialize_database
from usage import get_usage_summary
from scoring import rank_providers
from router import ACTIVE_PROVIDERS

from memory import (
    initialize_memory,
    create_conversation,
    get_conversations,
    get_messages,
    delete_conversation,
    get_all_memories,
    save_memory,
    delete_memory
)


app = FastAPI(
    title="Sakhi AI Engine",
    version="0.4.0"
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
    allow_methods=[
        "GET", "POST", "PUT", "DELETE"
    ],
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

    conversation_id: str | None = Field(
        default=None,
        max_length=100
    )

    use_external_context: bool = False


class ConversationRequest(BaseModel):

    title: str = Field(
        default="New conversation",
        max_length=100
    )


class MemoryRequest(BaseModel):

    key: str = Field(
        min_length=1,
        max_length=100
    )

    value: str = Field(
        min_length=1,
        max_length=2000
    )

    category: str = Field(
        default="general",
        max_length=50
    )


@app.get("/")
def home():

    return {
        "application": "Sakhi",
        "status": "running",
        "version": "0.4.0"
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
        "local_model_ready": False,
        "memory_ready": True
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
            "name": PROVIDERS[provider_id].name,
            "model": PROVIDERS[provider_id].model,
            "configured": PROVIDERS[
                provider_id
            ].configured,
            "statistics": scores.get(provider_id)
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
        language=request.language,
        conversation_id=request.conversation_id,
        use_external_context=request.use_external_context
    )


@app.get("/conversations")
def conversations():

    return get_conversations()


@app.post("/conversations")
def new_conversation(
    request: ConversationRequest
):

    conversation_id = create_conversation(
        request.title
    )

    return {
        "success": True,
        "conversation_id": conversation_id
    }


@app.get("/conversations/{conversation_id}")
def conversation_history(conversation_id: str):

    with CONVERSATION_LOCK:

        exists = any(
            item["id"] == conversation_id
            for item in get_conversations()
        )

        if not exists:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )

        return get_messages(conversation_id)


@app.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: str):

    with CONVERSATION_LOCK:

        deleted = delete_conversation(
            conversation_id
        )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return {"success": True}


@app.get("/memories")
def memories():

    return get_all_memories()


@app.post("/memories")
def add_memory(request: MemoryRequest):

    try:

        with CONVERSATION_LOCK:

            save_memory(
                request.key,
                request.value,
                request.category
            )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return {"success": True}


@app.delete("/memories/{key}")
def remove_memory(key: str):

    with CONVERSATION_LOCK:

        deleted = delete_memory(key)

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Memory not found"
        )

    return {"success": True}


initialize_database()
initialize_memory()
