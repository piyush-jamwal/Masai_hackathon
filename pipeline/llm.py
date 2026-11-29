"""The ONE place AI is called: llm(prompt, image_path=None, schema=Model) -> Model."""
import os
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from .config import log
from .prompts import RETRY_SUFFIX

T = TypeVar("T", bound=BaseModel)
DEFAULT_GEMINI_MODEL = "gemini-flash-latest"


class LLMError(Exception):
    """AI answer unusable after one retry."""


class QuotaError(Exception):
    """Cloud quota / rate limit / auth problem — caller may fall back."""


class BackendUnavailable(Exception):
    pass


def _mime(path: Path) -> str:
    return {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp"}.get(path.suffix.lower(), "image/jpeg")


_client = None


def _gemini(prompt: str, image_path: Path | None, schema: type[T]) -> str:
    global _client
    from google import genai
    from google.genai import errors, types

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise BackendUnavailable("GEMINI_API_KEY missing in .env")
    if _client is None:
        _client = genai.Client(api_key=key)
    contents = []
    if image_path:
        contents.append(types.Part.from_bytes(data=Path(image_path).read_bytes(), mime_type=_mime(Path(image_path))))
    contents.append(prompt)
    try:
        resp = _client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json", response_schema=schema, temperature=0.2),
        )
    except errors.APIError as e:
        if e.code in (429, 403, 401) or "RESOURCE_EXHAUSTED" in str(e):
            raise QuotaError(str(e)) from e
        if e.code and e.code >= 500:
            raise QuotaError(f"Gemini server error: {e}") from e
        raise LLMError(str(e)) from e
    return resp.text or ""


def _ollama(prompt: str, image_path: Path | None, schema: type[T]) -> str:
    try:
        import ollama
        msg = {"role": "user", "content": prompt}
        if image_path:
            msg["images"] = [str(image_path)]
        r = ollama.chat(model=os.environ.get("OLLAMA_MODEL", "gemma4:e4b"), messages=[msg],
                        format=schema.model_json_schema(), options={"temperature": 0.2})
    except Exception as e:
        raise BackendUnavailable(f"Ollama not reachable: {e}") from e
    return r["message"]["content"]


def ollama_available() -> bool:
    try:
        import ollama
        ollama.list()
        return True
    except Exception:
        return False


def llm(prompt: str, image_path: Path | None = None, schema: type[T] = BaseModel,
        backend: str = "gemini") -> T:
    call = _ollama if backend == "ollama" else _gemini
    text = call(prompt, image_path, schema)
    try:
        return schema.model_validate_json(text)
    except ValidationError as e:
        log.warning("invalid JSON from %s (%s); retrying once", backend, e.errors()[:2])
    text = call(prompt + RETRY_SUFFIX, image_path, schema)
    try:
        return schema.model_validate_json(text)
    except ValidationError as e:
        log.error("invalid JSON twice: %s", text[:500])
        raise LLMError("AI ka jawab samajh nahi aaya — dobara try karein") from e
