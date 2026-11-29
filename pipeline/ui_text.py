"""UI strings in 4 languages. Plain lookup tables — no AI."""

UI_LANGS = {"Hinglish": "hinglish", "हिंदी": "hi", "English": "en", "मराठी": "mr"}

# language name used by the chat persona for each UI language
CHAT_LANGUAGE = {"hinglish": "Hinglish", "hi": "Hindi", "en": "English", "mr": "Marathi"}

T = {
    "title": {
        "hinglish": "Samjhao — koi bhi document, aapki bhasha mein, aapke level pe",
        "hi": "समझाओ — कोई भी दस्तावेज़, आपकी भाषा में, आपके स्तर पर",
        "en": "Samjhao — any document, in your language, at your level",
        "mr": "समजवा — कोणताही कागद, तुमच्या भाषेत, तुमच्या पातळीवर",
    },
    "subtitle": {
        "hinglish": "AI sirf padhta aur samjhata hai. Faithfulness check, ID masking, deadlines — sab plain code.",
        "hi": "AI सिर्फ़ पढ़ता और समझाता है। सच्चाई की जाँच, ID छुपाना, तारीख़ें — सब साधारण नियमों से।",
        "en": "AI only reads and explains. Faithfulness check, ID masking, deadlines — all plain code.",
        "mr": "AI फक्त वाचतो आणि समजावतो. सत्यता तपासणी, ID लपवणे, तारखा — सगळे साध्या नियमांनी.",
    },
    "ui_lang": {"hinglish": "🌐 Page ki bhasha", "hi": "🌐 पेज की भाषा", "en": "🌐 Page language", "mr": "🌐 पानाची भाषा"},
    "elder": {"hinglish": "👵 Bade akshar (buzurgon ke liye)", "hi": "👵 बड़े अक्षर (बुज़ुर्गों के लिए)",
              "en": "👵 Large text (for elders)", "mr": "👵 मोठी अक्षरे (ज्येष्ठांसाठी)"},
    "step_doc": {"hinglish": "1. Document", "hi": "1. दस्तावेज़", "en": "1. Document", "mr": "1. कागद"},
    "src_demo": {"hinglish": "Demo document", "hi": "नमूना दस्तावेज़", "en": "Demo document", "mr": "नमुना कागद"},
    "src_upload": {"hinglish": "Upload karein", "hi": "फ़ोटो डालें", "en": "Upload", "mr": "फोटो टाका"},
    "uploader": {"hinglish": "Photo ya PDF", "hi": "फ़ोटो या PDF", "en": "Photo or PDF", "mr": "फोटो किंवा PDF"},
    "view_doc": {"hinglish": "Document dekhein", "hi": "दस्तावेज़ देखें", "en": "View document", "mr": "कागद पहा"},
    "step_who": {"hinglish": "2. Kiske liye?", "hi": "2. किसके लिए?", "en": "2. For whom?", "mr": "2. कोणासाठी?"},
    "custom": {"hinglish": "✏️ Apna banao", "hi": "✏️ अपना बनाओ", "en": "✏️ Make your own", "mr": "✏️ स्वतः बनवा"},
    "years": {"hinglish": "saal", "hi": "साल", "en": "yrs", "mr": "वर्षे"},
    "voice_speed": {"hinglish": "awaaz", "hi": "आवाज़", "en": "voice", "mr": "आवाज"},
    "f_name": {"hinglish": "Naam", "hi": "नाम", "en": "Name", "mr": "नाव"},
    "f_age": {"hinglish": "Umar", "hi": "उम्र", "en": "Age", "mr": "वय"},
    "f_edu": {"hinglish": "Padhai", "hi": "पढ़ाई", "en": "Education", "mr": "शिक्षण"},
    "f_lang": {"hinglish": "Bhasha", "hi": "भाषा", "en": "Language", "mr": "भाषा"},
    "f_voice": {"hinglish": "Awaaz", "hi": "आवाज़", "en": "Voice", "mr": "आवाज"},
    "female": {"hinglish": "Mahila", "hi": "महिला", "en": "Female", "mr": "स्त्री"},
    "male": {"hinglish": "Purush", "hi": "पुरुष", "en": "Male", "mr": "पुरुष"},
    "compare": {"hinglish": "⚖️ Compare karo — do logon ke liye do video",
                "hi": "⚖️ तुलना करें — दो लोगों के लिए दो वीडियो",
                "en": "⚖️ Compare — two videos for two people", "mr": "⚖️ तुलना करा — दोन लोकांसाठी दोन व्हिडिओ"},
    "persona_b": {"hinglish": "Persona B", "hi": "दूसरा व्यक्ति", "en": "Person B", "mr": "दुसरी व्यक्ती"},
    "advanced": {"hinglish": "⚙️ Advanced", "hi": "⚙️ उन्नत", "en": "⚙️ Advanced", "mr": "⚙️ प्रगत"},
    "demo_mode": {"hinglish": "DEMO_MODE (sirf cache, internet nahi)", "hi": "DEMO_MODE (सिर्फ़ cache, इंटरनेट नहीं)",
                  "en": "DEMO_MODE (cache only, no internet)", "mr": "DEMO_MODE (फक्त cache, इंटरनेट नाही)"},
    "make": {"hinglish": "🎬 Video banao", "hi": "🎬 वीडियो बनाओ", "en": "🎬 Make video", "mr": "🎬 व्हिडिओ बनवा"},
    "making": {"hinglish": "Video ban raha hai…", "hi": "वीडियो बन रहा है…", "en": "Making video…", "mr": "व्हिडिओ बनत आहे…"},
    "stopped": {"hinglish": "Ruk gaya", "hi": "रुक गया", "en": "Stopped", "mr": "थांबले"},
    "ready": {"hinglish": "Video ready in {s} s", "hi": "वीडियो {s} सेकंड में तैयार", "en": "Video ready in {s} s",
              "mr": "व्हिडिओ {s} सेकंदात तयार"},
    "cache": {"hinglish": "cache se", "hi": "cache से", "en": "from cache", "mr": "cache मधून"},
    "fresh": {"hinglish": "naya", "hi": "नया", "en": "fresh", "mr": "नवीन"},
    "start_hint": {"hinglish": "Document chunein, persona chunein, aur **Video banao** dabayein.",
                   "hi": "दस्तावेज़ चुनें, व्यक्ति चुनें, और **वीडियो बनाओ** दबाएँ।",
                   "en": "Pick a document, pick a person, and press **Make video**.",
                   "mr": "कागद निवडा, व्यक्ती निवडा, आणि **व्हिडिओ बनवा** दाबा."},
    "document": {"hinglish": "Document", "hi": "दस्तावेज़", "en": "Document", "mr": "कागद"},
    "masked": {"hinglish": "🔒 ID numbers chhupaye gaye (video mein kabhi poora number nahi)",
               "hi": "🔒 ID नंबर छुपाए गए (वीडियो में कभी पूरा नंबर नहीं)",
               "en": "🔒 ID numbers masked (never shown in full in the video)",
               "mr": "🔒 ID क्रमांक लपवले (व्हिडिओमध्ये कधीही पूर्ण क्रमांक नाही)"},
    "todo": {"hinglish": "✅ Kya karna hai", "hi": "✅ क्या करना है", "en": "✅ What you must do", "mr": "✅ काय करायचे"},
    "no_todo": {"hinglish": "Is document mein koi kaam nahi likha hai.", "hi": "इस दस्तावेज़ में कोई काम नहीं लिखा है।",
                "en": "This document asks you to do nothing.", "mr": "या कागदात कोणतेही काम लिहिलेले नाही."},
    "timings": {"hinglish": "Step timings", "hi": "हर कदम का समय", "en": "Step timings", "mr": "प्रत्येक टप्प्याचा वेळ"},
    "download": {"hinglish": "⬇️ Video download karein", "hi": "⬇️ वीडियो डाउनलोड करें", "en": "⬇️ Download MP4",
                 "mr": "⬇️ व्हिडिओ डाउनलोड करा"},
    # chat
    "chat_title": {"hinglish": "💬 Document se sawaal poochhein", "hi": "💬 दस्तावेज़ से सवाल पूछें",
                   "en": "💬 Ask about this document", "mr": "💬 कागदाबद्दल प्रश्न विचारा"},
    "chat_help": {"hinglish": "Likh kar ya 🎤 bol kar poochhein. Jawab sirf document mein likhi baat se aayega.",
                  "hi": "लिखकर या 🎤 बोलकर पूछें। जवाब सिर्फ़ दस्तावेज़ में लिखी बात से आएगा।",
                  "en": "Type or 🎤 speak. Answers come only from what the document says.",
                  "mr": "लिहून किंवा 🎤 बोलून विचारा. उत्तर फक्त कागदात लिहिलेल्या गोष्टींवरून येईल."},
    "chat_placeholder": {"hinglish": "Apna sawaal likhein…", "hi": "अपना सवाल लिखें…", "en": "Type your question…",
                         "mr": "तुमचा प्रश्न लिहा…"},
    "chat_thinking": {"hinglish": "Document mein dhoondh rahe hain…", "hi": "दस्तावेज़ में ढूँढ रहे हैं…",
                      "en": "Searching the document…", "mr": "कागदात शोधत आहोत…"},
    "chat_verified": {"hinglish": "✅ Document se verified", "hi": "✅ दस्तावेज़ से जाँचा गया",
                      "en": "✅ Verified against the document", "mr": "✅ कागदावरून तपासले"},
    "chat_not_found": {"hinglish": "Yeh baat document mein nahi likhi hai. Kripya {who} se poochhein.",
                       "hi": "यह बात दस्तावेज़ में नहीं लिखी है। कृपया {who} से पूछें।",
                       "en": "The document does not say this. Please ask {who}.",
                       "mr": "ही गोष्ट कागदात लिहिलेली नाही. कृपया {who} यांना विचारा."},
    "chat_offline": {"hinglish": "Demo mode mein sirf pehle poochhe gaye sawaal chalte hain (internet nahi).",
                     "hi": "डेमो मोड में सिर्फ़ पहले पूछे गए सवाल चलते हैं (इंटरनेट नहीं)।",
                     "en": "In demo mode only previously asked questions work (no internet).",
                     "mr": "डेमो मोडमध्ये फक्त आधी विचारलेले प्रश्न चालतात (इंटरनेट नाही)."},
    "you_said": {"hinglish": "🎤 Aapne kaha", "hi": "🎤 आपने कहा", "en": "🎤 You said", "mr": "🎤 तुम्ही म्हणालात"},
    "doc_says": {"hinglish": "📄 Document mein likha hai", "hi": "📄 दस्तावेज़ में लिखा है",
                 "en": "📄 The document says", "mr": "📄 कागदात लिहिले आहे"},
    "clear_chat": {"hinglish": "Chat saaf karein", "hi": "बातचीत साफ़ करें", "en": "Clear chat", "mr": "गप्पा साफ करा"},
}

