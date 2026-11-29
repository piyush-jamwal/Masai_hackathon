"""Pre-generate and cache demo videos: each demo doc × {kid, dadi, student, kisan, genz}.

Usage: .venv/bin/python scripts/pregen.py [persona_id ...]
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.config import DEMO_DIR, Settings  # noqa: E402
from pipeline.personas import PRESETS  # noqa: E402
from pipeline.run import UserError, get_doc, make_video  # noqa: E402

DEFAULT = ["kid", "dadi", "student", "kisan", "genz"]


def main():
    ids = sys.argv[1:] or DEFAULT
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
        for pid in ids:
            t = time.perf_counter()
            try:
                r = make_video(sha, doc, PRESETS[pid], settings)
                print(f"✓ {doc_path.name:24} {pid:8} {time.perf_counter() - t:5.1f}s  {r.badge}")
                ok += 1
            except UserError as e:
                print(f"✗ {doc_path.name:24} {pid:8} {e}")
                fail += 1
            time.sleep(1)  # be gentle with free-tier rate limits
    print(f"\n{ok} ok, {fail} failed")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
