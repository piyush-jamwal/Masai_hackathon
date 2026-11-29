"""Personas: presets + derive() for custom ones. Plain rules, no AI (spec 9.3)."""
import hashlib
import json
from dataclasses import asdict, dataclass, replace

EDUCATIONS = ["No schooling", "Class 5", "Class 8", "Class 10", "Class 12", "Graduate", "Postgraduate"]
LANGUAGES = ["Hindi", "Hinglish", "English", "Marathi", "Bengali", "Tamil", "Telugu",
             "Gujarati", "Kannada", "Malayalam", "Punjabi", "Urdu"]

# (language) -> (female, male) edge-tts voices  (spec 9.4)
VOICES = {
    "Hindi": ("hi-IN-SwaraNeural", "hi-IN-MadhurNeural"),
    "Hinglish": ("hi-IN-SwaraNeural", "hi-IN-MadhurNeural"),
    "English": ("en-IN-NeerjaNeural", "en-IN-PrabhatNeural"),
    "Marathi": ("mr-IN-AarohiNeural", "mr-IN-ManoharNeural"),
    "Bengali": ("bn-IN-TanishaaNeural", "bn-IN-BashkarNeural"),
    "Tamil": ("ta-IN-PallaviNeural", "ta-IN-ValluvarNeural"),
    "Telugu": ("te-IN-ShrutiNeural", "te-IN-MohanNeural"),
    "Gujarati": ("gu-IN-DhwaniNeural", "gu-IN-NiranjanNeural"),
    "Kannada": ("kn-IN-SapnaNeural", "kn-IN-GaganNeural"),
    "Malayalam": ("ml-IN-SobhanaNeural", "ml-IN-MidhunNeural"),
    "Urdu": ("ur-IN-GulNeural", "ur-IN-SalmanNeural"),
    "Punjabi": ("hi-IN-SwaraNeural", "hi-IN-MadhurNeural"),  # fallback: no pa-IN voice
}

# language -> (screen script, narration script)
SCRIPTS = {
    "Hindi": ("Devanagari", "Devanagari"),
    "Marathi": ("Devanagari", "Devanagari"),
    "Hinglish": ("Roman (Latin letters) Hinglish", "Devanagari"),
    "English": ("Latin", "Latin"),
    "Bengali": ("Bengali", "Bengali"),
    "Tamil": ("Tamil", "Tamil"),
    "Telugu": ("Telugu", "Telugu"),
    "Gujarati": ("Gujarati", "Gujarati"),
    "Kannada": ("Kannada", "Kannada"),
    "Malayalam": ("Malayalam", "Malayalam"),
    "Punjabi": ("Gurmukhi", "Devanagari"),  # Hindi voice reads Devanagari
    "Urdu": ("Urdu (Arabic script)", "Urdu (Arabic script)"),
}


@dataclass
class Persona:
    id: str
    label: str
    emoji: str
    age: int
    education: str
    language: str
    gender: str          # "F" | "M"
    voice: str
    rate: str            # edge-tts form, always signed: "+0%"
    font_scale: float
    address: str
    tone: str
    examples: str
    theme: str = "light"  # "light" | "genz"

    @property
    def screen_script(self) -> str:
        return SCRIPTS[self.language][0]

    @property
    def tts_script(self) -> str:
        return SCRIPTS[self.language][1]

    @property
    def reading_rule(self) -> str:
        return reading_rule(self.education)

    @property
    def display(self) -> str:
        return f"{self.emoji} {self.label}"

    def key(self) -> str:
        """Cache key: preset id, or hash of fields for custom personas."""
        if self.id in PRESETS:
            base = PRESETS[self.id]
            return self.id if self.language == base.language else f"{self.id}_{self.language.lower()}"
        h = hashlib.sha1(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:10]
        return f"custom-{h}"


def reading_rule(education: str) -> str:
    if education in ("No schooling", "Class 5"):
        return "Max 8 words per sentence. Only everyday words a child would know."
    if education in ("Class 7", "Class 8", "Class 10"):
        return "Max 12 words per sentence. Simple everyday words."
    if education in ("Class 12", "Graduate"):
        return "Max 18 words per sentence. Plain language."
    return "Concise and professional. No fluff."


def speech_rate(age: int, education: str) -> str:
    pct = -10 if age < 14 else (0 if age < 60 else -20)
    if education == "No schooling":
        pct -= 5
    return f"{pct:+d}%"


def font_scale(age: int) -> float:
    return 1.3 if age >= 60 else (1.15 if age >= 45 else 1.0)


def address_form(language: str, age: int) -> str:
    if language in ("Hindi", "Hinglish", "Punjabi", "Urdu"):
        return "tum" if age < 18 else "aap"
    if language == "Marathi":
        return "tumhi"
    if language == "English":
        return "you"
    return "the respectful form of 'you'"