QUICK_QUESTIONS = {
    "hinglish": ["Mujhe kya karna hai?", "Kab tak karna hai?", "Kitne paise lagenge?", "Nahi kiya to kya hoga?"],
    "hi": ["मुझे क्या करना है?", "कब तक करना है?", "कितने पैसे लगेंगे?", "नहीं किया तो क्या होगा?"],
    "en": ["What do I have to do?", "By when?", "How much will it cost?", "What if I don't?"],
    "mr": ["मला काय करायचे आहे?", "कधीपर्यंत करायचे?", "किती पैसे लागतील?", "नाही केले तर काय होईल?"],
}

WHO_LOCAL = {
    "hinglish": {"bank": "bank", "insurance": "insurance company", "medical": "doctor", "legal": "vakil",
                 "government": "daftar", "school": "school", "other": "bhejne wale"},
    "hi": {"bank": "बैंक", "insurance": "बीमा कंपनी", "medical": "डॉक्टर", "legal": "वकील",
           "government": "दफ़्तर", "school": "स्कूल", "other": "भेजने वाले"},
    "en": {"bank": "the bank", "insurance": "the insurance company", "medical": "the doctor",
           "legal": "a lawyer", "government": "the office", "school": "the school", "other": "the sender"},
    "mr": {"bank": "बँक", "insurance": "विमा कंपनी", "medical": "डॉक्टर", "legal": "वकील",
           "government": "कार्यालय", "school": "शाळा", "other": "पाठवणारे"},
}

