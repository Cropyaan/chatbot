from app.utils.logger import get_logger

log = get_logger("weather")


def get_weather(location: str) -> str:
    """Mock weather API. Replace with real API (OpenWeatherMap, etc.) in production."""
    log.info("Fetching weather for: %s", location)
    return (
        f"Weather report for {location}: "
        f"Temperature: 32°C, Humidity: 65%, "
        f"Conditions: Partly cloudy with chances of light rain in the evening. "
        f"Wind speed: 12 km/h from the southwest. "
        f"Advisory: Good conditions for field work in the morning. "
        f"Avoid spraying pesticides if rain is expected."
    )


def extract_location(query: str) -> str:
    """Extract location from query. Simple heuristic for MVP."""
    prepositions = {"in", "at", "for", "near", "around"}
    words = query.lower().split()
    for i, word in enumerate(words):
        if word in prepositions and i + 1 < len(words):
            return " ".join(words[i + 1:]).strip("?.,!")
    return "your area"
