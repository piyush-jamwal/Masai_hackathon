"""Samjhao — Streamlit UI."""
import hashlib
import queue
import threading
import time
import traceback
from pathlib import Path

import streamlit as st

from pipeline import cache
from pipeline.chat import ChatSession, ask, delete_session, load_sessions, save_session
from pipeline.config import CACHE_DIR, DEMO_DIR, Settings, log
from pipeline.llm import BackendUnavailable, LLMError, QuotaError
from pipeline.personas import (DEFAULT_A, DEFAULT_B, EDUCATIONS, LANGUAGE_NATIVE, LANGUAGES, PERSONA_LABELS,
                                PRESETS, Persona, derive, localize)
from pipeline.run import PHOTO_HINT, UserError, run
from pipeline.ui_text import CHAT_LANGUAGE, QUICK_QUESTIONS, UI_LANGS, VIDEO_LANGUAGE, t, tr
from pipeline.verify import found_ids

st.set_page_config(page_title="Samjhao", page_icon="📄", layout="wide")

BASE_CSS = """
<style>
  header[data-testid="stHeader"] { display: none; }
  .block-container { padding-top: 1.2rem; }
  div[data-testid="stVideo"] video { max-height: 70vh; border-radius: 14px; }
  .badge-ok { font-weight: 600; }
  .ready { font-size: 0.95rem; opacity: .75; }
  .quote { background: #FFF3B0; color: #2A2414; border-left: 6px solid #E2561B; border-radius: 10px;
           padding: .5rem .8rem; margin-top: .4rem; }
</style>"""

ELDER_CSS = """
<style>
  .stApp { background: #FFFDF7; color: #111; }
  .stMarkdown p, .stMarkdown li, label p, [data-testid="stCheckbox"] p, [data-testid="stRadio"] p,
  [data-testid="stCaptionContainer"], [data-testid="stExpander"] summary p, .stAlert p,
  [data-testid="stChatMessage"] p, .quote, div[data-baseweb="select"] div {
      font-size: 1.4rem !important; line-height: 1.55 !important; }
  h2 { font-size: 2.3rem !important; } h4 { font-size: 1.8rem !important; } h5 { font-size: 1.6rem !important; }
  .stButton button, .stDownloadButton button { min-height: 3.8rem; border-width: 2px; border-radius: 14px; }
  .stButton button p, .stDownloadButton button p { font-size: 1.45rem !important; font-weight: 600; }
  .stButton button[kind="primary"] { min-height: 4.6rem; }
  .stButton button[kind="primary"] p { font-size: 1.8rem !important; }
  [data-testid="stCheckbox"] label span { transform: scale(1.4); margin-right: .5rem; }
  [data-testid="stChatInput"] textarea { font-size: 1.4rem !important; min-height: 3.5rem; }
  .ready { font-size: 1.2rem; opacity: .9; }
</style>"""

DEMO_DOCS = {
    "🏦 Bank KYC letter (Sahyog Sahakari Bank)": "bank_kyc_letter.png",
    "🏫 School circular (Nav Prabhat Public School)": "school_circular.png",
    "🩺 Insurance policy page (Suraksha Kavach)": "insurance_policy.png",
}
CARD_IDS = list(PRESETS) + ["custom"]
ENV = Settings.from_env()


# ---------------- top bar: language + elder mode ----------------

def _elder_changed():
    if st.session_state.get("elder"):
        st.session_state["persona_a"] = "dadi"   # sensible default for elders
        st.session_state["compare"] = False


_, c_lang, c_elder = st.columns([6, 2, 3], vertical_alignment="center")
with c_lang:
    lang_name = st.selectbox("🌐", list(UI_LANGS), key="ui_lang_name", label_visibility="collapsed")
L = UI_LANGS[lang_name]
with c_elder:
    elder = st.toggle(t("elder", L), key="elder", on_change=_elder_changed)

st.markdown(BASE_CSS + (ELDER_CSS if elder else ""), unsafe_allow_html=True)
st.markdown(f"## 📄 {t('title', L)}")
if not elder:
    st.caption(t("subtitle", L))


# ---------------- helpers ----------------

