"""Voice and wording must match the persona (supervisor feedback)."""
from datetime import date

from pipeline.models import Doc, Quote
from pipeline.personas import GENZ_SLANG, PRESETS, derive, localize
from pipeline.plan import build_prompt


def _sound(p):
    return (p.voice, p.pitch, p.rate)


def test_kid_dadi_genz_sound_different_in_every_language():
    for lang in ["Hinglish", "Hindi", "English", "Kannada", "Marathi"]:
        ps = [localize(PRESETS[k], lang, "en") for k in ("kid", "dadi", "genz")]
        assert len({_sound(p) for p in ps}) == 3, lang
        kid, dadi, genz = ps
        assert int(kid.pitch[:-2]) > 0 > int(dadi.pitch[:-2])
        assert genz.voice != kid.voice   # Gen Z uses the male voice


def test_genz_slang_belongs_to_video_language():
    kn = localize(PRESETS["genz"], "Kannada", "kn")
    assert GENZ_SLANG["Kannada"] in kn.tone
    assert "scene ye hai" not in kn.tone and "no cap" not in kn.tone
    en = localize(PRESETS["genz"], "English", "en")
    assert "no cap" in en.tone and "bhai" not in en.tone


def test_register_reaches_the_prompt():
    doc = Doc(readable=True, facts=[Quote(id="f1", text="t", source_quote="Subject: KYC")])
    dadi = localize(PRESETS["dadi"], "Kannada", "kn")
    prompt = build_prompt(doc, dadi, date(2026, 11, 29))
    assert "Avoid English words" in prompt and "Kannada" in prompt
    pro = build_prompt(doc, PRESETS["pro"], date(2026, 11, 29))
    assert "Keep technical terms" in pro


def test_custom_persona_pitch_and_register():
    old = derive("Nani", 75, "No schooling", "Kannada", "F")
    child = derive("Chintu", 9, "Class 5", "Hindi", "M")
    assert old.pitch == "-15Hz" and old.register == "plain"
    assert child.pitch == "+25Hz"


def test_address_form_follows_persona_not_just_age():
    assert localize(PRESETS["genz"], "Marathi", "mr").address.startswith("tu ")
    assert localize(PRESETS["kid"], "Kannada", "kn").address.startswith("ನೀನು")
    assert localize(PRESETS["dadi"], "Kannada", "kn").address == "ನೀವು"
    assert localize(PRESETS["dadi"], "Marathi", "mr").address == "tumhi"
