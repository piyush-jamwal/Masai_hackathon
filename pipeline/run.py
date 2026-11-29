"""Orchestrator: document → one video per persona. UI-agnostic; reports progress via on_step."""
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Callable

from . import cache
from .config import Settings, log
from .llm import BackendUnavailable, LLMError, QuotaError, ollama_available
from .models import Doc, Plan, Result, VerifiedPlan
from .personas import Persona, ui_lang
from .plan import make_plan
from .read import Unreadable, preprocess, read_doc
from .render import RenderError, render_scenes
from .stitch import StitchError, stitch
from .verify import NotEnoughScenes, apply_length_cap, deadline_badge, filter_doc, parse_iso, verify
from .voice import VoiceError, synthesize

# on_step(persona_key | None, step_label, seconds | None)  — seconds None = started
StepFn = Callable[[str | None, str, float | None], None]


class UserError(Exception):
    """Message is safe to show on screen."""

    def __init__(self, msg: str, kind: str = "error"):
        super().__init__(msg)
        self.kind = kind  # "error" | "photo" | "demo"


PHOTO_HINT = "Photo dobara lein: seedhi, roshni mein, poora page"


def _noop(*_):
    pass


class Timer:
    def __init__(self, on_step: StepFn, key: str | None, label: str, timings: dict):
        self.on_step, self.key, self.label, self.timings = on_step, key, label, timings

    def __enter__(self):
        self.t = time.perf_counter()
        self.on_step(self.key, self.label, None)
        return self

    def __exit__(self, exc_type, *_):
        dt = round(time.perf_counter() - self.t, 1)
        self.timings[self.label] = dt
        if exc_type is None:
            self.on_step(self.key, self.label, dt)


# ---------------- step 1 ----------------

def _ai_call(fn, settings: Settings, on_step: StepFn, key):
    """Run an AI step; on Gemini quota/auth problems fall back to Ollama if it's running."""
    try:
        return fn(settings.ai_backend)
    except (QuotaError, BackendUnavailable) as e:
        log.warning("AI backend %s failed: %s", settings.ai_backend, e)
        if settings.ai_backend == "gemini" and ollama_available():
            on_step(key, "Cloud limit — local mode try kar rahe hain", 0.0)
            return fn("ollama")
        if isinstance(e, BackendUnavailable) and "GEMINI_MODEL" in str(e):
            raise UserError("GEMINI_MODEL galat hai — .env mein sahi model naam daalein") from e
        if isinstance(e, BackendUnavailable) and "GEMINI_API_KEY" in str(e):
            raise UserError("GEMINI_API_KEY .env mein nahi hai — Advanced mein DEMO_MODE use karein") from e
        raise UserError("Cloud limit — abhi AI available nahi. Demo documents cache se chalenge.") from e
    except LLMError as e:
        raise UserError("AI ka jawab samajh nahi aaya — dobara try karein") from e


def get_doc(src: Path, settings: Settings, on_step: StepFn = _noop) -> tuple[str, Doc, dict]:
    timings: dict[str, float] = {}
    sha = cache.file_sha(src)
    ddir = cache.doc_dir(sha)
    doc_path = ddir / "doc.json"
    with Timer(on_step, None, "Document padh rahe hain", timings):
        doc = cache.load(doc_path, Doc)
        if doc is None:
            if settings.demo_mode:
                raise UserError("Demo mode: is document ka cache nahi hai", "demo")
            try:
                img = preprocess(src, ddir)
            except Unreadable as e:
                raise UserError(f"{str(e).rstrip(' .')}. {PHOTO_HINT}", "photo") from e
            doc = _ai_call(lambda b: read_doc(img, b), settings, on_step, None)
            if doc.readable:
                cache.save(doc_path, doc)
    if not doc.readable:
        reason = (doc.unreadable_reason or "Document saaf nahi dikh raha").rstrip(" .")
        raise UserError(f"{reason}. {PHOTO_HINT}", "photo")
    return sha, doc, timings


# ---------------- steps 2-6 ----------------

def _refresh_checklist(result: Result, doc: Doc, persona: Persona, today: date) -> Result:
    """Deadline countdown is plain code: recompute for today even when the video is cached."""
    lang = ui_lang(persona)
    for item in result.checklist:
        d = parse_iso(item.deadline)
        if d:
            item.deadline_badge = deadline_badge(d, today, lang)
    return result


