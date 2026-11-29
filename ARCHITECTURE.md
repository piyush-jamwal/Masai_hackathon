# Samjhao — Architecture Plan

Source spec: `SAMJHAO_SPEC.md`. This file is the build plan; decisions live in `DECISIONS.md`.

## 1. Shape of the system

```
 Streamlit UI (app.py)
   │  upload / demo doc, persona A (+B), compare toggle, advanced settings
   ▼
 pipeline/run.py  ── orchestrator: run(doc_path, personas, settings, on_step) -> [Result]
   │
   ├─ read.py      preprocess (EXIF, 2000px, HEIC, PDF p1) ─► llm(READ) ─► Doc      [AI]
   │                  cached: cache/{sha}/doc.json
   ├─ (per persona, in parallel threads)
   │   ├─ plan.py     llm(PLAN prompt + persona) ─► Plan                              [AI]
   │   │                cached: cache/{sha}/{pid}/plan.json
   │   ├─ verify.py   quote checks L1/L2, masking, deadline badges, amounts,
   │   │              disclaimer, faithfulness ─► VerifiedPlan                       [rules]
   │   ├─ voice.py    edge-tts (async gather) | piper ─► scene_N.mp3                 [TTS]
   │   ├─ render.py   Jinja-less str.format into templates/scene.html,
   │   │              Playwright screenshot 1080x1920 ─► scene_N.png                 [render]
   │   └─ stitch.py   ffmpeg per scene + concat ─► final.mp4                         [ffmpeg]
   │                    cached: cache/{sha}/{pid}/final.mp4 + result.json
   ▼
 Result: video path, faithfulness badge, actions checklist (with deadline badges),
         step timings, total seconds
```

Voice and render for one persona run concurrently (thread pool: one task renders
all scenes with one browser, the other generates all audio). Length cap (> 75 s
audio → drop optional scene 5) is applied after voice, before stitching.

## 2. AI vs rules (graded)

| Step | AI? | Why |
|---|---|---|
| READ (transcribe + extract facts/actions) | Gemini vision | Needs understanding of a photo |
| PLAN (explain for a persona) | Gemini text | Needs language generation |
| Faithfulness check, ID masking, deadline countdown, amount formatting, disclaimer, persona derivation (rate, font, voice, address), length cap, caching | **Plain code** | Deterministic, can't hallucinate |

All AI calls go through `pipeline/llm.py::llm(prompt, image_path=None, schema=Model)`.
Backends: `gemini` (default, `google-genai`, JSON schema mode) and `ollama` (optional).
Invalid JSON → one retry with "Return valid JSON only" → `LLMError`.
429 / quota → `QuotaError` → orchestrator tries Ollama if reachable, else cache.

## 3. Modules

| File | Responsibility |
|---|---|
| `pipeline/config.py` | Load `.env`, paths, settings dataclass |
| `pipeline/models.py` | Pydantic: Quote, Action, Doc, Scene, Plan (+ internal VerifiedScene, Result) |
| `pipeline/personas.py` | `Persona` dataclass, 7 presets (6 spec + **genz**), `derive(custom)`, voice table + startup voice check |
| `pipeline/prompts.py` | READ and PLAN prompt templates + persona rule strings |
| `pipeline/llm.py` | `llm()` gemini / ollama, retry, error types |
| `pipeline/read.py` | Preprocess + READ, unreadable detection |
| `pipeline/plan.py` | Build prompt from Doc + Persona, call llm |
| `pipeline/verify.py` | All section-12 rules, pure functions, unit tested |
| `pipeline/voice.py` | edge-tts / piper, duration via ffprobe |
| `pipeline/render.py` | HTML scene → PNG via Playwright (sync API, one browser per persona run) |
| `pipeline/stitch.py` | ffmpeg scene clips + concat |
| `pipeline/cache.py` | sha256 keys, json/mp4 get/put, persona hash for custom |
| `pipeline/run.py` | Orchestrator, timings, compare-mode parallelism, error mapping to friendly messages |
| `app.py` | Streamlit UI |
| `scripts/make_demo_docs.py` | Builds 3 fictional demo docs HTML → PNG |
| `scripts/pregen.py` | demo docs × {kid, dadi, student, kisan, genz} → cache |
| `tests/test_verify.py` | Tampered quote dropped, Aadhaar masked, deadline badge past/today/future |

## 4. New persona: Gen Z (user request)

| id | Label | Age | Education | Language | Screen | Voice | Rate | Font | Address | Tone |
|---|---|---:|---|---|---|---|---|---:|---|---|
| `genz` | 😎 Gen Z | 19 | Class 12 | Hinglish | Roman Hinglish | `hi-IN-SwaraNeural` | `+10%` | 1.0 | tum | Casual, meme-y, short punchy lines ("no cap", "fr", "bhai scene ye hai"), but facts stay exact; examples: Insta, UPI, Zomato, exams |

Visual: same template with a `theme` flag → bold dark/neon variant (dark bg, high-contrast neon accent) so the Gen Z video *looks* different in compare mode.

## 5. Caching keys

- `sha = sha256(file bytes)`
- `cache/{sha}/doc.json`
- `cache/{sha}/{persona_key}/plan.json`, `final.mp4`, `result.json`
- `persona_key` = preset id, or `custom-{sha1(fields)[:10]}`
- `DEMO_MODE=1`: only reads `result.json` + `final.mp4`; never imports network clients.

## 6. Error mapping (never a traceback on screen)

| Exception | UI message |
|---|---|
| `Unreadable` (doc.readable false / < 2 scenes) | reason + "Photo dobara lein: seedhi, roshni mein, poora page" |
| `QuotaError` | "Cloud limit — local mode try kar rahe hain" → Ollama / cache |
| `LLMError` | "AI ka jawab samajh nahi aaya — dobara try karein" |
| `DemoCacheMiss` | "Demo mode: is document ka cache nahi hai" |
| `StepError(step)` | "{step} mein dikkat aayi" |
| anything else | generic message; full traceback → `logs/app.log` |

## 7. Build order (single developer, milestone commits)

1. Scaffold, venv, deps, fonts, `.env.example`, DECISIONS/REUSE → **commit**
2. models, personas, prompts, verify + tests → **commit**
3. voice, render (template + fonts), stitch; end-to-end with a fixed `plan.json` → **commit**
4. llm, read, plan, cache, run orchestrator → **commit**
5. demo docs, Streamlit UI (cards, compare, status timings, checklist) → **commit**
6. pregen script, README, test checklist pass → **commit**
