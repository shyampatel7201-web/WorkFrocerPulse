import logging

from fastapi import APIRouter, HTTPException

from app.assistant.chat_loop import run_chat
from app.assistant.nvidia_client import NvidiaNotConfiguredError
from app.models import ChatRequest

logger = logging.getLogger("workforce_pulse.assistant")

router = APIRouter()


@router.post("/api/assistant/chat")
def post_chat(body: ChatRequest):
    if not body.messages:
        raise HTTPException(status_code=400, detail="messages must not be empty")

    history = [m.model_dump() for m in body.messages]

    try:
        result = run_chat(history)
    except NvidiaNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - surface as a visible chat error, not a crash
        logger.exception("Assistant chat failed")
        raise HTTPException(status_code=502, detail=f"Assistant request failed: {exc}") from exc

    return result