# Pipeline messages are written in Hinglish; translate known phrases for display.
PHRASES = [
    ("Document padh rahe hain", {"hi": "दस्तावेज़ पढ़ रहे हैं", "en": "Reading the document", "mr": "कागद वाचत आहोत"}),
    ("ke liye scenes", {"hi": "के लिए सीन", "en": "— writing scenes", "mr": "साठी दृश्ये"}),
    ("Faithfulness check", {"hi": "सच्चाई की जाँच", "en": "Faithfulness check", "mr": "सत्यता तपासणी"}),
    ("Awaaz + video frames", {"hi": "आवाज़ + वीडियो फ़्रेम", "en": "Voice + video frames", "mr": "आवाज + व्हिडिओ फ्रेम"}),
    ("Video jod rahe hain", {"hi": "वीडियो जोड़ रहे हैं", "en": "Joining the video", "mr": "व्हिडिओ जोडत आहोत"}),
    ("Cache se video", {"hi": "cache से वीडियो", "en": "Video from cache", "mr": "cache मधून व्हिडिओ"}),
    ("Photo dobara lein: seedhi, roshni mein, poora page",
     {"hi": "फ़ोटो दोबारा लें: सीधी, रोशनी में, पूरा पेज", "en": "Please retake the photo: straight, in good light, full page",
      "mr": "फोटो पुन्हा घ्या: सरळ, उजेडात, पूर्ण पान"}),
    ("Demo mode: is document ka cache nahi hai",
     {"hi": "डेमो मोड: इस दस्तावेज़ का cache नहीं है", "en": "Demo mode: this document is not cached",
      "mr": "डेमो मोड: या कागदाचा cache नाही"}),
    ("Cloud limit — abhi AI available nahi. Demo documents cache se chalenge.",
     {"hi": "क्लाउड सीमा — अभी AI उपलब्ध नहीं। नमूना दस्तावेज़ cache से चलेंगे।",
      "en": "Cloud limit — AI unavailable right now. Demo documents still play from cache.",
      "mr": "क्लाउड मर्यादा — सध्या AI उपलब्ध नाही. नमुना कागद cache मधून चालतील."}),
    ("Kuch gadbad ho gayi — dobara try karein",
     {"hi": "कुछ गड़बड़ हो गई — दोबारा कोशिश करें", "en": "Something went wrong — please try again",
      "mr": "काहीतरी चुकले — पुन्हा प्रयत्न करा"}),
    ("AI ka jawab samajh nahi aaya — dobara try karein",
     {"hi": "AI का जवाब समझ नहीं आया — दोबारा कोशिश करें", "en": "Couldn't understand the AI's answer — please try again",
      "mr": "AI चे उत्तर समजले नाही — पुन्हा प्रयत्न करा"}),
]