def persona_cards(slot: str, default: str) -> Persona:
    key = f"persona_{slot}"
    if key not in st.session_state:
        st.session_state[key] = default
    ncol = 2 if elder else 4
    cols = st.columns(ncol)
    for i, pid in enumerate(CARD_IDS):
        label = (f"{PRESETS[pid].emoji} {PERSONA_LABELS[pid][L]}") if pid in PRESETS else t("custom", L)
        selected = st.session_state[key] == pid
        if cols[i % ncol].button(label, key=f"card_{slot}_{pid}", use_container_width=True,
                                 type="primary" if selected else "secondary"):
            st.session_state[key] = pid
            st.rerun()
    pid = st.session_state[key]
    if pid != "custom":
        p = localize(PRESETS[pid], VIDEO_LANGUAGE[L], L)  # page language decides the video language
        st.caption(f"{p.age} {t('years', L)} · {p.education} · {LANGUAGE_NATIVE[p.language]} · "
                   f"{t('voice_speed', L)} {p.rate}")
        return p
    with st.container(border=True):
        c1, c2 = st.columns(2)
        label = c1.text_input(t("f_name", L), "Custom", key=f"c_label_{slot}")
        age = c2.slider(t("f_age", L), 6, 90, 40, key=f"c_age_{slot}")
        edu = c1.selectbox(t("f_edu", L), EDUCATIONS, index=2, key=f"c_edu_{slot}")
        lang = c2.selectbox(t("f_lang", L), LANGUAGES, key=f"c_lang_{slot}",
                            index=LANGUAGES.index(VIDEO_LANGUAGE[L]), format_func=lambda x: LANGUAGE_NATIVE[x])
        gender = st.radio(t("f_voice", L), [t("female", L), t("male", L)], horizontal=True, key=f"c_voice_{slot}")
    return derive(label, age, edu, lang, "F" if gender == t("female", L) else "M")


def save_upload(up) -> Path:
    data = up.getvalue()
    d = CACHE_DIR / "uploads"
    d.mkdir(parents=True, exist_ok=True)
    p = d / (hashlib.sha256(data).hexdigest()[:16] + Path(up.name).suffix.lower())
    if not p.exists():
        p.write_bytes(data)
    return p


def current_settings() -> Settings:
    return Settings(ai_backend=st.session_state.get("adv_ai", ENV.ai_backend),
                    tts_backend=st.session_state.get("adv_tts", ENV.tts_backend),
                    demo_mode=st.session_state.get("adv_demo", ENV.demo_mode))


# ---------------- layout ----------------

if elder:  # one simple column, top to bottom
    left = right = st.container()
else:
    left, right = st.columns([5, 6], gap="large")

with left:
    st.markdown(f"#### {t('step_doc', L)}")
    opts = [t("src_demo", L), t("src_upload", L)]
    src_mode = st.radio("src", opts, horizontal=True, label_visibility="collapsed")
    src_path, doc_name = None, ""
    if src_mode == opts[1]:
        up = st.file_uploader(t("uploader", L), type=["jpg", "jpeg", "png", "heic", "heif", "pdf", "webp"])
        if up:
            src_path, doc_name = save_upload(up), f"📎 {up.name}"
    else:
        doc_name = st.selectbox(t("src_demo", L), list(DEMO_DOCS), label_visibility="collapsed")
        src_path = DEMO_DIR / DEMO_DOCS[doc_name]
    if src_path and src_path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        with st.expander(t("view_doc", L)):
            st.image(str(src_path), use_container_width=True)

    st.markdown(f"#### {t('step_who', L)}")
    st.info(t("video_lang", L, name=LANGUAGE_NATIVE[VIDEO_LANGUAGE[L]]), icon="🌐")
    persona_a = persona_cards("a", DEFAULT_A)

    persona_b = None
    compare = False
    if not elder:
        compare = st.toggle(t("compare", L), key="compare")
        if compare:
            st.markdown(f"**{t('persona_b', L)}**")
            b_default = DEFAULT_B if st.session_state.get("persona_a") != DEFAULT_B else DEFAULT_A
            persona_b = persona_cards("b", b_default)
        with st.expander(t("advanced", L)):
            st.selectbox("AI_BACKEND", ["gemini", "ollama"], key="adv_ai",
                         index=0 if ENV.ai_backend == "gemini" else 1)
            st.selectbox("TTS_BACKEND", ["edge", "piper"], key="adv_tts",
                         index=0 if ENV.tts_backend == "edge" else 1)
            st.checkbox(t("demo_mode", L), key="adv_demo", value=ENV.demo_mode)
    settings = current_settings()

    go = st.button(t("make", L), type="primary", use_container_width=True, disabled=src_path is None)


# ---------------- run ----------------