def make_video(sha: str, doc: Doc, persona: Persona, settings: Settings,
               on_step: StepFn = _noop, today: date | None = None) -> Result:
    today = today or date.today()
    t0 = time.perf_counter()
    key = persona.key()
    pdir = cache.persona_dir(sha, key)
    final = pdir / "final.mp4"
    cached = cache.load(pdir / "result.json", Result)
    if cached and final.exists():
        cached.from_cache = True
        cached.total_seconds = round(time.perf_counter() - t0, 2)
        on_step(key, "Cache se video", cached.total_seconds)
        return _refresh_checklist(cached, doc, persona, today)
    if settings.demo_mode:
        raise UserError("Demo mode: is document ka cache nahi hai", "demo")

    timings: dict[str, float] = {}
    doc_ok = filter_doc(doc)

    with Timer(on_step, key, f"{persona.display} ke liye scenes", timings):
        plan = cache.load(pdir / "plan.json", Plan)
        if plan is None:
            plan = _ai_call(lambda b: make_plan(doc_ok, persona, today, b), settings, on_step, key)
            cache.save(pdir / "plan.json", plan)

    with Timer(on_step, key, "Faithfulness check", timings):
        try:
            vp: VerifiedPlan = verify(doc, plan, today, ui_lang(persona))
        except NotEnoughScenes as e:
            (pdir / "plan.json").unlink(missing_ok=True)
            raise UserError(f"{str(e).rstrip(' .')}. {PHOTO_HINT}", "photo") from e

    scenes = vp.scenes
    work = pdir / "work"
    with Timer(on_step, key, "Awaaz + video frames", timings):
        with ThreadPoolExecutor(max_workers=2) as ex:
            f_voice = ex.submit(synthesize, [s.narration_tts for s in scenes], persona.voice,
                                persona.rate, work, settings.tts_backend, persona.language, persona.pitch)
            f_render = ex.submit(render_scenes, scenes, persona, work)
            try:
                mp3s, durs = f_voice.result()
            except VoiceError as e:
                raise UserError(f"Awaaz step mein dikkat: {e}") from e
            try:
                pngs = f_render.result()
            except RenderError as e:
                raise UserError("Video frames step mein dikkat aayi") from e

    kept, _ = apply_length_cap(scenes, durs)
    if len(kept) != len(scenes):  # tip scene dropped → re-render so "n/total" counters stay right
        idx = [i for i, s in enumerate(scenes) if s in kept]
        mp3s = [mp3s[i] for i in idx]
        pngs = render_scenes(kept, persona, work)

    with Timer(on_step, key, "Video jod rahe hain", timings):
        try:
            stitch(pngs, mp3s, final, work)
        except StitchError as e:
            raise UserError("Video jodne mein dikkat aayi (ffmpeg)") from e

    result = Result(persona_key=key, persona_label=persona.display, video_path=str(final),
                    badge=vp.badge, checklist=vp.checklist, one_line=plan.doc_summary.strip() or doc.one_line,
                    timings=timings, total_seconds=round(time.perf_counter() - t0, 1))
    cache.save(pdir / "result.json", result)
    return result


def run(src: Path, personas: list[Persona], settings: Settings,
        on_step: StepFn = _noop) -> tuple[Doc, list[Result], float]:
    """Full pipeline. Raises UserError only (anything else is logged and wrapped)."""
    t0 = time.perf_counter()
    try:
        sha, doc, read_t = get_doc(Path(src), settings, on_step)
        if len(personas) == 1:
            results = [make_video(sha, doc, personas[0], settings, on_step)]
        else:
            with ThreadPoolExecutor(max_workers=len(personas)) as ex:
                futs = [ex.submit(make_video, sha, doc, p, settings, on_step) for p in personas]
                results = [f.result() for f in futs]
        for r in results:
            r.timings = {**read_t, **r.timings}
        return doc, results, round(time.perf_counter() - t0, 1)
    except UserError as e:
        log.info("user error: %s", e)
        raise
    except Exception as e:
        log.error("pipeline crashed: %s\n%s", e, traceback.format_exc())
        raise UserError("Kuch gadbad ho gayi — dobara try karein (details logs/app.log mein)") from e
