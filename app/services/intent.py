from app.utils.logger import get_logger

log = get_logger("intent")

WEATHER_KEYWORDS = {"weather", "rain", "rainfall", "temperature", "forecast", "climate", "cloud", "humidity", "storm"}
PRICE_KEYWORDS = {"price", "mandi", "rate", "market", "cost", "sell", "selling", "buying"}


def detect_intent(query: str) -> str:
    tokens = set(query.lower().split())
    if tokens & WEATHER_KEYWORDS:
        log.info("Intent: weather (matched: %s)", tokens & WEATHER_KEYWORDS)
        return "weather"
    if tokens & PRICE_KEYWORDS:
        log.info("Intent: price (matched: %s)", tokens & PRICE_KEYWORDS)
        return "price"
    log.info("Intent: rag (no keyword match)")
    return "rag"
