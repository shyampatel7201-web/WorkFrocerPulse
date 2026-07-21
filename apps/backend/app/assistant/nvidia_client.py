from functools import lru_cache

from openai import OpenAI

from app.config import NVIDIA_API_KEY, NVIDIA_BASE_URL


class NvidiaNotConfiguredError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def get_nvidia_client() -> OpenAI:
    """NVIDIA NIM exposes an OpenAI-compatible chat completions API, so the
    official `openai` SDK is used directly against NVIDIA's base URL rather
    than a NVIDIA-specific client — this is NVIDIA's own documented
    integration path, not a workaround.
    """
    if not NVIDIA_API_KEY:
        raise NvidiaNotConfiguredError(
            "NVIDIA_API_KEY is not set. Add it to apps/backend/.env (see .env.example) to enable the assistant."
        )
    # The openai SDK defaults to a 10-minute timeout when none is set, which
    # would leave the chat UI's typing indicator spinning silently for up to
    # 10 minutes on a stalled call before anything surfaces to the user.
    # Live testing against NVIDIA's free tier showed a single 3-tool-call
    # conversation legitimately taking ~127s (~40s per call), so the bound
    # here is generous enough not to cut off genuinely slow-but-working
    # calls, while still failing well short of the SDK's silent default.
    return OpenAI(api_key=NVIDIA_API_KEY, base_url=NVIDIA_BASE_URL, timeout=75.0)
