"""Data contracts (spec section 10)."""
from typing import Literal

from pydantic import BaseModel, Field


class Quote(BaseModel):
    id: str
    text: str
    source_quote: str


class Action(BaseModel):
    id: str
    what: str
    deadline: str | None = None
    amount: str | None = None
    source_quote: str


DocType = Literal["bank", "school", "insurance", "medical", "legal", "government", "utility_bill", "other"]


class Doc(BaseModel):
    readable: bool
    unreadable_reason: str | None = None
    doc_type: DocType = "other"
    doc_language: str = "en"
    one_line: str = ""
    full_text: str = ""
    facts: list[Quote] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)


class Scene(BaseModel):
    title: str
    on_screen: str
    narration_tts: str
    source_quote: str


class PlanItem(BaseModel):
    id: str                    # action id from Doc
    what: str                  # the action, in the persona's language (on-screen script)


class Plan(BaseModel):
    scenes: list[Scene]
    disclaimer_text: str
    doc_summary: str = ""      # what this document is, persona language (UI only)
    checklist: list[PlanItem] = Field(default_factory=list)  # actions, persona language (UI only)


# ---- internal (not sent to the AI) ----

class VerifiedScene(BaseModel):
    title: str
    on_screen: str
    narration_tts: str
    source_quote: str          # canonical, masked; "—" for disclaimer
    deadline_badge: str | None = None
    optional: bool = False     # scene 5 tip; dropped first by length cap
    is_disclaimer: bool = False


class ChecklistItem(BaseModel):
    what: str
    amount: str | None = None
    deadline: str | None = None
    deadline_badge: str | None = None


class VerifiedPlan(BaseModel):
    scenes: list[VerifiedScene]
    total_scenes: int          # content scenes the AI proposed
    kept_scenes: int           # content scenes that survived
    badge: str
    checklist: list[ChecklistItem]


class Result(BaseModel):
    persona_key: str
    persona_label: str
    video_path: str
    badge: str
    checklist: list[ChecklistItem]
    one_line: str = ""
    timings: dict[str, float] = Field(default_factory=dict)
    total_seconds: float = 0.0
    from_cache: bool = False
