"""Step 1: preprocess the upload and READ it (AI vision)."""
from pathlib import Path

from PIL import Image, ImageOps

from .llm import llm
from .models import Doc
from .prompts import READ_PROMPT

MAX_PX = 2000
MIN_SHORT_SIDE = 350  # plain rule: smaller than this can't be read reliably


class Unreadable(Exception):
    pass


def preprocess(src: Path, out_dir: Path) -> Path:
    """EXIF-rotate, downscale to 2000 px, HEIC/PDF → JPEG. Returns path of the image to read."""
    out = out_dir / "input.jpg"
    if out.exists():
        return out
    suffix = src.suffix.lower()
    try:
        if suffix == ".pdf":
            import pypdfium2 as pdfium
            pdf = pdfium.PdfDocument(str(src))
            if len(pdf) == 0:
                raise Unreadable("PDF khaali hai")
            page = pdf[0]
            scale = MAX_PX / max(page.get_size())
            img = page.render(scale=max(scale, 1.0)).to_pil()
        else:
            if suffix in (".heic", ".heif"):
                from pillow_heif import register_heif_opener
                register_heif_opener()
            img = Image.open(src)
            img = ImageOps.exif_transpose(img)
    except Unreadable:
        raise
    except Exception as e:
        raise Unreadable(f"File khul nahi payi ({type(e).__name__})") from e

    img = img.convert("RGB")
    if min(img.size) < MIN_SHORT_SIDE:
        raise Unreadable("Photo bahut chhoti hai — paas se, poora page dikhate hue lein")
    img.thumbnail((MAX_PX, MAX_PX))
    img.save(out, "JPEG", quality=90)
    return out


def read_doc(image: Path, backend: str) -> Doc:
    doc = llm(READ_PROMPT, image_path=image, schema=Doc, backend=backend)
    doc.facts = doc.facts[:6]
    doc.actions = doc.actions[:4]
    return doc
