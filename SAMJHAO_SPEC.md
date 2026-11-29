# Samjhao — Document → Personal Explainer Video

**Implementation spec for Claude Code.** Everything needed to build the hackathon demo is in this file.

---

## 0. Instructions for Claude Code

1. Implement in the order of section 21 (build order). Get one end-to-end video working before polishing anything.
2. **Demo-first.** The judges test it live on a laptop. Reliability beats features.
3. Python 3.11+, plain Python (no TypeScript). Simplest working code.
4. Do not stop to ask questions. Pick a sensible default, write it in `DECISIONS.md` (one line each), keep going.
5. Before writing new code, do the **reuse check** (section 5).
6. Commit after each working milestone.
7. Never use AI where a plain rule works (section 3). This is graded.

---

## 1. Context

| Item | Value |
|---|---|
| Event | Masai hackathon (after workshop "How AI Gets Built Now — Tools, Hype, Failure & Hiring") |
| Track | **#6 — "Explain any doc in my language"** |
| Time | **3 hours** total build |
| Team | 3 people |
| Demo | **Live, on a laptop, in front of judges.** Judges may test it themselves |
| Cost | Free tools only (free tiers + open source) |

**One-line pitch:** *Koi bhi document — bank letter, school circular, insurance page — ek minute ki video mein, aapki bhasha mein, aapke level pe. Har baat ke neeche document ki asli line, taaki kuch bhi banaya hua na ho.*

---

## 2. Hackathon evaluation rules (judges score these)

| Criterion | Weight | What it means | What the code must do |
|---|---:|---|---|
| **Does it work as promised?** ("stands true to nature") | **40%** | Works in real time, does what we claim, reliable when judges test it | Upload → video in < 90 s. Never crash on stage. Cache + offline fallback. Clean error for bad photos |
| **Value and impact** ("why it matters, who it helps") | **25%** | Clear user, clear problem, real improvement | Personas for real people (child, elder, farmer). "What you must do" checklist with deadlines |
| **What have we built?** (meaningful AI) | **20%** | Real AI use, right approach, team understands the tech | AI only for reading + explaining. Rules for everything deterministic. Show the faithfulness check |
| **Quality of demonstration** ("how it is shown") | **15%** | Structured pitch, smooth live demo, confident answers | Compare mode (same doc, two personas side by side). Progress steps with timings on screen |

Top 3 teams are selected on the total.

---

## 3. Design rules (from the workshop — judges will check these)

| Workshop principle | How this app follows it |
|---|---|
| **AI predicts, humans judge** | App explains; the person decides what to do. Bank/medical/legal/insurance docs end with a "confirm with bank/doctor/lawyer" scene |
| **Don't use AI where rules work** — rules are faster, cheaper, don't hallucinate | Faithfulness check, ID masking, deadline countdown, speech speed, font size, voice choice, limits = **plain code** |
| **Redesign the workflow, don't bolt AI on** | Today: photo of letter → family WhatsApp → "beta iska matlab kya hai?" → son explains on a phone call. Samjhao replaces that call |
| **Start with why** | Why do people miss deadlines on official letters? They can't read English/legal language, and the explainer (family member) is in another city |
| **Test the riskiest assumption first** | Risk: will an elder trust a video over a family member? Test with 3 real elders before/after the build |
| **Humans own the outcome** | Video never says "do X for sure"; it says what the document says and who to confirm with |

---

## 4. Problem, user, and competition

**User:** anyone who receives an official document they can't fully read — elders, people with low literacy in English, children explaining school notices to parents.

**Competitor judges will name: Google NotebookLM Video Overviews.** It generates video overviews in 80 languages (incl. Hindi) but: can take 30+ minutes, gives a generic summary for everyone, slide-style output, no "what must you do" focus.

| | NotebookLM | Samjhao |
|---|---|---|
| Audience | Same for everyone | Per persona: age + education + language |
| Content | Summary | **What you must do** + deadline + consequence |
| Speed | Often 30+ min | Under 90 s |
| Trust | Slides | **Every scene shows the exact original line** + verified count |
| Privacy | Cloud | Optional fully local mode (Ollama + Piper) |

