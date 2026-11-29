"""Step 3: plain-code rules (spec section 12). No AI in this file."""
import re
import string
from datetime import date
from difflib import SequenceMatcher

from .models import ChecklistItem, Doc, Plan, VerifiedPlan, VerifiedScene

DISCLAIMER_TYPES = {"bank", "insurance", "medical", "legal", "government"}
FUZZY_MIN = 0.92


class NotEnoughScenes(Exception):
    pass


# ---------- normalisation & quote checks ----------

_PUNCT = set(string.punctuation) | set("“”‘’–—…।॥₹•·")


def norm(s: str) -> str:
    s = "".join(" " if ch in _PUNCT else ch for ch in s.lower())
    return " ".join(s.split())


def quote_in_text(quote: str, full_text: str) -> bool:
    q = norm(quote)
    return bool(q) and q in norm(full_text)


def filter_doc(doc: Doc) -> Doc:
    """Level 1: drop facts/actions whose source_quote is not in full_text."""
    return doc.model_copy(update={
        "facts": [f for f in doc.facts if quote_in_text(f.source_quote, doc.full_text)],
        "actions": [a for a in doc.actions if quote_in_text(a.source_quote, doc.full_text)],
    })


def match_quote(scene_quote: str, canonical: list[str]) -> str | None:
    """Level 2: exact (normalised) or fuzzy ≥ 0.92 → canonical quote, else None."""
    q = norm(scene_quote)
    if not q:
        return None
    best, best_ratio = None, 0.0
    for c in canonical:
        nc = norm(c)
        if q == nc:
            return c
        r = SequenceMatcher(None, q, nc).ratio()
        if r > best_ratio:
            best, best_ratio = c, r
    return best if best_ratio >= FUZZY_MIN else None


# ---------- ID masking ----------

_AADHAAR = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")
_ACCOUNT = re.compile(r"\b\d{9,18}\b")
_PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")


def _mask_digits(m: re.Match) -> str:
    raw = m.group(0)
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 12:
        return "XXXX XXXX " + digits[-4:]
    return "X" * (len(digits) - 4) + digits[-4:]


def found_ids(s: str) -> list[str]:
    """Masked forms of every ID number in s (for the '🔒 masked' note in the UI)."""
    out = []
    for rx, f in ((_AADHAAR, _mask_digits), (_ACCOUNT, _mask_digits),
                  (_PAN, lambda m: "XXXXXX" + m.group(0)[-4:])):
        for m in rx.finditer(s):
            out.append(f(m))
        s = rx.sub(" ", s)
    return list(dict.fromkeys(out))


def mask_ids(s: str) -> str:
    s = _AADHAAR.sub(_mask_digits, s)
    s = _ACCOUNT.sub(_mask_digits, s)
    s = _PAN.sub(lambda m: "XXXXXX" + m.group(0)[-4:], s)
    return s


# ---------- deadline badge ----------

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def parse_iso(s: str | None) -> date | None:
    if not s:
        return None
    try:
        return date.fromisoformat(s.strip()[:10])
    except ValueError:
        return None


def deadline_badge(deadline: date, today: date, lang: str) -> str:
    """lang: 'hi' | 'hinglish' | 'en' | 'mr' | 'kn' | 'other'."""
    days = (deadline - today).days
    d = f"{deadline.day} {_MONTHS[deadline.month - 1]}"
    words = {
        "hinglish": ("aaj aakhri din", "deadline nikal gayi", "{n} din baaki"),
        "hi": ("आज आख़िरी दिन", "समय-सीमा निकल गई", "{n} दिन बाक़ी"),
        "en": ("last day today", "deadline passed", "{n} days left"),
        "mr": ("आज शेवटचा दिवस", "मुदत संपली", "{n} दिवस बाकी"),
        "kn": ("ಇಂದು ಕೊನೆಯ ದಿನ", "ಗಡುವು ಮುಗಿದಿದೆ", "{n} ದಿನ ಬಾಕಿ"),
    }
    if lang not in words:
        return f"⏰ {d}"
    today_w, past_w, left_w = words[lang]
    if days == 0:
        tail = today_w
    elif days < 0:
        tail = past_w
    else:
        tail = left_w.format(n=days) if not (lang == "en" and days == 1) else "1 day left"
    return f"⏰ {d} · {tail}"


