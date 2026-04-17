from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator
from app.services.pipeline import process_query
from app.utils.logger import get_logger

log = get_logger("routes.chat")

router = APIRouter()

SUPPORTED_LANGUAGES = {"te", "hi", "en"}


class ChatRequest(BaseModel):
    query: str
    language: str = "en"

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        if v not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language '{v}'. Use: {SUPPORTED_LANGUAGES}")
        return v

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Query cannot be empty")
        if len(v) > 1000:
            raise ValueError("Query too long (max 1000 characters)")
        return v


class ChatResponse(BaseModel):
    response: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        log.info("Received query [%s]: %s", request.language, request.query[:60])
        result = process_query(request.query, request.language)
        return ChatResponse(response=result)
    except Exception as e:
        log.error("Chat endpoint error: %s", e)
        raise HTTPException(status_code=500, detail="Internal server error. Please try again.")
