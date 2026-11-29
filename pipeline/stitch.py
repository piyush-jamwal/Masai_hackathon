"""Step 6: ffmpeg — one clip per scene, then concat."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


class StitchError(Exception):
    pass


def _run(cmd: list[str]):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise StitchError(r.stderr[-800:])


def scene_clip(png: Path, mp3: Path, out: Path):
    _run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(png),
          "-i", str(mp3), "-af", "apad=pad_dur=0.4", "-c:v", "libx264", "-preset", "veryfast",
          "-tune", "stillimage", "-r", "25", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
          "-pix_fmt", "yuv420p", "-shortest", str(out)])


def stitch(pngs: list[Path], mp3s: list[Path], out: Path, work: Path | None = None) -> Path:
    work = work or out.parent
    clips = [work / f"clip_{i}.mp4" for i in range(len(pngs))]
    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(scene_clip, pngs, mp3s, clips))
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    _run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
          "-c", "copy", "-movflags", "+faststart", str(out)])
    return out