---

## 5. Reuse check (do this first)

Two existing projects on this machine may already contain working parts:

- `~/Documents/code/video-tutor` — narrated tutorial video generator
- The AI shorts project (vertical shorts generator; look under `~/Documents/code/`)

Look for: TTS code, HTML/image rendering, ffmpeg stitching, 1080×1920 templates, subtitle handling, font setup. Reuse what works. Write 5 lines in `REUSE.md` on what was reused and what was not. If nothing fits, build with section 8.

---

## 6. Acceptance criteria (the demo must do all of these)

1. Upload an image (jpg/png/heic) or PDF → explainer video plays in **under 90 seconds** (first run) and **under 3 seconds** (cached).
2. **Persona is selectable**: 6 presets + a custom persona (section 9).
3. **Compare mode**: same document, two personas → two videos side by side.
4. Every scene shows the original document line at the bottom.
5. Each video shows `Faithfulness: N/N scenes verified against document`.
6. A **"Kya karna hai"** checklist (actions + deadline countdown) appears next to the video.
7. ID numbers (Aadhaar, account numbers, PAN) are masked in the video.
8. Blurry/cropped photo → clear message asking for a new photo (no crash).
9. Works with **wifi off** for prepared demo documents (`DEMO_MODE=1`).
10. Shows total time taken ("Video ready in 48 s").

---

## 7. Pipeline

```
Upload (img/pdf)
  │  preprocess: fix EXIF rotation, downscale to max 2000 px (Pillow);
  │              PDF → first page PNG (pypdfium2) for the Ollama path
  ▼
[1] READ     AI (vision)      → doc.json      once per document (cached by file hash)
  ▼
[2] PLAN     AI (text)        → plan.json     once per persona
  ▼
[3] VERIFY   plain code       → drop scenes whose quote isn't in the document; mask IDs;
  │                             add deadline badges; add disclaimer scene
  ▼
[4] VOICE    edge-tts/Piper   → scene_N.mp3   (parallel per scene)
[5] RENDER   HTML → PNG       → scene_N.png   (Playwright, parallel with voice)
[6] STITCH   ffmpeg           → final.mp4
```

In compare mode, run steps 2–6 for both personas in parallel (`concurrent.futures`).

---

## 8. Stack (all free)

| Job | Default | Offline / open-source alternative | Switch |
|---|---|---|---|
| UI | **Streamlit** | — | — |
| Read + plan | **Gemini API free tier** via `google-genai` SDK. Model from env `GEMINI_MODEL` (use a Flash or Flash-Lite model listed in AI Studio; Gemini 2.5 models were shut down Oct 2026) | **Gemma 4 via Ollama** (`gemma4:e4b`; `gemma4:e2b` on 8 GB RAM). Local, private, slower (~45 s/page) | `AI_BACKEND=gemini\|ollama` |
| Voice | **edge-tts** (free, no key, needs internet) | **Piper TTS**, voice `hi_IN-rohan-medium` (offline) | `TTS_BACKEND=edge\|piper` |
| Render | **Playwright** Chromium screenshots (shapes Devanagari correctly; Pillow breaks Hindi matras) | — | — |
| Fonts | **Noto Sans** + **Noto Sans Devanagari** (+ Tamil/Bengali/etc. if those languages are used), bundled in `fonts/` | — | — |
| Video | **ffmpeg** | — | — |
| Validation | **pydantic** | — | — |
| PDF | **pypdfium2** (no poppler needed) | — | — |

Gemini free-tier notes: limits are per Google Cloud project (each teammate makes their own key/project); free tier may use inputs for training → demo with dummy documents only.

**All AI calls go through one function** `llm(prompt, image_path=None, schema=Model) -> Model` in `pipeline/llm.py`.

