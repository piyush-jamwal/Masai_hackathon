# Decisions

- Code lives at the repo root (user choice), not in a `samjhao/` subfolder.
- Python 3.12 in a uv venv (`.venv`); system python is 3.7.
- AI backend: Gemini (user choice). Ollama path is implemented but not installed/tested.
- Added a 7th preset **Gen Z** (`genz`, user request): 19, Class 12, Hinglish, Swara voice at +10%, slangy tone, dark neon theme so it looks different in compare mode.
- Kid and Aai keep the spec's "Class 7" education; reading rule maps Class 7 with Class 8/10 (max 12 words).
- Punjabi: Gurmukhi on screen, Devanagari narration (no pa-IN edge voice; Hindi voice reads it).
- Scene template uses `string.Template` ($vars) because CSS braces clash with `str.format`.
- On-screen text auto-shrinks (JS, after fonts load) if a long line would overflow; quote clamps to 3 lines.
- Faithfulness counts only content scenes; the disclaimer scene is appended after and not counted.
- Scene 5 (if present) is the "optional tip" for the length cap.
- Amount formatting: any non-% amount → ₹ + Indian grouping; percentages kept as written.
- Clips are encoded at 25 fps / 44.1 kHz stereo so the concat demuxer with `-c copy` is safe.
- Piper is optional: not in the default install (heavy); used only if `piper-tts` and `voices/hi_IN-rohan-medium.onnx` exist.
- edge-tts voice list is cached to `cache/edge_voices.json` the first time it is fetched online.