def run_with_progress(src: Path, personas: list[Persona], settings: Settings):
    events: queue.Queue = queue.Queue()
    out: dict = {}

    def on_step(pkey, label, secs):
        events.put((pkey, label, secs))

    def worker():
        try:
            out["value"] = run(src, personas, settings, on_step)
        except UserError as e:
            out["error"] = e
        except Exception as e:  # never show a traceback
            log.error("UI worker crash: %s\n%s", e, traceback.format_exc())
            out["error"] = UserError("Kuch gadbad ho gayi — dobara try karein")

    th = threading.Thread(target=worker, daemon=True)
    t0 = time.perf_counter()
    lines: dict[tuple, str] = {}
    with st.status(t("making", L), expanded=True) as status:
        box = st.empty()
        th.start()
        while th.is_alive() or not events.empty():
            changed = False
            while not events.empty():
                pkey, label, secs = events.get()
                label = tr(label, L)
                lines[(pkey, label)] = f"✅ {label} ({secs:.1f} s)" if secs is not None else f"⏳ {label}…"
                changed = True
            if changed:
                box.markdown("\n\n".join(lines.values()))
            time.sleep(0.15)
        th.join()
        elapsed = time.perf_counter() - t0
        if "error" in out:
            box.markdown("\n\n".join(v.replace("⏳", "❌") for v in lines.values()))
            status.update(label=t("stopped", L), state="error", expanded=True)
        else:
            secs = f"{elapsed:.0f}" if elapsed >= 3 else f"{elapsed:.1f}"
            status.update(label=t("ready", L, s=secs), state="complete", expanded=False)
    return out, elapsed


if go and src_path:
    personas = [persona_a] + ([persona_b] if compare and persona_b else [])
    st.session_state.pop("output", None)
    with right:
        out, elapsed = run_with_progress(src_path, personas, settings)
    st.session_state["output"] = {**out, "elapsed": elapsed, "src": str(src_path), "fresh": True,
                                  "doc_name": doc_name}


# ---------------- output ----------------

