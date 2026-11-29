"""Chat: questions about one document. AI answers; plain code decides whether to trust it.

Rule: an answer is shown only if its source_quote is really in the document's full_text.
Otherwise a fixed "not in the document — ask {who}" message is shown (no AI text).
"""
import hashlib
import json
from datetime import date

from pydantic import BaseModel

from . import cache
from .config import log
from .llm import BackendUnavailable, llm
from .models import Doc
from .personas import Persona
from .prompts import screen_rule, tts_rule
from .ui_text import WHO_LOCAL, t
from .verify import mask_ids, quote_in_text
from .voice import synthesize


class AIAnswer(BaseModel):
    question_heard: str        # the question as understood (transcribed if spoken)
    found_in_document: bool
    answer_text: str           # on-screen script
    answer_tts: str            # narration script
    source_quote: str          # exact line from full_text, or ""


class ChatAnswer(BaseModel):
    question: str
    answer: str
    quote: str | None = None
    verified: bool = False
    audio_path: str | None = None
    spoken: bool = False


CHAT_PROMPT = """You answer questions about ONE document for a person who cannot easily read it.

Person: age {age}, education {education}. Language: {language}. Address them as "{address}".
Reading level: {reading_rule}
answer_text script: {screen_rule}
answer_tts script: {tts_rule}
Today's date: {today}

Document full text:
\"\"\"
{full_text}
\"\"\"

Conversation so far:
{history}

{question_block}

Rules:
1. Answer ONLY from the document text. Never guess, never add outside facts or advice.
2. source_quote: copy EXACTLY one sentence or line from the document text that supports the answer.
3. If the document does not answer the question: found_in_document=false, source_quote="".
4. answer_text: max 30 words, simple and warm. answer_tts: same meaning, max 35 words, for a voice.
5. Never repeat ID numbers (Aadhaar, account, PAN).
6. question_heard: the question in the person's language (transcribe it if it was spoken).
Return JSON only."""


def _history(turns: list[ChatAnswer]) -> str:
    if not turns:
        return "(none)"
    return "\n".join(f"Q: {x.question}\nA: {x.answer}" for x in turns[-4:])


def build_prompt(doc: Doc, persona: Persona, question: str | None, turns: list[ChatAnswer], today: date) -> str:
    qb = f"Question: {question}" if question else "The question is in the attached audio recording."
    return CHAT_PROMPT.format(
        age=persona.age, education=persona.education, language=persona.language, address=persona.address,
        reading_rule=persona.reading_rule, screen_rule=screen_rule(persona), tts_rule=tts_rule(persona),
        today=today.isoformat(), full_text=doc.full_text, history=_history(turns), question_block=qb)


def check(ai: AIAnswer, doc: Doc, lang: str) -> tuple[str, str | None, bool]:
    """Plain-code gate. Returns (answer to show, quote, verified)."""
    if ai.found_in_document and ai.source_quote.strip() and quote_in_text(ai.source_quote, doc.full_text):
        return mask_ids(ai.answer_text), mask_ids(ai.source_quote.strip()), True
    who = WHO_LOCAL.get(lang, WHO_LOCAL["en"]).get(doc.doc_type, WHO_LOCAL.get(lang, WHO_LOCAL["en"])["other"])
    return t("chat_not_found", lang, who=who), None, False


def ask(sha: str, doc: Doc, persona: Persona, lang: str, turns: list[ChatAnswer], *,
        question: str | None = None, audio: tuple[bytes, str] | None = None,
        backend: str = "gemini", demo_mode: bool = False, speak: bool = True) -> ChatAnswer:
    """Raises QuotaError/BackendUnavailable/LLMError for the UI to show."""
    raw = audio[0] if audio else question.strip().lower().encode()
    key = hashlib.sha1(lang.encode() + persona.language.encode() + persona.voice.encode()
                       + persona.pitch.encode() + raw).hexdigest()[:16]
    cdir = cache.doc_dir(sha) / "chat"
    hit = cache.load(cdir / f"{key}.json", ChatAnswer)
    if hit:
        return hit
    if demo_mode:
        raise BackendUnavailable(t("chat_offline", lang))

    ai = llm(build_prompt(doc, persona, question, turns, date.today()), schema=AIAnswer,
             backend=backend, audio=audio)
    answer, quote, verified = check(ai, doc, lang)
    heard = (ai.question_heard or "").strip() or (question or "")
    out = ChatAnswer(question=question or heard, answer=answer, quote=quote, verified=verified,
                     spoken=audio is not None)
    if speak:
        tts_text = mask_ids(ai.answer_tts) if verified and ai.answer_tts.strip() else answer
        try:
            paths, _ = synthesize([tts_text], persona.voice, persona.rate, cdir / key, "edge",
                                   persona.language, persona.pitch)
            out.audio_path = str(paths[0])
        except Exception as e:  # voice is a bonus; the text answer still shows
            log.warning("chat voice failed: %s", e)
    cache.save(cdir / f"{key}.json", out)
    log.info("chat q=%r verified=%s", out.question[:80], verified)
    return out



# ---------------- chat history (one conversation per document, saved on disk) ----------------

class ChatSession(BaseModel):
    sha: str
    doc_name: str
    updated: str               # ISO datetime
    turns: list[ChatAnswer] = []


_SESSIONS = cache.CACHE_DIR / "chat_sessions.json"


def load_sessions() -> dict[str, ChatSession]:
    if not _SESSIONS.exists():
        return {}
    try:
        raw = json.loads(_SESSIONS.read_text(encoding="utf-8"))
        return {k: ChatSession.model_validate(v) for k, v in raw.items()}
    except Exception as e:
        log.warning("chat history unreadable: %s", e)
        return {}


def save_session(session: ChatSession):
    from datetime import datetime
    sessions = load_sessions()
    session.updated = datetime.now().isoformat(timespec="minutes")
    sessions[session.sha] = session
    tmp = _SESSIONS.with_suffix(".tmp")
    tmp.write_text(json.dumps({k: v.model_dump() for k, v in sessions.items()}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    tmp.replace(_SESSIONS)


def delete_session(sha: str):
    sessions = load_sessions()
    if sessions.pop(sha, None) is not None:
        _SESSIONS.write_text(json.dumps({k: v.model_dump() for k, v in sessions.items()}, ensure_ascii=False,
                                        indent=1), encoding="utf-8")
