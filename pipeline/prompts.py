"""Prompt templates (spec section 11)."""

READ_PROMPT = """You read official documents for people who cannot easily read them. You never invent information.

Read the attached document and return JSON matching the schema.

Rules:
1. full_text: transcribe ALL readable text, in the original language and order.
2. Every source_quote must be copied character-for-character from full_text. Keep each quote short: one sentence or one line.
3. facts: the key information a reader must know (max 6). facts[0] MUST be the document's title or subject line (e.g. "Subject: ..."), quoted exactly.
4. actions: everything the reader must DO (max 4). deadline as ISO date if written, else null. amount exactly as written, else null.
5. readable: false if the photo is too blurry, dark or cropped to read reliably; explain in unreadable_reason.
6. doc_type: one of bank, school, insurance, medical, legal, government, utility_bill, other.
7. Do not repeat ID numbers (Aadhaar, account, PAN) in facts or actions text.
Give each fact and action a short id like f1, f2, a1, a2.
Return JSON only."""

PLAN_PROMPT = """You explain one document to one specific person.

Person: {label}, age {age}, education {education}.
Language: {language_name}. Address them as "{address_form}". Tone: {tone}.
Word choice: {register_rule}
Reading level: {reading_rule}
On-screen text script: {screen_script_rule}
Narration script: {tts_script_rule}
Everyday examples this person knows: {examples_hint}
Today's date: {today}

Document (JSON): {doc_json}

ALLOWED QUOTES (source_quote must be copied exactly from this list; one_line is a summary, NOT a quote):
{allowed_quotes}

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
- source_quote: copy EXACTLY one line from ALLOWED QUOTES that supports this scene (scene 1: use the title/subject quote)

Never add any fact that is not in the document JSON. Examples may only explain meaning, never add facts.
Also return doc_summary: one short line saying what this document is, in the person's language and on-screen script.
Also return checklist: one item per action in the document JSON, with the same id and "what" rewritten simply in the person's language and on-screen script (keep dates and amounts exactly).
Also return disclaimer_text: "This is not advice. Please confirm with {who}." in the person's language and narration script.
Return JSON only."""

RETRY_SUFFIX = "\n\nReturn valid JSON only, matching the schema."

WHO = {"bank": "the bank", "insurance": "the insurance company", "medical": "the doctor",
       "legal": "a lawyer", "government": "the office"}


def who_for(doc_type: str) -> str:
    return WHO.get(doc_type, "the sender")


def screen_rule(persona) -> str:
    s = persona.screen_script
    if persona.language == "Hinglish":
        return "Roman Hinglish (Hindi words written in English letters, e.g. 'Aapko fees bharni hai'). No Devanagari. Use digits for dates and amounts."
    return f"{s} script only. Use digits for dates and amounts on screen (e.g. 13 Dec, ₹8,500)."


def tts_rule(persona) -> str:
    if persona.language == "Hinglish":
        return ("Write the SAME Hinglish sentence in Devanagari script so a Hindi voice reads it well "
                "(English words like 'fees' or 'KYC' also in Devanagari: फीस, केवाईसी).")
    if persona.language == "Punjabi":
        return "Punjabi words written in Devanagari script (read by a Hindi voice)."
    return f"{persona.tts_script} script only. Write numbers and dates as words a speaker would say."
