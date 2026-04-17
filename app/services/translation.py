from deep_translator import GoogleTranslator
from app.utils.logger import get_logger

log = get_logger("translation")

LANG_MAP = {
    "te": "te",
    "hi": "hi",
    "en": "en",
}


def translate_to_english(text: str, lang: str) -> str:
    if lang == "en":
        return text
    try:
        result = GoogleTranslator(source=LANG_MAP.get(lang, lang), target="en").translate(text)
        log.info("Translated [%s→en]: %s → %s", lang, text[:40], result[:40])
        return result
    except Exception as e:
        log.error("Translation to English failed: %s", e)
        return text


def translate_from_english(text: str, lang: str) -> str:
    if lang == "en":
        return text
    try:
        result = GoogleTranslator(source="en", target=LANG_MAP.get(lang, lang)).translate(text)
        log.info("Translated [en→%s]: %s → %s", lang, text[:40], result[:40])
        return result
    except Exception as e:
        log.error("Translation from English failed: %s", e)
        return text
