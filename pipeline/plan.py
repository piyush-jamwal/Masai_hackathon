"""Step 2: PLAN scenes for one persona (AI text)."""
import json
from datetime import date

from .llm import llm
from .models import Doc, Plan
from .personas import Persona
from .prompts import PLAN_PROMPT, screen_rule, tts_rule, who_for

LANGUAGE_NAMES = {"Hinglish": "Hinglish (everyday Hindi-English mix)"}


def build_prompt(doc: Doc, persona: Persona, today: date) -> str:
    # full_text is left out on purpose: scenes may only quote the verified facts/actions.
    doc_json = json.dumps(doc.model_dump(exclude={"full_text", "readable", "unreadable_reason"}),
                          ensure_ascii=False)
    return PLAN_PROMPT.format(
        label=persona.label, age=persona.age, education=persona.education,
        language_name=LANGUAGE_NAMES.get(persona.language, persona.language),
        address_form=persona.address, tone=persona.tone, reading_rule=persona.reading_rule,
        screen_script_rule=screen_rule(persona), tts_script_rule=tts_rule(persona),
        examples_hint=persona.examples, today=today.isoformat(), doc_json=doc_json,
        who=who_for(doc.doc_type),
    )


def make_plan(doc: Doc, persona: Persona, today: date, backend: str) -> Plan:
    return llm(build_prompt(doc, persona, today), schema=Plan, backend=backend)