def t(key: str, lang: str, **kw) -> str:
    s = T[key].get(lang) or T[key]["hinglish"]
    return s.format(**kw) if kw else s


def tr(msg: str, lang: str) -> str:
    """Translate known Hinglish pipeline phrases inside msg."""
    if lang == "hinglish":
        return msg
    for src, dst in PHRASES:
        if src in msg and lang in dst:
            msg = msg.replace(src, dst[lang])
    return msg


# ---------------- Kannada (ಕನ್ನಡ) + strings added later ----------------

UI_LANGS["ಕನ್ನಡ"] = "kn"
CHAT_LANGUAGE["kn"] = "Kannada"
VIDEO_LANGUAGE = CHAT_LANGUAGE  # page language decides the video language too

_KN = {
    "title": "ಸಮಝಾವೋ — ಯಾವುದೇ ದಾಖಲೆ, ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ, ನಿಮ್ಮ ಮಟ್ಟದಲ್ಲಿ",
    "subtitle": "AI ಓದುತ್ತದೆ ಮತ್ತು ವಿವರಿಸುತ್ತದೆ ಅಷ್ಟೆ. ಸತ್ಯ ಪರಿಶೀಲನೆ, ID ಮರೆಮಾಚುವಿಕೆ, ಗಡುವುಗಳು — ಎಲ್ಲವೂ ಸರಳ ನಿಯಮಗಳಿಂದ.",
    "ui_lang": "🌐 ಪುಟದ ಭಾಷೆ", "elder": "👵 ದೊಡ್ಡ ಅಕ್ಷರ (ಹಿರಿಯರಿಗಾಗಿ)",
    "step_doc": "1. ದಾಖಲೆ", "src_demo": "ಮಾದರಿ ದಾಖಲೆ", "src_upload": "ಫೋಟೋ ಹಾಕಿ", "uploader": "ಫೋಟೋ ಅಥವಾ PDF",
    "view_doc": "ದಾಖಲೆ ನೋಡಿ", "step_who": "2. ಯಾರಿಗಾಗಿ?", "custom": "✏️ ನಿಮ್ಮದೇ ಮಾಡಿ", "years": "ವರ್ಷ",
    "voice_speed": "ಧ್ವನಿ", "f_name": "ಹೆಸರು", "f_age": "ವಯಸ್ಸು", "f_edu": "ಶಿಕ್ಷಣ", "f_lang": "ಭಾಷೆ",
    "f_voice": "ಧ್ವನಿ", "female": "ಮಹಿಳೆ", "male": "ಪುರುಷ",
    "compare": "⚖️ ಹೋಲಿಕೆ — ಇಬ್ಬರಿಗೆ ಎರಡು ವಿಡಿಯೋ", "persona_b": "ಎರಡನೇ ವ್ಯಕ್ತಿ", "advanced": "⚙️ ಸುಧಾರಿತ",
    "demo_mode": "DEMO_MODE (cache ಮಾತ್ರ, ಇಂಟರ್ನೆಟ್ ಇಲ್ಲ)", "make": "🎬 ವಿಡಿಯೋ ಮಾಡಿ",
    "making": "ವಿಡಿಯೋ ತಯಾರಾಗುತ್ತಿದೆ…", "stopped": "ನಿಂತಿದೆ", "ready": "ವಿಡಿಯೋ {s} ಸೆಕೆಂಡಿನಲ್ಲಿ ಸಿದ್ಧ",
    "cache": "cache ನಿಂದ", "fresh": "ಹೊಸದು",
    "start_hint": "ದಾಖಲೆ ಆರಿಸಿ, ವ್ಯಕ್ತಿಯನ್ನು ಆರಿಸಿ, ಮತ್ತು **ವಿಡಿಯೋ ಮಾಡಿ** ಒತ್ತಿ.",
    "document": "ದಾಖಲೆ", "masked": "🔒 ID ಸಂಖ್ಯೆಗಳನ್ನು ಮರೆಮಾಡಲಾಗಿದೆ (ವಿಡಿಯೋದಲ್ಲಿ ಪೂರ್ಣ ಸಂಖ್ಯೆ ಎಂದೂ ಇಲ್ಲ)",
    "todo": "✅ ಏನು ಮಾಡಬೇಕು", "no_todo": "ಈ ದಾಖಲೆಯಲ್ಲಿ ಯಾವುದೇ ಕೆಲಸ ಬರೆದಿಲ್ಲ.", "timings": "ಪ್ರತಿ ಹಂತದ ಸಮಯ",
    "download": "⬇️ ವಿಡಿಯೋ ಡೌನ್‌ಲೋಡ್",
    "chat_title": "💬 ದಾಖಲೆಯ ಬಗ್ಗೆ ಪ್ರಶ್ನೆ ಕೇಳಿ",
    "chat_help": "ಬರೆದು ಅಥವಾ 🎤 ಮಾತನಾಡಿ ಕೇಳಿ. ಉತ್ತರ ದಾಖಲೆಯಲ್ಲಿ ಬರೆದಿರುವುದರಿಂದ ಮಾತ್ರ ಬರುತ್ತದೆ.",
    "chat_placeholder": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಬರೆಯಿರಿ…", "chat_thinking": "ದಾಖಲೆಯಲ್ಲಿ ಹುಡುಕುತ್ತಿದ್ದೇವೆ…",
    "chat_verified": "✅ ದಾಖಲೆಯೊಂದಿಗೆ ಪರಿಶೀಲಿಸಲಾಗಿದೆ",
    "chat_not_found": "ಈ ವಿಷಯ ದಾಖಲೆಯಲ್ಲಿ ಬರೆದಿಲ್ಲ. ದಯವಿಟ್ಟು {who} ಅವರನ್ನು ಕೇಳಿ.",
    "chat_offline": "ಡೆಮೋ ಮೋಡ್‌ನಲ್ಲಿ ಹಿಂದೆ ಕೇಳಿದ ಪ್ರಶ್ನೆಗಳು ಮಾತ್ರ ಕೆಲಸ ಮಾಡುತ್ತವೆ (ಇಂಟರ್ನೆಟ್ ಇಲ್ಲ).",
    "you_said": "🎤 ನೀವು ಹೇಳಿದ್ದು", "doc_says": "📄 ದಾಖಲೆಯಲ್ಲಿ ಬರೆದಿದೆ", "clear_chat": "ಮಾತುಕತೆ ಅಳಿಸಿ",
}
for _k, _v in _KN.items():
    T[_k]["kn"] = _v

