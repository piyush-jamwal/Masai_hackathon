# Reuse check

1. `~/Documents/code/video-tutor` was not accessible on this machine (`~/Documents/code` is permission-denied / absent), so nothing was reused from it.
2. `~/Documents/ai-shorts` (the AI shorts project) exists but is Node + Remotion + ElevenLabs; none of it runs in this Python stack.
3. Reused the *idea* from ai-shorts' `validate.mjs`: never trust AI output, validate in plain code and retry/fall back before spending on TTS/render.
4. Its fonts (Inter, Caveat) have no Devanagari, so Noto Sans + Noto Sans Devanagari (+ 8 other Indic/Urdu scripts) were downloaded fresh into `fonts/` (OFL).
5. TTS, rendering (Playwright), stitching (ffmpeg) and the 1080×1920 template were built new per spec sections 8, 13 and 14.
