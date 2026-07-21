import json
import logging
import time

from app.assistant.nvidia_client import get_nvidia_client
from app.assistant.system_prompt import SYSTEM_PROMPT
from app.assistant.tool_schema import TOOL_SCHEMA
from app.assistant.tools import TOOL_IMPLEMENTATIONS
from app.config import NVIDIA_MODEL

logger = logging.getLogger("workforce_pulse.assistant")

MAX_TOOL_ITERATIONS = 4
MAX_RETRIES = 3
RETRY_BASE_DELAY_SECONDS = 1.0

_RETRYABLE_EXCEPTION_NAMES = {"RateLimitError", "APIConnectionError", "APITimeoutError", "InternalServerError"}


def _is_retryable(exc: Exception) -> bool:
    status = getattr(exc, "status_code", None)
    if status in (429, 500, 502, 503, 504):
        return True
    return type(exc).__name__ in _RETRYABLE_EXCEPTION_NAMES


def _call_llm_with_retry(client, **kwargs):
    last_exc: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            return client.chat.completions.create(**kwargs)
        except Exception as exc:  # noqa: BLE001 - deliberately broad, filtered by _is_retryable
            if not _is_retryable(exc) or attempt == MAX_RETRIES - 1:
                raise
            last_exc = exc
            logger.warning("NVIDIA NIM call failed (attempt %d/%d): %s", attempt + 1, MAX_RETRIES, exc)
            time.sleep(RETRY_BASE_DELAY_SECONDS * (2**attempt))
    raise last_exc  # pragma: no cover - unreachable, loop always returns or raises


def _run_tool(name: str, args: dict) -> dict:
    impl = TOOL_IMPLEMENTATIONS.get(name)
    if impl is None:
        return {"error": f"Unknown tool {name!r}"}
    try:
        return impl(args)
    except Exception as exc:  # noqa: BLE001 - a broken tool call must surface as data, not crash the chat
        logger.exception("Tool %s failed", name)
        return {"error": str(exc)}


def run_chat(history: list[dict]) -> dict:
    """Runs the NVIDIA NIM tool-calling loop for one turn. `history` is the
    full client-resent conversation (stateless server, see
    routers/assistant.py). Returns {"reply": str, "tool_calls": [...]} so
    the UI can render what was actually queried alongside the answer.
    """
    client = get_nvidia_client()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend({"role": m["role"], "content": m["content"]} for m in history)

    tool_call_records = []

    for _ in range(MAX_TOOL_ITERATIONS):
        response = _call_llm_with_retry(
            client,
            model=NVIDIA_MODEL,
            messages=messages,
            tools=TOOL_SCHEMA,
            tool_choice="auto",
            temperature=0,
        )
        message = response.choices[0].message

        if not message.tool_calls:
            return {"reply": message.content or "", "tool_calls": tool_call_records}

        messages.append(
            {
                "role": "assistant",
                "content": message.content,
                "tool_calls": [tc.model_dump() for tc in message.tool_calls],
            }
        )

        for tool_call in message.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}

            result = _run_tool(name, args)
            tool_call_records.append({"name": name, "args": args, "result": result})

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": name,
                    "content": json.dumps(result, default=str),
                }
            )

    return {
        "reply": "I wasn't able to resolve this after several tool calls — try rephrasing or narrowing the question.",
        "tool_calls": tool_call_records,
    }