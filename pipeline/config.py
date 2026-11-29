"""Paths and settings loaded from .env."""
import logging
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CACHE_DIR = ROOT / "cache"
LOG_DIR = ROOT / "logs"
FONTS_DIR = ROOT / "fonts"
TEMPLATES_DIR = ROOT / "templates"
DEMO_DIR = ROOT / "demo_docs"
VOICES_DIR = ROOT / "voices"
for d in (CACHE_DIR, LOG_DIR):
    d.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "app.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("samjhao")


@dataclass
class Settings:
    ai_backend: str = "gemini"
    tts_backend: str = "edge"
    demo_mode: bool = False

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            ai_backend=os.environ.get("AI_BACKEND", "gemini").strip() or "gemini",
            tts_backend=os.environ.get("TTS_BACKEND", "edge").strip() or "edge",
            demo_mode=os.environ.get("DEMO_MODE", "0").strip() in ("1", "true", "yes"),
        )
