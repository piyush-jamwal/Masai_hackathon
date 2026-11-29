# Samjhao — Document → Personal Explainer Video

Koi bhi document — bank letter, school circular, insurance page — ek minute ki video mein, aapki bhasha mein, aapke level pe. Har scene ke neeche document ki asli line, taaki kuch bhi banaya hua na ho.

- Spec: `SAMJHAO_SPEC.md` · Architecture: `ARCHITECTURE.md` · Decisions: `DECISIONS.md` · Reuse: `REUSE.md`

## Setup (macOS)

```bash
brew install ffmpeg                       # already installed on this machine
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python streamlit google-genai ollama edge-tts playwright \
    pydantic pillow pillow-heif pypdfium2 python-dotenv pytest
.venv/bin/playwright install chromium
cp .env.example .env                      # then fill GEMINI_API_KEY (+ optional GEMINI_MODEL)
```

Get a free key at https://aistudio.google.com/apikey. `GEMINI_MODEL` defaults to `gemini-3.5-flash-lite` if left empty.

## Run

```bash
.venv/bin/streamlit run app.py
```

## Before the demo

```bash
.venv/bin/python -m pytest -q             # plain-code rules (faithfulness, masking, deadlines)
.venv/bin/python scripts/pregen.py        # caches 3 demo docs × 5 languages × kid, dadi, genz (45 videos)
```

Then wifi off + Advanced → DEMO_MODE: the demo docs still play (< 3 s).

`scripts/make_demo_docs.py` regenerates the fictional demo documents with deadlines relative to today
(this changes their hash, so run `pregen.py` again afterwards).

## Personas

🧒 Bachcha · 🎓 College student · 👵 Dadi · 👨‍🌾 Kisan · 💼 Working professional · 👩 Amma / Aai · **😎 Gen Z** (slang of the video language, male voice, dark neon look) · ✏️ Apna banao (custom: age, education, 12 languages, voice).

## For elders, other languages, questions

- **🌐 Page language** (top right): Hinglish, हिंदी, English, मराठी, ಕನ್ನಡ. It also sets the **video language**
  (persona = age/education/tone; page = language).
- **👵 Bade akshar**: large text, big buttons, one simple column, video autoplays, answers are read aloud.
- **💬 Chat** (own panel, with 📜 history per document, saved across restarts): type, tap a ready question, or 🎤 speak. Every answer shows the exact document line it came from;
  if the document doesn't say it, the app says so and tells you whom to ask.

## What is AI and what is not

| AI (Gemini) | Plain code |
|---|---|
| Reading the photo (transcribe, facts, actions) | Faithfulness check (quote must exist in document) |
| Writing scenes for a persona | ID masking (Aadhaar / account / PAN) |
| Answering chat questions (incl. spoken) | Chat answer shown only if its quote is in the document |
| | Deadline countdown, ₹ formatting, disclaimer scene |
| | Speech rate, font size, voice, reading level per persona |
| | Caching, length cap, error handling |
