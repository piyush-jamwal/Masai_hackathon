"""Step 5: scene HTML → 1080x1920 PNG via Playwright (shapes Indic scripts correctly)."""
import html
from pathlib import Path
from string import Template

from .config import FONTS_DIR, TEMPLATES_DIR
from .models import VerifiedScene
from .personas import QUOTE_LABEL, Persona, ui_lang

TEMPLATE = Template((TEMPLATES_DIR / "scene.html").read_text(encoding="utf-8"))


class RenderError(Exception):
    pass


def scene_html(scene: VerifiedScene, idx: int, total: int, persona: Persona) -> str:
    e = html.escape
    badge = f'<div class="badge">{e(scene.deadline_badge)}</div>' if scene.deadline_badge else ""
    progress = "".join(f'<i class="{"on" if i <= idx else ""}"></i>' for i in range(1, total + 1))
    return TEMPLATE.substitute(
        lang={"Devanagari": "hi", "Kannada": "kn"}.get(persona.screen_script, "en"),
        fonts=FONTS_DIR.as_uri(),
        scale=persona.font_scale,
        theme=persona.theme,
        kind="disclaimer" if scene.is_disclaimer else "content",
        persona=e(persona.display),
        index=idx, total=total, progress=progress,
        title=e(scene.title), on_screen=e(scene.on_screen), badge=badge,
        quote_label=e(QUOTE_LABEL[ui_lang(persona)]),
        quote=e(scene.source_quote if scene.is_disclaimer else f"“{scene.source_quote}”"),
    )


def render_html_files(html_paths: list[Path], png_paths: list[Path], width=1080, height=1920):
    """One browser for all pages."""
    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height})
            for h, png in zip(html_paths, png_paths):
                page.goto(h.as_uri())
                page.evaluate("document.fonts.ready.then(() => window.fit && window.fit())")
                page.screenshot(path=str(png))
            browser.close()
    except Exception as e:
        raise RenderError(str(e)) from e


def render_scenes(scenes: list[VerifiedScene], persona: Persona, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    total = len(scenes)
    htmls, pngs = [], []
    for i, sc in enumerate(scenes):
        h = out_dir / f"scene_{i}.html"
        h.write_text(scene_html(sc, i + 1, total, persona), encoding="utf-8")
        htmls.append(h)
        pngs.append(out_dir / f"scene_{i}.png")
    render_html_files(htmls, pngs)
    return pngs
