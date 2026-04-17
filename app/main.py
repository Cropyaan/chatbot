from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.chat import router as chat_router
from app.utils.logger import get_logger

log = get_logger("main")

app = FastAPI(
    title="Cropyaan API",
    description="Multilingual Agricultural Advisory Chatbot",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "cropyaan"}


@app.on_event("startup")
async def startup():
    log.info("🌾 Cropyaan API starting up...")
    try:
        from app.services.rag import ensure_collection
        ensure_collection()
        log.info("✅ Qdrant collection ready")
    except Exception as e:
        log.warning("⚠️ Qdrant not available: %s (RAG will fail until Qdrant is running)", e)