```python
# Gemini
from google import genai
from google.genai import types
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
resp = client.models.generate_content(
    model=os.environ["GEMINI_MODEL"],
    contents=[types.Part.from_bytes(data=img_bytes, mime_type=mime), prompt],
    config=types.GenerateContentConfig(
        response_mime_type="application/json", response_schema=schema, temperature=0.2),
)
return schema.model_validate_json(resp.text)

# Ollama
import ollama
r = ollama.chat(model=os.environ.get("OLLAMA_MODEL", "gemma4:e4b"),
                messages=[{"role": "user", "content": prompt, "images": [image_path]}],
                format=schema.model_json_schema(), options={"temperature": 0.2})
return schema.model_validate_json(r["message"]["content"])
```

On invalid JSON: retry once with "Return valid JSON only, matching the schema." Then fail with a clean UI message.

---

## 9. Personas (user selects)

### 9.1 Presets (shown as selectable cards; default compare = **Bachcha vs Dadi**)

| id | Card label | Age | Education | Language | On-screen script | Voice (edge-tts) | Rate | Font scale | Address | Tone + examples |
|---|---|---:|---|---|---|---|---|---:|---|---|
| `kid` | 🧒 Bachcha | 12 | Class 7 | Hinglish | Roman Hinglish | `hi-IN-SwaraNeural` | `-10%` | 1.0 | tum | Friendly elder sibling; school, cricket, pocket money |
| `student` | 🎓 College student | 20 | Graduate (pursuing) | English | Latin | `en-IN-NeerjaNeural` | `+0%` | 1.0 | you | Direct, brisk |
| `dadi` | 👵 Dadi / Dada | 68 | Class 5 | Hindi | Devanagari | `hi-IN-SwaraNeural` (F) / `hi-IN-MadhurNeural` (M) | `-20%` | 1.3 | aap | Respectful, slow; ghar, ration, sabzi mandi |
| `kisan` | 👨‍🌾 Kisan | 45 | Class 8 | Hindi | Devanagari | `hi-IN-MadhurNeural` | `-10%` | 1.15 | aap | Practical; khet, mandi, fasal |
| `pro` | 💼 Working professional | 35 | Postgraduate | English | Latin | `en-IN-PrabhatNeural` | `+5%` | 1.0 | you | Concise, no fluff |
| `aai` | 👩 Aai (Marathi) | 60 | Class 7 | Marathi | Devanagari | `mr-IN-AarohiNeural` | `-15%` | 1.2 | tumhi | Respectful; ghar, bazaar |

### 9.2 Custom persona (card "✏️ Apna banao")

| Field | Input | Options |
|---|---|---|
| Name/label | text | free text, default "Custom" |
| Age | slider | 6–90 |
| Education | select | No schooling, Class 5, Class 8, Class 10, Class 12, Graduate, Postgraduate |
| Language | select | Hindi, Hinglish, English, Marathi, Bengali, Tamil, Telugu, Gujarati, Kannada, Malayalam, Punjabi, Urdu |
| Voice | radio | Female / Male |

### 9.3 Persona rules (plain code — derive everything else from the fields)

| Rule | Logic |
|---|---|
| Reading level | No schooling / Class 5 → max 8 words per sentence, only everyday words · Class 8 / 10 → max 12 words · Class 12 / Graduate → max 18 words · Postgraduate → concise professional |
| Speech rate | age < 14 → `-10%` · 14–59 → `+0%` · ≥ 60 → `-20%` · No schooling → extra `-5%` (edge-tts needs the sign: `+0%`) |
| Font scale | age ≥ 60 → 1.3 · age ≥ 45 → 1.15 · else 1.0 |
| Address form | Hindi/Hinglish: age < 18 → "tum", else "aap" · Marathi: "tumhi" · English: "you" |
| Scripts | Hindi/Marathi → Devanagari on screen + narration · **Hinglish → Roman on screen, Devanagari narration** (Hindi voices mispronounce Roman script) · English → Latin · others → native script |
| Voice | `(language, gender)` → voice table (9.4). At startup run `edge-tts --list-voices`; if a voice is missing, use any voice with that locale |
| Scenes | 4–5 content scenes (+1 disclaimer if needed) |