PRESETS: dict[str, Persona] = {
    "kid": Persona("kid", "Bachcha", "🧒", 12, "Class 7", "Hinglish", "F",
                   "hi-IN-SwaraNeural", "-10%", 1.0, "tum",
                   "Friendly elder sibling", "school, cricket, pocket money"),
    "student": Persona("student", "College student", "🎓", 20, "Graduate", "English", "F",
                       "en-IN-NeerjaNeural", "+0%", 1.0, "you",
                       "Direct, brisk", "hostel, exams, part-time job"),
    "dadi": Persona("dadi", "Dadi / Dada", "👵", 68, "Class 5", "Hindi", "F",
                    "hi-IN-SwaraNeural", "-20%", 1.3, "aap",
                    "Respectful, slow, warm", "ghar, ration, sabzi mandi"),
    "kisan": Persona("kisan", "Kisan", "👨‍🌾", 45, "Class 8", "Hindi", "M",
                     "hi-IN-MadhurNeural", "-10%", 1.15, "aap",
                     "Practical, straightforward", "khet, mandi, fasal"),
    "pro": Persona("pro", "Working professional", "💼", 35, "Postgraduate", "English", "M",
                   "en-IN-PrabhatNeural", "+5%", 1.0, "you",
                   "Concise, no fluff", "office, EMI, salary account"),
    "aai": Persona("aai", "Amma / Aai", "👩", 60, "Class 7", "Marathi", "F",
                   "mr-IN-AarohiNeural", "-15%", 1.2, "tumhi",
                   "Respectful, gentle", "ghar, bazaar"),
    "genz": Persona("genz", "Gen Z", "😎", 19, "Class 12", "Hinglish", "F",
                    "hi-IN-SwaraNeural", "+10%", 1.0, "tum",
                    "Casual Gen Z bestie: short punchy lines, light slang like 'no cap', 'fr', "
                    "'scene ye hai', 'chill', one emoji max per on_screen line; hype but never "
                    "exaggerate facts",
                    "Instagram reels, UPI, Zomato, exams, phone recharge", theme="genz"),
}

DEFAULT_A, DEFAULT_B = "kid", "dadi"


def derive(label: str, age: int, education: str, language: str, gender: str) -> Persona:
    """Custom persona: every derived field comes from plain rules."""
    female, male = VOICES[language]
    return Persona(
        id="custom", label=label.strip() or "Custom", emoji="✏️", age=int(age),
        education=education, language=language, gender=gender,
        voice=female if gender == "F" else male,
        rate=speech_rate(age, education), font_scale=font_scale(age),
        address=address_form(language, age),
        tone="Warm and clear" if age >= 18 else "Friendly elder sibling",
        examples="everyday life at home and in the market" if age >= 18 else "school and games",
    )


# ---- localised UI strings (plain lookup) ----

_UI_LANG = {"Hindi": "hi", "Hinglish": "hinglish", "English": "en", "Marathi": "mr", "Kannada": "kn"}


def ui_lang(p: Persona) -> str:
    """Which wording set to use for labels and badges."""
    return _UI_LANG.get(p.language, "other")


QUOTE_LABEL = {"hi": "दस्तावेज़ में लिखा है:", "hinglish": "Document mein likha hai:",
               "en": "The document says:", "mr": "कागदात लिहिले आहे:", "kn": "ದಾಖಲೆಯಲ್ಲಿ ಬರೆದಿದೆ:",
               "other": "Original:"}

# Preset card labels per page language (plain lookup)
PERSONA_LABELS = {
    "kid": {"hinglish": "Bachcha", "hi": "बच्चा", "en": "Child", "mr": "मूल", "kn": "ಮಗು"},
    "student": {"hinglish": "College student", "hi": "कॉलेज छात्र", "en": "College student",
                "mr": "कॉलेज विद्यार्थी", "kn": "ಕಾಲೇಜು ವಿದ್ಯಾರ್ಥಿ"},
    "dadi": {"hinglish": "Dadi / Dada", "hi": "दादी / दादा", "en": "Grandparent", "mr": "आजी / आजोबा",
             "kn": "ಅಜ್ಜಿ / ಅಜ್ಜ"},
    "kisan": {"hinglish": "Kisan", "hi": "किसान", "en": "Farmer", "mr": "शेतकरी", "kn": "ರೈತ"},
    "pro": {"hinglish": "Working professional", "hi": "नौकरीपेशा", "en": "Working professional",
            "mr": "नोकरदार", "kn": "ಉದ್ಯೋಗಿ"},
    "aai": {"hinglish": "Amma", "hi": "अम्मा", "en": "Mother", "mr": "आई", "kn": "ಅಮ್ಮ"},
    "genz": {"hinglish": "Gen Z", "hi": "Gen Z", "en": "Gen Z", "mr": "Gen Z", "kn": "Gen Z"},
}

LANGUAGE_NATIVE = {"Hinglish": "Hinglish", "Hindi": "हिंदी", "English": "English", "Marathi": "मराठी",
                   "Kannada": "ಕನ್ನಡ", "Bengali": "বাংলা", "Tamil": "தமிழ்", "Telugu": "తెలుగు",
                   "Gujarati": "ગુજરાતી", "Malayalam": "മലയാളം", "Punjabi": "ਪੰਜਾਬੀ", "Urdu": "اردو"}


def localize(p: Persona, language: str, ui: str) -> Persona:
    """Preset persona speaking `language`, labelled in page language `ui`. Custom personas unchanged."""
    if p.id not in PRESETS:
        return p
    base = PRESETS[p.id]
    label = PERSONA_LABELS[p.id].get(ui, base.label)
    if language == base.language:
        return replace(base, label=label)
    female, male = VOICES[language]
    return replace(base, label=label, language=language, voice=female if base.gender == "F" else male,
                   address=address_form(language, base.age))