def show_result(r, elapsed: float, narrow: bool, autoplay: bool):
    st.markdown(f"**{r.persona_label}**")
    if r.one_line:
        st.markdown(f"📄 {r.one_line}")
    if narrow:
        st.video(r.video_path, autoplay=autoplay)
        info = st.container()
    else:
        vcol, info = st.columns([1, 1])
        vcol.video(r.video_path, autoplay=autoplay)
    with info:
        st.markdown(f"<span class='badge-ok'>{r.badge}</span>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(f"##### {t('todo', L)}")
            if not r.checklist:
                st.write(t("no_todo", L))
            for j, item in enumerate(r.checklist):
                extra = " · ".join(x for x in [item.amount, item.deadline_badge] if x)
                st.checkbox(item.what + (f"  \n{extra}" if extra else ""), key=f"chk_{r.persona_key}_{j}")
        tag = t("cache", L) if r.from_cache else t("fresh", L)
        st.markdown(f"<div class='ready'>⏱️ {t('ready', L, s=f'{elapsed:.1f}')} ({tag})</div>",
                    unsafe_allow_html=True)
        if not elder:
            with st.expander(t("timings", L)):
                for k, v in r.timings.items():
                    st.write(f"{tr(k, L)}: {v} s")
        st.download_button(t("download", L), Path(r.video_path).read_bytes(),
                           file_name=f"samjhao_{r.persona_key}.mp4", mime="video/mp4",
                           key=f"dl_{r.persona_key}", use_container_width=True)


def _render_turns(turns, new_answer):
    def one(turn):
        with st.chat_message("user", avatar="🙋"):
            st.markdown((f"{t('you_said', L)}: " if turn.spoken else "") + turn.question)
        with st.chat_message("assistant", avatar="📄"):
            st.markdown(turn.answer)
            if turn.verified and turn.quote:
                st.markdown(f"<div class='quote'>{t('doc_says', L)}: “{_esc(turn.quote)}”</div>",
                            unsafe_allow_html=True)
                st.caption(t("chat_verified", L))
            if turn.audio_path and Path(turn.audio_path).exists():
                st.audio(turn.audio_path, autoplay=turn is new_answer)

    keep = 4 if elder else 6
    if len(turns) > keep:
        with st.expander(f"{t('older', L)} ({len(turns) - keep})"):
            for turn in turns[:-keep]:
                one(turn)
    for turn in turns[-keep:]:
        one(turn)


def chat_panel(current: dict | None):
    """Chat section: history of conversations (left) + the selected conversation (right).

    current = {"sha", "doc", "doc_name"} for the document on screen, or None before any video.
    Only the current document can take new questions; older chats are read-only.
    """
    sessions = load_sessions()
    cur_sha = current["sha"] if current else None
    order = ([cur_sha] if cur_sha else []) + \
        [k for k in sorted(sessions, key=lambda k: sessions[k].updated, reverse=True) if k != cur_sha]
    if st.session_state.get("chat_sel") not in order:
        st.session_state["chat_sel"] = order[0] if order else None

    st.divider()
    with st.container(border=True):
        st.markdown(f"### {t('chat_title', L)}")
        st.caption(t("chat_help", L))
        if elder:
            hist_col, conv_col = st.expander(t("chat_history", L)), st.container()
        else:
            hist_col, conv_col = st.columns([1, 3], gap="medium")

        with hist_col:
            if not elder:
                st.markdown(f"**{t('chat_history', L)}**")
            if not order:
                st.caption(t("chat_none", L))
            for k in order:
                sess = sessions.get(k)
                name = sess.doc_name if sess else current["doc_name"]
                n = len(sess.turns) if sess else 0
                tag = f" · ⭐ {t('this_doc', L)}" if k == cur_sha else ""
                when = f" · {sess.updated[5:].replace('T', ' ')}" if sess and k != cur_sha else ""
                if st.button(f"{name} — {n} {t('questions', L)}{tag}{when}", key=f"sess_{k}",
                             use_container_width=True,
                             type="primary" if k == st.session_state["chat_sel"] else "secondary"):
                    st.session_state["chat_sel"] = k
                    st.rerun()

        with conv_col:
            sel = st.session_state["chat_sel"]
            if sel is None:
                st.info(t("make_first", L))
                return
            session = sessions.get(sel) or ChatSession(sha=sel, doc_name=current["doc_name"], updated="")
            st.markdown(f"**📄 {session.doc_name}**")
            msgs = st.container()
            new_answer = None

            if sel == cur_sha:
                st.caption(t("quick", L))
                qcols = st.columns(2 if elder else 4)
                picked = None
                for i, q in enumerate(QUICK_QUESTIONS[L]):
                    if qcols[i % len(qcols)].button(q, key=f"quick_{i}", use_container_width=True):
                        picked = q
                typed = st.chat_input(t("chat_placeholder", L), accept_audio=True, key="chat_in")
                question, audio = picked, None
                if typed is not None:
                    question = (typed.text or "").strip() or None
                    if typed.audio is not None:
                        audio = (typed.audio.getvalue(), getattr(typed.audio, "type", None) or "audio/wav")
                        question = None
                if question or audio:
                    chat_persona = derive("Chat", 68 if elder else 30, "Class 5" if elder else "Class 10",
                                          CHAT_LANGUAGE[L], "F")
                    with msgs, st.spinner(t("chat_thinking", L)):
                        try:
                            s = current_settings()
                            new_answer = ask(sel, current["doc"], chat_persona, L, session.turns,
                                             question=question, audio=audio,
                                             backend=s.ai_backend, demo_mode=s.demo_mode)
                            session.turns.append(new_answer)
                            session.doc_name = current["doc_name"] or session.doc_name
                            save_session(session)
                        except (QuotaError, BackendUnavailable, LLMError) as e:
                            log.warning("chat failed: %s", e)
                            msg = str(e) if ("Demo" in str(e) or "डेमो" in str(e)) else \
                                "Cloud limit — abhi AI available nahi. Demo documents cache se chalenge."
                            st.warning(tr(msg, L))
                        except Exception as e:
                            log.error("chat crash: %s\n%s", e, traceback.format_exc())
                            st.warning(tr("Kuch gadbad ho gayi — dobara try karein", L))
            else:
                st.info(t("readonly", L))

            with msgs:
                if session.turns:
                    _render_turns(session.turns, new_answer)
                else:
                    st.caption(t("chat_empty", L))
            if session.turns and st.button(f"🗑️ {t('clear_chat', L)}", key="clear_chat"):
                delete_session(sel)
                st.rerun()


def _esc(s: str) -> str:
    import html
    return html.escape(s)


with right:
    o = st.session_state.get("output")
    if not o:
        st.info(t("start_hint", L))
    elif "error" in o:
        e = o["error"]
        msg = tr(str(e), L)
        if getattr(e, "kind", "") == "photo":
            st.error(f"📷 {msg}")
            if PHOTO_HINT not in str(e):
                st.caption(tr(PHOTO_HINT, L))
        elif getattr(e, "kind", "") == "demo":
            st.warning(msg)
        else:
            st.error(msg)
    else:
        doc, results, _ = o["value"]
        fresh = o.pop("fresh", False)
        autoplay = fresh and elder
        if fresh:  # open the chat of the document just explained
            st.session_state["chat_sel"] = cache.file_sha(Path(o["src"]))
        ids = found_ids(doc.full_text)
        if ids:
            st.caption(f"{t('masked', L)}: " + ", ".join(ids))
        if len(results) == 1:
            show_result(results[0], o["elapsed"], narrow=elder, autoplay=autoplay)
        else:
            cols = st.columns(2)
            for c, r in zip(cols, results):
                with c:
                    show_result(r, o["elapsed"], narrow=True, autoplay=False)

_o = st.session_state.get("output")
_cur = None
if _o and "value" in _o:
    _cur = {"sha": cache.file_sha(Path(_o["src"])), "doc": _o["value"][0], "doc_name": _o.get("doc_name", "")}
chat_panel(_cur)