### 9.4 Voice table (edge-tts; verify at startup)

| Language | Female | Male |
|---|---|---|
| Hindi / Hinglish | `hi-IN-SwaraNeural` | `hi-IN-MadhurNeural` |
| English (India) | `en-IN-NeerjaNeural` | `en-IN-PrabhatNeural` |
| Marathi | `mr-IN-AarohiNeural` | `mr-IN-ManoharNeural` |
| Bengali | `bn-IN-TanishaaNeural` | `bn-IN-BashkarNeural` |
| Tamil | `ta-IN-PallaviNeural` | `ta-IN-ValluvarNeural` |
| Telugu | `te-IN-ShrutiNeural` | `te-IN-MohanNeural` |
| Gujarati | `gu-IN-DhwaniNeural` | `gu-IN-NiranjanNeural` |
| Kannada | `kn-IN-SapnaNeural` | `kn-IN-GaganNeural` |
| Malayalam | `ml-IN-SobhanaNeural` | `ml-IN-MidhunNeural` |
| Urdu | `ur-IN-GulNeural` | `ur-IN-SalmanNeural` |
| Punjabi | use Hindi voice (fallback) | use Hindi voice (fallback) |

Piper (offline): Hindi `hi_IN-rohan-medium`; for other languages fall back to edge-tts or show "offline voice not available".

---

## 10. Data contracts (pydantic models in `pipeline/models.py`)

```python
class Quote(BaseModel):        # used for facts
    id: str
    text: str                  # plain explanation in English (internal)
    source_quote: str          # copied character-for-character from full_text

class Action(BaseModel):
    id: str
    what: str
    deadline: str | None       # ISO date "2026-12-15" or None
    amount: str | None         # as written, e.g. "₹1,250" or None
    source_quote: str

class Doc(BaseModel):
    readable: bool
    unreadable_reason: str | None
    doc_type: Literal["bank", "school", "insurance", "medical", "legal", "government", "utility_bill", "other"]
    doc_language: str          # e.g. "en", "hi"
    one_line: str              # what this document is, in English
    full_text: str             # full transcription in original language and order
    facts: list[Quote]         # max 6
    actions: list[Action]      # max 4

class Scene(BaseModel):
    title: str                 # ≤ 5 words, persona language/script
    on_screen: str             # ≤ 12 words, persona on-screen script
    narration_tts: str         # ≤ 22 words, TTS script (Devanagari for Hindi/Hinglish)
    source_quote: str          # must match one source_quote in Doc

class Plan(BaseModel):
    scenes: list[Scene]        # 4–5
    disclaimer_text: str       # "This is not advice; confirm with ..." in persona language
```

Personas live in `pipeline/personas.py` as a dict of preset dataclasses + `derive(custom_fields) -> Persona` applying section 9.3.

---

## 11. Prompts (in `pipeline/prompts.py`)

### READ (image/PDF attached)

```
You read official documents for people who cannot easily read them. You never invent information.

Read the attached document and return JSON matching the schema.

Rules:
1. full_text: transcribe ALL readable text, in the original language and order.
2. Every source_quote must be copied character-for-character from full_text. Keep each quote short: one sentence or one line.
3. facts: the key information a reader must know (max 6).
4. actions: everything the reader must DO (max 4). deadline as ISO date if written, else null. amount exactly as written, else null.
5. readable: false if the photo is too blurry, dark or cropped to read reliably; explain in unreadable_reason.
6. doc_type: one of bank, school, insurance, medical, legal, government, utility_bill, other.
7. Do not repeat ID numbers (Aadhaar, account, PAN) in facts or actions text.
Return JSON only.
```

### PLAN (doc.json + persona)

