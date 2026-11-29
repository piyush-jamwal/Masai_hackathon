from datetime import date

import pytest

from pipeline.models import Action, Doc, Plan, Quote, Scene
from pipeline.verify import (NotEnoughScenes, found_ids, apply_length_cap, deadline_badge, format_amount,
                             mask_ids, verify)

FULL = ("Dear Customer, your KYC is due. Account No. 123456789012345. "
        "Please update your KYC by 15 December 2026. "
        "Visit the branch with Aadhaar, PAN and one photo. "
        "Otherwise transactions in your account will be restricted.")

DOC = Doc(
    readable=True, doc_type="bank", doc_language="en", one_line="KYC letter", full_text=FULL,
    facts=[Quote(id="f1", text="KYC due", source_quote="Dear Customer, your KYC is due."),
           Quote(id="f2", text="made up", source_quote="You have won a free car.")],
    actions=[Action(id="a1", what="Update KYC", deadline="2026-12-15", amount=None,
                    source_quote="Please update your KYC by 15 December 2026."),
             Action(id="a2", what="Bring docs", deadline=None, amount=None,
                    source_quote="Visit the branch with Aadhaar, PAN and one photo.")],
)


def sc(q):
    return Scene(title="t", on_screen="o", narration_tts="n", source_quote=q)


def test_tampered_scene_is_dropped():
    plan = Plan(scenes=[sc("Dear Customer, your KYC is due."),
                        sc("Please update your KYC by 15 December 2026."),
                        sc("Your account will be closed and money seized."),  # tampered
                        sc("Visit the branch with Aadhaar, PAN and one photo")],  # punct diff ok
                disclaimer_text="Bank se confirm karein.")
    vp = verify(DOC, plan, date(2026, 11, 28), "hinglish")
    content = [s for s in vp.scenes if not s.is_disclaimer]
    assert len(content) == 3
    assert vp.kept_scenes == 3 and vp.total_scenes == 4
    assert "1 scene removed" in vp.badge
    assert vp.scenes[-1].is_disclaimer  # bank doc → disclaimer appended
    assert all("seized" not in s.source_quote for s in content)


def test_fact_not_in_full_text_cannot_be_used():
    plan = Plan(scenes=[sc("You have won a free car."), sc("Dear Customer, your KYC is due.")],
                disclaimer_text="x")
    with pytest.raises(NotEnoughScenes):
        verify(DOC, plan, date(2026, 11, 28), "en")


def test_fuzzy_match_replaced_with_canonical():
    plan = Plan(scenes=[sc("Please update your KYC by 15 December 2026"),
                        sc("Dear Customer your KYC is due")], disclaimer_text="x")
    vp = verify(DOC, plan, date(2026, 11, 28), "en")
    assert vp.scenes[0].source_quote == "Please update your KYC by 15 December 2026."
    assert vp.scenes[0].deadline_badge == "⏰ 15 Dec · 17 days left"


def test_aadhaar_masked():
    assert mask_ids("Aadhaar 1234 5678 9012 on file") == "Aadhaar XXXX XXXX 9012 on file"
    assert mask_ids("Aadhaar 123456789012") == "Aadhaar XXXX XXXX 9012"


def test_account_and_pan_masked():
    assert mask_ids("A/c 123456789012345") == "A/c XXXXXXXXXXX2345"
    assert mask_ids("PAN ABCDE1234F") == "PAN XXXXXX234F"
    assert mask_ids("Fee ₹2,500 by 15 Dec") == "Fee ₹2,500 by 15 Dec"


def test_deadline_badge_future_today_past():
    today = date(2026, 11, 28)
    assert deadline_badge(date(2026, 12, 15), today, "hinglish") == "⏰ 15 Dec · 17 din baaki"
    assert deadline_badge(today, today, "hinglish") == "⏰ 28 Nov · aaj aakhri din"
    assert deadline_badge(date(2026, 11, 1), today, "hinglish") == "⏰ 1 Nov · deadline nikal gayi"
    assert deadline_badge(date(2026, 12, 15), today, "hi") == "⏰ 15 Dec · 17 दिन बाक़ी"
    assert deadline_badge(date(2026, 12, 15), today, "other") == "⏰ 15 Dec"


def test_amount_indian_grouping():
    assert format_amount("Rs. 125000") == "₹1,25,000"
    assert format_amount("₹1,250.00") == "₹1,250"
    assert format_amount("20%") == "20%"
    assert format_amount("Rs. 8500 / Rs. 9750") == "₹8,500 / ₹9,750"
    assert format_amount("Rs. 300000") == "₹3,00,000"


def test_length_cap_drops_optional():
    from pipeline.models import VerifiedScene as V
    scenes = [V(title="a", on_screen="", narration_tts="", source_quote="q"),
              V(title="b", on_screen="", narration_tts="", source_quote="q", optional=True)]
    s, d = apply_length_cap(scenes, [50, 30])
    assert [x.title for x in s] == ["a"] and d == [50]
    s, d = apply_length_cap(scenes, [30, 30])
    assert len(s) == 2


def test_found_ids_lists_masked_forms():
    assert found_ids("A/c 501002345678912, Aadhaar 1234 5678 9012, PAN ABCDE1234F") == [
        "XXXX XXXX 9012", "XXXXXXXXXXX8912", "XXXXXX234F"]


def test_checklist_uses_persona_language_by_action_id():
    from pipeline.models import PlanItem
    plan = Plan(scenes=[sc("Dear Customer, your KYC is due."), sc("Please update your KYC by 15 December 2026.")],
                disclaimer_text="x", checklist=[PlanItem(id="a1", what="केवाईसी अपडेट करें")])
    vp = verify(DOC, plan, date(2026, 11, 28), "hi")
    assert vp.checklist[0].what == "केवाईसी अपडेट करें"
    assert vp.checklist[1].what == "Bring docs"  # no local text → English fallback


def test_deadline_badge_kannada_marathi():
    today = date(2026, 11, 28)
    assert deadline_badge(date(2026, 12, 15), today, "kn") == "⏰ 15 Dec · 17 ದಿನ ಬಾಕಿ"
    assert deadline_badge(date(2026, 12, 15), today, "mr") == "⏰ 15 Dec · 17 दिवस बाकी"


def test_localize_changes_language_voice_and_cache_key():
    from pipeline.personas import PRESETS, localize
    kid_kn = localize(PRESETS["kid"], "Kannada", "kn")
    assert kid_kn.voice == "kn-IN-SapnaNeural" and kid_kn.label == "ಮಗು" and kid_kn.key() == "kid_kannada"
    dadi_hi = localize(PRESETS["dadi"], "Hindi", "en")
    assert dadi_hi.key() == "dadi" and dadi_hi.label == "Grandparent" and dadi_hi.rate == "-20%"
