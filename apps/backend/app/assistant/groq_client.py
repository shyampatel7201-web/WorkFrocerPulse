from functools import lru_cache

from groq import Groq

from app.config import GROQ_API_KEY


class GroqNotConfiguredError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def get_groq_client() -> Groq:
    if not GROQ_API_KEY:
        raise GroqNotConfiguredError(
            "GROQ_API_KEY is not set. Add it to apps/backend/.env (see .env.example) to enable the assistant."
        )
    return Groq(api_key=GROQ_API_KEY)