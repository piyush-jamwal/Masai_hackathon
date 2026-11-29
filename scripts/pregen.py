"""Pre-generate and cache demo videos: each demo doc × page language × persona.

The page language decides the video language, so we cache the combinations the demo will use.

Usage:
  .venv/bin/python scripts/pregen.py                       # default matrix
  .venv/bin/python scripts/pregen.py kid dadi              # only these personas
  LANGS=Kannada,Hindi .venv/bin/python scripts/pregen.py   # only these languages
"""
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.config import DEMO_DIR, Settings  # noqa: E402
from pipeline.personas import PRESETS, localize  # noqa: E402
from pipeline.run import UserError, get_doc, make_video  # noqa: E402
from pipeline.ui_text import VIDEO_LANGUAGE  # noqa: E402

DEFAULT_PERSONAS = ["kid", "dadi", "genz"]
DEFAULT_LANGS = ["Hinglish", "Hindi", "English", "Kannada", "Marathi"]
UI_FOR = {lang: ui for ui, lang in VIDEO_LANGUAGE.items()}


def main():
    ids = sys.argv[1:] or DEFAULT_PERSONAS
    langs = [x.strip() for x in os.environ.get("LANGS", "").split(",") if x.strip()] or DEFAULT_LANGS
    settings = Settings.from_env()
    settings.demo_mode = False
    ok = fail = 0
    for doc_path in sorted(DEMO_DIR.glob("*.png")):
        try:
            sha, doc, _ = get_doc(doc_path, settings)
        except UserError as e:
            print(f"✗ {doc_path.name}: {e}")
            fail += 1
            continue
        for lang in langs:
            for pid in ids:
                persona = localize(PRESETS[pid], lang, UI_FOR[lang])
                t = time.perf_counter()
                try:
                    r = make_video(sha, doc, persona, settings)
                    dt = time.perf_counter() - t
                    print(f"✓ {doc_path.name:22} {lang:9} {pid:6} {dt:5.1f}s  {r.badge}", flush=True)
                    ok += 1
                    if not r.from_cache:
                        time.sleep(1)  # be gentle with free-tier rate limits
                except UserError as e:
                    print(f"✗ {doc_path.name:22} {lang:9} {pid:6} {e}", flush=True)
                    fail += 1
    print(f"\n{ok} ok, {fail} failed")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
