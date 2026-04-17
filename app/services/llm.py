import google.generativeai as genai
from app.config import GEMINI_API_KEY
from app.utils.logger import get_logger

log = get_logger("llm")

genai.configure(api_key=GEMINI_API_KEY)

_model = genai.GenerativeModel("gemini-2.0-flash")

FALLBACK_MESSAGE = (
    "I don't have enough information to answer this accurately. "
    "Please consult your local agricultural extension officer."
)

SYSTEM_PROMPT = f"""You are Cropyaan, an expert agricultural advisor for Indian farmers.

STRICT RULES — you MUST follow every rule below:
1. Answer ONLY using information explicitly present in the CONTEXT section.
2. Do NOT use any outside knowledge, training data, or assumptions.
3. If the CONTEXT is empty, missing, or does not contain sufficient information to answer the question, you MUST respond with EXACTLY this message and nothing else:
   "{FALLBACK_MESSAGE}"
4. Be practical and actionable. Farmers need clear steps, not theory.
5. Keep responses concise (under 200 words).
6. Include specific quantities, timings, or product names ONLY when they appear in the context.
7. Never make up data about prices, weather, or crop yields.
8. Never speculate or extrapolate beyond what is in the context."""


def generate_response(query: str, context: str) -> str:
    prompt = f"""{SYSTEM_PROMPT}

CONTEXT:
{context}

FARMER'S QUESTION:
{query}

ANSWER:"""

    try:
        log.info("Calling Gemini with query: %s", query[:80])
        response = _model.generate_content(
            prompt,
            request_options={"timeout": 10},
        )
        answer = response.text.strip()
        log.info("Gemini response length: %d chars", len(answer))
        return answer
    except Exception as e:
        log.error("Gemini API error: %s", e)
        return FALLBACK_MESSAGE