```
You explain one document to one specific person.

Person: {label}, age {age}, education {education}.
Language: {language_name}. Address them as "{address_form}". Tone: {tone}.
Reading level: {reading_rule}
On-screen text script: {screen_script_rule}
Narration script: {tts_script_rule}
Everyday examples this person knows: {examples_hint}
Today's date: {today}

Document (JSON): {doc_json}

Make 4-5 scenes in this order:
1. What this document is (one line).
2. What they must do.
3. By when and how much.
4. What happens if they don't.
5. (Optional) One practical tip, only if the document supports it.

For each scene:
- title: max 5 words
- on_screen: max 12 words
- narration_tts: max 22 words, spoken naturally to this person
- source_quote: copy EXACTLY one source_quote from the document JSON that supports this scene

Never add any fact that is not in the document JSON. Examples may only explain meaning, never add facts.
Also return disclaimer_text: "This is not advice. Please confirm with {who}." in the person's language and narration script.
Return JSON only.
```

`{who}` by doc_type: bank → bank, insurance → insurance company, medical → doctor, legal → lawyer, government → the office, else "the sender".

---

## 12. Plain-code rules (`pipeline/verify.py`) — no AI here

| Rule | Logic |
|---|---|
| **Quote check (level 1)** | Each `Doc` source_quote must be found in `full_text` after normalising (lowercase, collapse spaces, strip punctuation). Drop facts/actions that fail |
| **Quote check (level 2)** | Each `Scene.source_quote` must match a surviving `Doc` source_quote: exact after normalising, or `difflib.SequenceMatcher` ratio ≥ 0.92 (then replace with the canonical quote). Otherwise drop the scene |
| **Faithfulness badge** | `kept / total` scenes → "✅ 5/5 verified" or "⚠️ 4/5 verified — 1 scene removed" |
| **Nothing left** | If < 2 scenes survive → error "Document saaf nahi padha gaya — photo dobara lein" |
| **ID masking** | Regex on on_screen, narration_tts and source_quote: Aadhaar `\b\d{4}\s?\d{4}\s?\d{4}\b`, account numbers `\b\d{9,18}\b`, PAN `\b[A-Z]{5}\d{4}[A-Z]\b` → keep last 4 only (`XXXX XXXX 1234`) |
| **Deadline badge** | If a scene's quote matches an action with a deadline → render badge "⏰ 15 Dec · 17 din baaki" (days from today; "aaj aakhri din" if 0; "deadline nikal gayi" if past). Localise the words for Hindi/Hinglish/English; others use the date only |
| **Amounts** | Show amounts with Indian grouping (₹1,25,000) |
| **Disclaimer scene** | Append when doc_type ∈ {bank, insurance, medical, legal, government}: uses `disclaimer_text`, quote box shows "—" |
| **Length cap** | If total audio > 75 s → drop optional scene 5 |
| **Speech rate, font scale, voice** | From persona rules (9.3) |

Unit tests (`tests/test_verify.py`): tampered scene quote is dropped; Aadhaar is masked; deadline badge text for past/today/future dates.

---

## 13. Scene layout (`templates/scene.html`, 1080 × 1920)

```
┌────────────────────────────────┐
│ Samjhao        [👵 Dadi]   2/5 │  top bar
│                                │
│ Title (56px × scale)           │
│                                │
│   ON-SCREEN TEXT               │  84px × scale, bold, centred
│                                │
│   ⏰ 15 Dec · 17 din baaki      │  badge, only if deadline
│                                │
├────────────────────────────────┤
│ 📄 दस्तावेज़ में लिखा है:       │  label (localised)
│ ┌────────────────────────────┐ │
│ │ "exact source_quote"       │ │  40px, highlighted (light yellow),
│ └────────────────────────────┘ │  original document language
└────────────────────────────────┘
```

