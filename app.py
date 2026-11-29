"""Samjhao — Streamlit UI."""
import queue
import threading
import time
import traceback
from pathlib import Path

import streamlit as st

from pipeline.config import CACHE_DIR, DEMO_DIR, Settings, log
from pipeline.personas import DEFAULT_A, DEFAULT_B, EDUCATIONS, LANGUAGES, PRESETS, Persona, derive
from pipeline.run import PHOTO_HINT, UserError, run
from pipeline.verify import found_ids

st.set_page_config(page_title="Samjhao", page_icon="📄", layout="wide")

st.markdown("""
<style>
  .block-container { padding-top: 1.6rem; }
  div[data-testid="stVideo"] video { max-height: 70vh; border-radius: 14px; }
  .badge-ok { font-weight: 600; }
  .ready { font-size: 0.95rem; opacity: .75; }
</style>""", unsafe_allow_html=True)

st.markdown("## 📄 Samjhao — koi bhi document, aapki bhasha mein, aapke level pe")
st.caption("AI sirf padhta aur samjhata hai. Faithfulness check, ID masking, deadlines, speed — sab plain code.")

DEMO_DOCS = {
    "🏦 Bank KYC letter (Sahyog Sahakari Bank)": "bank_kyc_letter.png",
    "🏫 School circular (Nav Prabhat Public School)": "school_circular.png",
    "🩺 Insurance policy page (Suraksha Kavach)": "insurance_policy.png",
}
CARD_IDS = list(PRESETS) + ["custom"]


# ---------------- persona picker ----------------

def persona_cards(slot: str, default: str) -> Persona:
    key = f"persona_{slot}"
    if key not in st.session_state:
        st.session_state[key] = default
    cols = st.columns(4)
    for i, pid in enumerate(CARD_IDS):
        label = PRESETS[pid].display if pid in PRESETS else "✏️ Apna banao"
        selected = st.session_state[key] == pid
        if cols[i % 4].button(label, key=f"card_{slot}_{pid}", use_container_width=True,
                              type="primary" if selected else "secondary"):
            st.session_state[key] = pid
            st.rerun()
    pid = st.session_state[key]
    if pid != "custom":
        p = PRESETS[pid]
        st.caption(f"{p.age} saal · {p.education} · {p.language} · awaaz {p.rate}")
        return p
    with st.container(border=True):
        c1, c2 = st.columns(2)
        label = c1.text_input("Naam", "Custom", key=f"c_label_{slot}")
        age = c2.slider("Umar", 6, 90, 40, key=f"c_age_{slot}")
        edu = c1.selectbox("Padhai", EDUCATIONS, index=2, key=f"c_edu_{slot}")
        lang = c2.selectbox("Bhasha", LANGUAGES, key=f"c_lang_{slot}")
        gender = st.radio("Awaaz", ["Female", "Male"], horizontal=True, key=f"c_voice_{slot}")
    return derive(label, age, edu, lang, "F" if gender == "Female" else "M")


def save_upload(up) -> Path:
    data = up.getvalue()
    import hashlib
    d = CACHE_DIR / "uploads"
    d.mkdir(parents=True, exist_ok=True)
    p = d / (hashlib.sha256(data).hexdigest()[:16] + Path(up.name).suffix.lower())
    if not p.exists():
        p.write_bytes(data)
    return p


# ---------------- layout ----------------

left, right = st.columns([5, 6], gap="large")

