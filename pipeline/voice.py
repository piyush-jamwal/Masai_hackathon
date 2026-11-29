"""Step 4: narration audio. edge-tts (default) or Piper (offline, Hindi only)."""
import asyncio
import json
import subprocess
import wave
from pathlib import Path

from .config import CACHE_DIR, VOICES_DIR, log

PIPER_VOICE = VOICES_DIR / "hi_IN-rohan-medium.onnx"
_VOICE_LIST = CACHE_DIR / "edge_voices.json"


class VoiceError(Exception):
    pass


# ---------- edge voice check (spec 9.3: verify at startup, fall back by locale) ----------

def available_voices(refresh: bool = False) -> list[str]:
    if _VOICE_LIST.exists() and not refresh:
        return json.loads(_VOICE_LIST.read_text())
    try:
        import edge_tts
        voices = asyncio.run(asyncio.wait_for(edge_tts.list_voices(), timeout=8))
        names = sorted(v["ShortName"] for v in voices)
        _VOICE_LIST.write_text(json.dumps(names))
        return names
    except Exception as e:  # offline: trust the table
        log.warning("voice list unavailable: %s", e)
        return []


def resolve_voice(voice: str) -> str:
    names = available_voices()
    if not names or voice in names:
        return voice
    locale = "-".join(voice.split("-")[:2])
    same = [n for n in names if n.startswith(locale + "-")]
    if same:
        log.info("voice %s missing, using %s", voice, same[0])
        return same[0]
    return "hi-IN-SwaraNeural"


# ---------- synthesis ----------

def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


async def _edge_all(texts: list[str], voice: str, rate: str, paths: list[Path], pitch: str = "+0Hz"):
    import edge_tts

    async def one(text, path):
        for attempt in range(2):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(path))
                if path.exists() and path.stat().st_size > 0:
                    return
            except Exception as e:
                log.warning("edge-tts attempt %d failed: %s", attempt + 1, e)
        raise VoiceError("edge-tts failed")

    await asyncio.gather(*(one(t, p) for t, p in zip(texts, paths)))


def _piper_all(texts: list[str], paths: list[Path]):
    if not PIPER_VOICE.exists():
        raise VoiceError("offline voice not available")
    from piper import PiperVoice  # optional dependency
    pv = PiperVoice.load(str(PIPER_VOICE))
    for text, path in zip(texts, paths):
        wav = path.with_suffix(".wav")
        with wave.open(str(wav), "wb") as w:
            pv.synthesize_wav(text, w)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), str(path)], check=True)


def synthesize(texts: list[str], voice: str, rate: str, out_dir: Path, backend: str = "edge",
               language: str = "Hindi", pitch: str = "+0Hz") -> tuple[list[Path], list[float]]:
    """Returns (mp3 paths, durations in seconds)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / f"scene_{i}.mp3" for i in range(len(texts))]
    hindi_ok = language in ("Hindi", "Hinglish", "Punjabi")
    if backend == "piper":
        _piper_all(texts, paths)
    else:
        try:
            asyncio.run(_edge_all(texts, resolve_voice(voice), rate, paths, pitch))
        except Exception as e:
            log.warning("edge-tts failed (%s); trying piper", e)
            if not hindi_ok:
                raise VoiceError(f"Voice failed: {e}") from e
            _piper_all(texts, paths)
    return paths, [duration(p) for p in paths]