- Light background, dark text, high contrast. 80 px side margins. Long quotes: max 3 lines, ellipsis.
- Quote label: Hindi "दस्तावेज़ में लिखा है:" · Hinglish "Document mein likha hai:" · English "The document says:" · others "Original:".
- Fonts via `@font-face` from `fonts/`. Render by writing HTML to a temp file and `page.goto("file://...")` so font paths resolve. One browser instance per run; viewport 1080×1920; screenshot.

---

## 14. Voice and video stitching

edge-tts: `await edge_tts.Communicate(text, voice, rate=rate).save(path)`.

Per scene (`pipeline/stitch.py`):
```
ffmpeg -y -loop 1 -i N.png -i N.mp3 -af apad=pad_dur=0.4 -c:v libx264 -preset veryfast \
  -tune stillimage -c:a aac -b:a 128k -pix_fmt yuv420p -shortest N.mp4
```
Then concat all scene files with the concat demuxer (`-f concat -safe 0 -i list.txt -c copy final.mp4`).

---

## 15. UI (`app.py`, Streamlit, `layout="wide"`)

**Header:** "Samjhao — koi bhi document, aapki bhasha mein, aapke level pe"

**Left column — input**
1. Upload (jpg, png, heic, pdf) **or** pick a demo document from a dropdown.
2. **Persona A**: horizontal selectable cards (6 presets + "✏️ Apna banao"). Custom opens the fields from 9.2.
3. Toggle **"Compare karo"** → Persona B cards appear (default: Dadi when A is Bachcha).
4. Big button **"Video banao"**.
5. Expander "Advanced": AI_BACKEND, TTS_BACKEND, DEMO_MODE (defaults from `.env`).

**Right column — output**
1. `st.status` steps with live timings: Document padh rahe hain (4.1 s) → {persona} ke liye scenes (3.0 s) → Faithfulness check → Awaaz → Video.
2. Single mode: one video. Compare mode: two columns, each with persona label + video.
3. Under each video: faithfulness badge · **"Kya karna hai"** checklist (actions, amount, deadline badge) · "Video ready in 48 s" · download button.
4. Unreadable photo → `st.error` with the reason + "Photo dobara lein: seedhi, roshni mein, poora page".

---

## 16. Files

```
samjhao/
  app.py
  pipeline/
    llm.py          # llm() — gemini | ollama
    models.py       # pydantic models
    personas.py     # presets + derive()
    prompts.py
    read.py         # step 1 + preprocessing
    plan.py         # step 2
    verify.py       # step 3 (all section 12 rules)
    voice.py        # step 4 — edge | piper
    render.py       # step 5
    stitch.py       # step 6
    cache.py        # hash-based cache
  templates/scene.html
  fonts/            # Noto Sans, Noto Sans Devanagari (+ others if needed)
  voices/           # Piper .onnx + .json
  demo_docs/        # 3 dummy documents (section 18)
  cache/
  logs/
  scripts/pregen.py # pre-generate demo videos
  tests/test_verify.py
  .env.example
  REUSE.md  DECISIONS.md  README.md
```

---

## 17. Setup

```bash
brew install ffmpeg
pip install streamlit google-genai ollama edge-tts piper-tts playwright pydantic pillow pillow-heif pypdfium2 python-dotenv
playwright install chromium
# optional local mode
ollama pull gemma4:e4b            # gemma4:e2b on 8 GB RAM
# Piper Hindi voice: download hi_IN-rohan-medium (.onnx + .onnx.json) from rhasspy/piper-voices on Hugging Face into voices/
# Fonts: download Noto Sans + Noto Sans Devanagari (OFL) into fonts/
streamlit run app.py
```

`.env.example`:
```
GEMINI_API_KEY=
GEMINI_MODEL=
OLLAMA_MODEL=gemma4:e4b
AI_BACKEND=gemini
TTS_BACKEND=edge
DEMO_MODE=0
```

---

## 18. Demo documents (Claude Code creates these)

Create 3 **dummy** documents as HTML → PNG in `demo_docs/`, realistic layout, **clearly fictional organisation names**, and a small "SAMPLE — FOR DEMO" footer. No real people, banks or ID numbers.

