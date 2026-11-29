"""Hash-based cache: cache/{sha}/doc.json, cache/{sha}/{persona_key}/{plan.json,final.mp4,result.json}."""
import hashlib
from pathlib import Path

from pydantic import BaseModel

from .config import CACHE_DIR


def file_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def doc_dir(sha: str) -> Path:
    d = CACHE_DIR / sha
    d.mkdir(parents=True, exist_ok=True)
    return d


def persona_dir(sha: str, persona_key: str) -> Path:
    d = CACHE_DIR / sha / persona_key
    d.mkdir(parents=True, exist_ok=True)
    return d


def load(path: Path, model: type[BaseModel]):
    if path.exists():
        try:
            return model.model_validate_json(path.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None


def save(path: Path, obj: BaseModel):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(obj.model_dump_json(indent=2), encoding="utf-8")
    tmp.replace(path)