T.update({
    "video_lang": {"hinglish": "🎬 Video ki bhasha: **{name}** (page ki bhasha se)",
                   "hi": "🎬 वीडियो की भाषा: **{name}** (पेज की भाषा से)",
                   "en": "🎬 Video language: **{name}** (from page language)",
                   "mr": "🎬 व्हिडिओची भाषा: **{name}** (पानाच्या भाषेनुसार)",
                   "kn": "🎬 ವಿಡಿಯೋ ಭಾಷೆ: **{name}** (ಪುಟದ ಭಾಷೆಯಿಂದ)"},
    "chat_history": {"hinglish": "📜 Chat history", "hi": "📜 पुरानी बातचीत", "en": "📜 Chat history",
                     "mr": "📜 जुन्या गप्पा", "kn": "📜 ಹಿಂದಿನ ಮಾತುಕತೆಗಳು"},
    "chat_none": {"hinglish": "Abhi koi chat nahi.", "hi": "अभी कोई बातचीत नहीं।", "en": "No chats yet.",
                  "mr": "अजून गप्पा नाहीत.", "kn": "ಇನ್ನೂ ಮಾತುಕತೆ ಇಲ್ಲ."},
    "chat_empty": {"hinglish": "Abhi tak koi sawaal nahi — neeche poochhein 👇",
                   "hi": "अभी तक कोई सवाल नहीं — नीचे पूछें 👇", "en": "No questions yet — ask below 👇",
                   "mr": "अजून प्रश्न नाही — खाली विचारा 👇", "kn": "ಇನ್ನೂ ಪ್ರಶ್ನೆ ಇಲ್ಲ — ಕೆಳಗೆ ಕೇಳಿ 👇"},
    "questions": {"hinglish": "sawaal", "hi": "सवाल", "en": "questions", "mr": "प्रश्न", "kn": "ಪ್ರಶ್ನೆಗಳು"},
    "this_doc": {"hinglish": "ye document", "hi": "यह दस्तावेज़", "en": "this document", "mr": "हा कागद",
                 "kn": "ಈ ದಾಖಲೆ"},
    "older": {"hinglish": "Purane sawaal", "hi": "पुराने सवाल", "en": "Earlier questions", "mr": "जुने प्रश्न",
              "kn": "ಹಳೆಯ ಪ್ರಶ್ನೆಗಳು"},
    "readonly": {"hinglish": "Ye kisi aur document ki purani chat hai. Sawaal poochhne ke liye wo document chun kar video banayein.",
                 "hi": "यह किसी और दस्तावेज़ की पुरानी बातचीत है। सवाल पूछने के लिए वह दस्तावेज़ चुनकर वीडियो बनाएँ।",
                 "en": "This is an old chat about another document. Pick that document and make its video to ask more.",
                 "mr": "ही दुसऱ्या कागदाची जुनी गप्पा आहे. प्रश्न विचारण्यासाठी तो कागद निवडून व्हिडिओ बनवा.",
                 "kn": "ಇದು ಬೇರೆ ದಾಖಲೆಯ ಹಳೆಯ ಮಾತುಕತೆ. ಪ್ರಶ್ನೆ ಕೇಳಲು ಆ ದಾಖಲೆ ಆರಿಸಿ ವಿಡಿಯೋ ಮಾಡಿ."},
    "make_first": {"hinglish": "Pehle video banayein — phir yahan document se sawaal poochh sakte hain.",
                   "hi": "पहले वीडियो बनाएँ — फिर यहाँ दस्तावेज़ से सवाल पूछ सकते हैं।",
                   "en": "Make the video first — then you can ask questions about the document here.",
                   "mr": "आधी व्हिडिओ बनवा — मग इथे कागदाबद्दल प्रश्न विचारू शकता.",
                   "kn": "ಮೊದಲು ವಿಡಿಯೋ ಮಾಡಿ — ನಂತರ ಇಲ್ಲಿ ದಾಖಲೆಯ ಬಗ್ಗೆ ಪ್ರಶ್ನೆ ಕೇಳಬಹುದು."},
    "quick": {"hinglish": "Jaldi poochhein:", "hi": "झट से पूछें:", "en": "Quick questions:", "mr": "पटकन विचारा:",
              "kn": "ಬೇಗ ಕೇಳಿ:"},
})