1. **Bank KYC letter** (English, fictional "Sahyog Sahakari Bank"): update KYC by a date ~2 weeks from today, visit branch with Aadhaar + PAN + photo, else account transactions restricted. Include a fake account number (to show masking).
2. **School circular** (English, fictional school): fee deadline with amount, parent-teacher meeting date, items to bring.
3. **Insurance policy page** (English, fictional insurer): co-payment 20%, 30-day waiting period, claim must be filed within 7 days of discharge.

---

## 19. Caching & DEMO_MODE

- Key: `sha256(file bytes)` → `cache/{sha}/doc.json`; `cache/{sha}/{persona_id}/plan.json, final.mp4`. Custom personas key on a hash of their fields.
- READ runs once per document; changing persona only re-runs PLAN onwards.
- `DEMO_MODE=1`: serve from cache only, never touch the network. If not cached, show "Demo mode: is document ka cache nahi hai".
- `scripts/pregen.py`: for each demo doc × {kid, dadi, student, kisan} → generate and cache.

---

## 20. Error handling

| Failure | Behaviour |
|---|---|
| Gemini quota / 429 | Show "Cloud limit — local mode try kar rahe hain", switch to Ollama if available, else cache |
| edge-tts fails | Piper (Hindi); for other languages show the error for that step |
| Playwright fails | Show error with the step name; demo docs still play from cache |
| Invalid JSON twice | "AI ka jawab samajh nahi aaya — dobara try karein" |
| Any exception | Never show a traceback on screen; log to `logs/app.log` |

---

## 21. Build order (3 people, 3 hours)

| Time | Person A — AI | Person B — Video | Person C — UI + demo |
|---|---|---|---|
| T+0–30 | models.py, llm.py (Gemini), READ prompt; freeze JSON schema | Reuse check; voice.py with hard-coded text | Streamlit skeleton; persona cards; demo docs |
| T+30–75 | plan.py, personas.py, PLAN prompt | render.py + template, Hindi fonts | Compare mode layout, status steps |
| T+75–120 | verify.py + unit tests | stitch.py; end-to-end with a fixed plan.json | Wire pipeline into UI; "Kya karna hai" card |
| T+120–150 | Ollama backend; error handling | Piper fallback; speed (parallel scenes) | cache.py, DEMO_MODE, pregen.py |
| T+150–165 | **Integration only** | **Integration only** | Pre-generate all demo videos |
| T+165–180 | **No new code.** Test checklist (section 22), rehearse | | |

---

## 22. Test checklist before the demo

- [ ] Each demo doc × Bachcha and Dadi: fresh run < 90 s, cached < 3 s
- [ ] Hindi renders correctly: "प्रधानमंत्री", "कृपया", "क्षेत्र", "दस्तावेज़" (matras and conjuncts)
- [ ] Fake account number is masked in video
- [ ] Tampered scene is dropped (unit test passes)
- [ ] Wifi off + `DEMO_MODE=1` → demo still works
- [ ] Phone photo of a random printed page → video, or a clean "photo dobara lein"
- [ ] Ollama path works once (if installed)
- [ ] No traceback ever appears on screen

---

## 23. Pitch alignment (for the team, not code)

| Rubric | What to show / say |
|---|---|
| Works (40%) | Judge hands over any document → video in under 90 s, live |
| Impact (25%) | "Beta, iska matlab kya hai?" — the WhatsApp call every Indian family makes. We replace that call |
| AI (20%) | "AI sirf padhta aur samjhata hai. Faithfulness check, masking, deadlines, speed — sab plain code, kyunki wahan AI ki zaroorat nahi." Show the ✅ 5/5 badge |
| Demo (15%) | Same document → Bachcha video vs Dadi video, side by side |
| NotebookLM question | Use the table in section 4 |

---

## 24. Out of scope

Login, database, deployment, mobile app, payments, video editing, multi-page PDFs (first page only), more than 2 personas at once, translating the UI itself.