with left:
    st.markdown("#### 1. Document")
    src_mode = st.radio("Source", ["Demo document", "Upload karein"], horizontal=True,
                        label_visibility="collapsed")
    src_path = None
    if src_mode == "Upload karein":
        up = st.file_uploader("Photo ya PDF", type=["jpg", "jpeg", "png", "heic", "heif", "pdf", "webp"])
        if up:
            src_path = save_upload(up)
    else:
        name = st.selectbox("Demo document", list(DEMO_DOCS))
        src_path = DEMO_DIR / DEMO_DOCS[name]
    if src_path and src_path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        with st.expander("Document dekhein"):
            st.image(str(src_path), use_container_width=True)

    st.markdown("#### 2. Kiske liye?")
    persona_a = persona_cards("a", DEFAULT_A)

    compare = st.toggle("⚖️ Compare karo — do logon ke liye do video", value=False)
    persona_b = None
    if compare:
        st.markdown("**Persona B**")
        b_default = DEFAULT_B if st.session_state.get("persona_a") != DEFAULT_B else DEFAULT_A
        persona_b = persona_cards("b", b_default)

    env = Settings.from_env()
    with st.expander("⚙️ Advanced"):
        ai = st.selectbox("AI_BACKEND", ["gemini", "ollama"], index=0 if env.ai_backend == "gemini" else 1)
        tts = st.selectbox("TTS_BACKEND", ["edge", "piper"], index=0 if env.tts_backend == "edge" else 1)
        demo = st.checkbox("DEMO_MODE (sirf cache, internet nahi)", value=env.demo_mode)
    settings = Settings(ai_backend=ai, tts_backend=tts, demo_mode=demo)

    go = st.button("🎬 Video banao", type="primary", use_container_width=True, disabled=src_path is None)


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

    t = threading.Thread(target=worker, daemon=True)
    t0 = time.perf_counter()
    lines: dict[tuple, str] = {}
    with st.status("Video ban raha hai…", expanded=True) as status:
        box = st.empty()
        t.start()
        while t.is_alive() or not events.empty():
            changed = False
            while not events.empty():
                pkey, label, secs = events.get()
                lines[(pkey, label)] = f"✅ {label} ({secs:.1f} s)" if secs is not None else f"⏳ {label}…"
                changed = True
            if changed:
                box.markdown("\n\n".join(lines.values()))
            time.sleep(0.15)
        t.join()
        elapsed = time.perf_counter() - t0
        if "error" in out:
            box.markdown("\n\n".join(v.replace("⏳", "❌") for v in lines.values()))
            status.update(label="Ruk gaya", state="error", expanded=True)
        else:
            status.update(label=f"Video ready in {elapsed:.0f} s" if elapsed >= 3 else
                          f"Video ready in {elapsed:.1f} s (cache)", state="complete", expanded=False)
    return out, elapsed


if go and src_path:
    personas = [persona_a] + ([persona_b] if compare and persona_b else [])
    st.session_state.pop("output", None)
    with right:
        out, elapsed = run_with_progress(src_path, personas, settings)
    st.session_state["output"] = {**out, "elapsed": elapsed}


# ---------------- output ----------------

def show_result(r, elapsed: float, narrow: bool):
    st.markdown(f"**{r.persona_label}**")
    if narrow:
        st.video(r.video_path)
        info = st.container()
    else:
        vcol, info = st.columns([1, 1])
        vcol.video(r.video_path)
    with info:
        st.markdown(f"<span class='badge-ok'>{r.badge}</span>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("##### ✅ Kya karna hai")
            if not r.checklist:
                st.write("Is document mein koi kaam nahi likha hai.")
            for j, item in enumerate(r.checklist):
                extra = " · ".join(x for x in [item.amount, item.deadline_badge] if x)
                st.checkbox(item.what + (f"  \n{extra}" if extra else ""),
                            key=f"chk_{r.persona_key}_{j}")
        tag = "cache se" if r.from_cache else "fresh"
        st.markdown(f"<div class='ready'>⏱️ Video ready in {elapsed:.1f} s ({tag})</div>",
                    unsafe_allow_html=True)
        with st.expander("Step timings"):
            for k, v in r.timings.items():
                st.write(f"{k}: {v} s")
        st.download_button("⬇️ Download MP4", Path(r.video_path).read_bytes(),
                           file_name=f"samjhao_{r.persona_key}.mp4", mime="video/mp4",
                           key=f"dl_{r.persona_key}", use_container_width=True)


with right:
    o = st.session_state.get("output")
    if not o:
        st.info("Document chunein, persona chunein, aur **Video banao** dabayein.")
    elif "error" in o:
        e = o["error"]
        if getattr(e, "kind", "") == "photo":
            st.error(f"📷 {e}")
            if PHOTO_HINT not in str(e):
                st.caption(PHOTO_HINT)
        elif getattr(e, "kind", "") == "demo":
            st.warning(str(e))
        else:
            st.error(str(e))
    else:
        doc, results, _ = o["value"]
        if doc.one_line:
            st.markdown(f"**Document:** {doc.one_line}")
        ids = found_ids(doc.full_text)
        if ids:
            st.caption("🔒 ID numbers masked (video mein kabhi poora number nahi): " + ", ".join(ids))
        if len(results) == 1:
            show_result(results[0], o["elapsed"], narrow=False)
        else:
            cols = st.columns(2)
            for c, r in zip(cols, results):
                with c:
                    show_result(r, o["elapsed"], narrow=True)
