from app.utils.logger import get_logger

log = get_logger("cache")

_cache: dict[str, str] = {}


def get_cached(query: str) -> str | None:
    result = _cache.get(query)
    if result:
        log.info("Cache HIT for: %s", query[:60])
    return result


def set_cached(query: str, response: str) -> None:
    _cache[query] = response
    log.info("Cache SET for: %s (total entries: %d)", query[:60], len(_cache))