# ---------- amounts ----------

def indian_group(n: int) -> str:
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return ("-" if n < 0 else "") + s


_MONEY = re.compile(r"(?:₹|rs\.?|inr|rupees?)?\s*(\d[\d,]*)(\.\d+)?(?:\s*/-)?", re.I)


def format_amount(amount: str | None) -> str | None:
    """Every number → ₹ + Indian grouping: 'Rs. 8500 / Rs. 9750' → '₹8,500 / ₹9,750'. '%' kept as written."""
    if not amount or "%" in amount:
        return amount

    def fix(m: re.Match) -> str:
        whole = int(m.group(1).replace(",", ""))
        frac = m.group(2) or ""
        if frac and int(frac[1:] or 0) == 0:
            frac = ""
        return "₹" + indian_group(whole) + frac

    return _MONEY.sub(fix, amount).strip()


# ---------- main ----------

def verify(doc: Doc, plan: Plan, today: date, lang: str) -> VerifiedPlan:
    doc = filter_doc(doc)
    canonical = [f.source_quote for f in doc.facts] + [a.source_quote for a in doc.actions]
    action_by_quote = {norm(a.source_quote): a for a in doc.actions}

    proposed = plan.scenes[:5]
    kept: list[VerifiedScene] = []
    for i, sc in enumerate(proposed):
        q = match_quote(sc.source_quote, canonical)
        if q is None:
            continue
        badge = None
        act = action_by_quote.get(norm(q))
        if act:
            d = parse_iso(act.deadline)
            if d:
                badge = deadline_badge(d, today, lang)
        kept.append(VerifiedScene(
            title=mask_ids(sc.title), on_screen=mask_ids(sc.on_screen),
            narration_tts=mask_ids(sc.narration_tts), source_quote=mask_ids(q),
            deadline_badge=badge, optional=(i == 4),
        ))

    if len(kept) < 2:
        raise NotEnoughScenes("Document saaf nahi padha gaya — photo dobara lein")

    total, n = len(proposed), len(kept)
    if n == total:
        badge_txt = f"✅ Faithfulness: {n}/{total} scenes verified against document"
    else:
        badge_txt = (f"⚠️ Faithfulness: {n}/{total} verified — "
                     f"{total - n} scene{'s' if total - n > 1 else ''} removed")

    if doc.doc_type in DISCLAIMER_TYPES and plan.disclaimer_text.strip():
        kept.append(VerifiedScene(title="⚠️", on_screen=plan.disclaimer_text.strip(),
                                  narration_tts=plan.disclaimer_text.strip(),
                                  source_quote="—", is_disclaimer=True))

    local = {i.id: i.what for i in plan.checklist if i.what.strip()}
    checklist = []
    for a in doc.actions:
        d = parse_iso(a.deadline)
        checklist.append(ChecklistItem(
            what=mask_ids(local.get(a.id) or a.what), amount=format_amount(a.amount),
            deadline=a.deadline, deadline_badge=deadline_badge(d, today, lang) if d else None,
        ))
    return VerifiedPlan(scenes=kept, total_scenes=total, kept_scenes=n,
                        badge=badge_txt, checklist=checklist)


def apply_length_cap(scenes: list[VerifiedScene], durations: list[float], cap: float = 75.0):
    """If total audio > cap, drop the optional tip scene. Returns (scenes, durations)."""
    if sum(durations) <= cap:
        return scenes, durations
    keep = [i for i, s in enumerate(scenes) if not s.optional]
    return [scenes[i] for i in keep], [durations[i] for i in keep]
