from app.services.translation import translate_to_english, translate_from_english
from app.services.cache import get_cached, set_cached
from app.services.intent import detect_intent
from app.services.weather import get_weather, extract_location
from app.services.market import get_market_price, extract_crop
from app.services.rag import search
from app.services.llm import generate_response
from app.utils.logger import get_logger

log = get_logger("pipeline")

RAG_SCORE_THRESHOLD = 0.5
CHUNK_MAX_CHARS = 300


def process_query(query: str, language: str) -> str:
    """
    Full pipeline:
    1. Translate → English
    2. Check cache
    3. Intent detection → weather / price / RAG
    4. RAG: embed → search → context → Gemini
    5. Translate response back
    6. Cache
    7. Return
    """
    # Step 1: Translate to English
    english_query = translate_to_english(query, language)
    log.info("Pipeline input: [%s] %s → %s", language, query[:40], english_query[:40])

    # Step 2: Check cache (language-aware)
    cache_key = f"{english_query}:{language}"
    cached = get_cached(cache_key)
    if cached:
        return cached

    # Step 3: Intent detection
    intent = detect_intent(english_query)
    log.info("Detected intent: %s", intent)

    response_en: str

    if intent == "weather":
        location = extract_location(english_query)
        if not location or location == "your area":
            response_final = translate_from_english(
                "Please specify your location.", language
            )
            return response_final
        response_en = get_weather(location)

    elif intent == "price":
        crop = extract_crop(english_query)
        if not crop or crop == "crop":
            response_final = translate_from_english(
                "Please specify the crop.", language
            )
            return response_final
        response_en = get_market_price(crop)

    else:
        # Step 4: RAG pipeline
        try:
            crop = extract_crop(english_query)
            crop_filter = crop if crop and crop != "crop" else None
            hits = search(english_query, top_k=3, crop=crop_filter)
            max_score = max((h["score"] for h in hits), default=0.0)
            log.info("RAG max score: %.4f (threshold: %.2f)", max_score, RAG_SCORE_THRESHOLD)

            if hits and max_score >= RAG_SCORE_THRESHOLD:
                context = "\n\n".join(
                    h["text"][:CHUNK_MAX_CHARS] for h in hits
                )
                response_en = generate_response(english_query, context)
            else:
                log.info("No relevant RAG results (max_score=%.4f), falling back to empty context", max_score)
                response_en = generate_response(english_query, "")
        except Exception as e:
            log.error("RAG pipeline error: %s", e)
            response_en = (
                "I'm having trouble accessing my knowledge base right now. "
                "Please try again or consult your local agricultural officer."
            )

    # Step 5: Translate back
    response_final = translate_from_english(response_en, language)

    # Step 6: Cache (store translated response with language-aware key)
    cache_key = f"{english_query}:{language}"
    set_cached(cache_key, response_final)

    # Step 7: Return
    log.info("Pipeline complete. Response length: %d", len(response_final))
    return response_final