QUICK_QUESTIONS["kn"] = ["ನಾನು ಏನು ಮಾಡಬೇಕು?", "ಯಾವಾಗದೊಳಗೆ ಮಾಡಬೇಕು?", "ಎಷ್ಟು ಹಣ ಬೇಕು?", "ಮಾಡದಿದ್ದರೆ ಏನಾಗುತ್ತದೆ?"]
WHO_LOCAL["kn"] = {"bank": "ಬ್ಯಾಂಕ್", "insurance": "ವಿಮಾ ಕಂಪನಿ", "medical": "ವೈದ್ಯರು", "legal": "ವಕೀಲರು",
                   "government": "ಕಚೇರಿ", "school": "ಶಾಲೆ", "other": "ಕಳುಹಿಸಿದವರು"}
_KN_PHRASES = ["ದಾಖಲೆ ಓದುತ್ತಿದ್ದೇವೆ", "— ದೃಶ್ಯಗಳು", "ಸತ್ಯ ಪರಿಶೀಲನೆ", "ಧ್ವನಿ + ವಿಡಿಯೋ ಫ್ರೇಮ್‌ಗಳು",
               "ವಿಡಿಯೋ ಜೋಡಿಸುತ್ತಿದ್ದೇವೆ", "cache ನಿಂದ ವಿಡಿಯೋ", "ಫೋಟೋ ಮತ್ತೆ ತೆಗೆಯಿರಿ: ನೇರವಾಗಿ, ಬೆಳಕಿನಲ್ಲಿ, ಪೂರ್ಣ ಪುಟ",
               "ಡೆಮೋ ಮೋಡ್: ಈ ದಾಖಲೆಯ cache ಇಲ್ಲ",
               "ಕ್ಲೌಡ್ ಮಿತಿ — ಈಗ AI ಲಭ್ಯವಿಲ್ಲ. ಮಾದರಿ ದಾಖಲೆಗಳು cache ನಿಂದ ಓಡುತ್ತವೆ.",
               "ಏನೋ ತಪ್ಪಾಯಿತು — ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ", "AI ಉತ್ತರ ಅರ್ಥವಾಗಲಿಲ್ಲ — ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ"]
for (_src, _dst), _kn in zip(PHRASES, _KN_PHRASES):
    _dst["kn"] = _kn
