import base64
import json
import re
import urllib.error
import urllib.request

from .config import DESCRIBER, OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_URL


class DescriberError(Exception):
    """Model tak pahunch nahi paaye, ya usne jawab nahi diya."""


SYSTEM = (
    "You describe images for people who cannot see them. Be accurate, clear and concrete. "
    "If text is visible in the image, read it exactly. Do not guess the names of people."
)


def _stub(image_bytes: bytes, mime: str, prompt: str, detail: str) -> str:
    kb = len(image_bytes) // 1024
    return (
        f"[Demo answer] I received a {mime} image ({kb} KB). "
        f'Your request was: "{prompt}" (detail level: {detail}). No model is connected.'
    )


def _ollama(image_bytes: bytes, prompt: str, detail: str) -> str:
    if detail == "short":
        style, max_tokens = "Answer in two or three sentences.", 300
    else:
        style, max_tokens = (
            "Give a thorough description: the main objects, people, colours, layout, "
            "any visible text, and the overall scene.",
            800,
        )

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "think": False,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {
                "role": "user",
                "content": f"{prompt}\n\n{style}",
                "images": [base64.b64encode(image_bytes).decode()],
            },
        ],
        "options": {"temperature": 0.2, "num_ctx": 4096, "num_predict": max_tokens},
    }

    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=OLLAMA_TIMEOUT) as resp:
            data = json.load(resp)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        raise DescriberError(f"Ollama request failed: {e}") from e

    text = (data.get("message") or {}).get("content", "")
    text = re.sub(r"<\|channel>.*?<channel\|>", "", text, flags=re.S).strip()

    if not text:
        raise DescriberError("The model returned an empty answer")

    return text


def describe_image(image_bytes: bytes, mime: str, prompt: str, detail: str) -> str:
    if DESCRIBER == "ollama":
        return _ollama(image_bytes, prompt, detail)
    return _stub(image_bytes, mime, prompt, detail)
