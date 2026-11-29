"""The ONE place AI is called: llm(prompt, image_path=None, schema=Model) -> Model."""
import os
import time
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from .config import log
from .prompts import RETRY_SUFFIX

T = TypeVar("T", bound=BaseModel)
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
FALLBACK_GEMINI_MODEL = "gemini-3.1-flash-lite"
TIMEOUT_MS = 60_000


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


def _gemini(prompt: str, image_path: Path | None, schema: type[T], audio=None) -> str:
    global _client
    from google import genai
    from google.genai import errors, types

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise BackendUnavailable("GEMINI_API_KEY missing in .env")
    if _client is None:
        _client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=TIMEOUT_MS))
    contents = []
    if image_path:
        contents.append(types.Part.from_bytes(data=Path(image_path).read_bytes(), mime_type=_mime(Path(image_path))))
    if audio:  # (bytes, mime) — spoken question
        contents.append(types.Part.from_bytes(data=audio[0], mime_type=audio[1]))
    contents.append(prompt)
    config = types.GenerateContentConfig(
        response_mime_type="application/json", response_schema=schema, temperature=0.2)
    main = os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODEL
    backup = os.environ.get("GEMINI_FALLBACK_MODEL", "").strip() or FALLBACK_GEMINI_MODEL
    # Busy servers (503) and rate limits (429) are usually brief: retry, then try a backup model.
    attempts = [(main, 0), (main, 2), (backup, 0), (backup, 4)]
    last: Exception | None = None
    for model, wait in attempts:
        if wait:
            time.sleep(wait)
        try:
            resp = _client.models.generate_content(model=model, contents=contents, config=config)
            if model != main:
                log.info("answered by fallback model %s", model)
            return resp.text or ""
        except errors.APIError as e:
            if e.code in (401, 403):
                raise QuotaError(f"Gemini key rejected: {e}") from e
            if e.code == 404 and model == main:
                raise BackendUnavailable(f"GEMINI_MODEL not found: {e}") from e
            if e.code in (429, 404) or (e.code and e.code >= 500) or "RESOURCE_EXHAUSTED" in str(e):
                log.warning("gemini %s busy (%s), retrying", model, e.code)
                last = e
                continue
            raise LLMError(str(e)) from e
        except Exception as e:  # network down / timeout
            raise QuotaError(f"Gemini unreachable: {type(e).__name__}: {e}") from e
    raise QuotaError(f"Gemini busy after retries: {last}")


def _ollama(prompt: str, image_path: Path | None, schema: type[T], audio=None) -> str:
    if audio:
        raise BackendUnavailable("Ollama cannot hear audio")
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
        backend: str = "gemini", audio: tuple[bytes, str] | None = None) -> T:
    call = _ollama if backend == "ollama" else _gemini
    text = call(prompt, image_path, schema, audio)
    try:
        return schema.model_validate_json(text)
    except ValidationError as e:
        log.warning("invalid JSON from %s (%s); retrying once", backend, e.errors()[:2])
    text = call(prompt + RETRY_SUFFIX, image_path, schema, audio)
    try:
        return schema.model_validate_json(text)
    except ValidationError as e:
        log.error("invalid JSON twice: %s", text[:500])
        raise LLMError("AI ka jawab samajh nahi aaya — dobara try karein") from e
