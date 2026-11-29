from pipeline.chat import AIAnswer, check
from pipeline.models import Doc

DOC = Doc(readable=True, doc_type="bank", full_text=(
    "Account No.: 501002345678912. Please update your KYC by 13 December 2026. "
    "KYC updation is free of charge."))


def ai(found=True, quote="", text="answer"):
    return AIAnswer(question_heard="q", found_in_document=found, answer_text=text, answer_tts=text,
                    source_quote=quote)


def test_verified_answer_is_shown_with_quote():
    ans, quote, ok = check(ai(quote="KYC updation is free of charge", text="Koi paisa nahi lagega."), DOC, "hinglish")
    assert ok and ans == "Koi paisa nahi lagega." and quote == "KYC updation is free of charge"


def test_invented_quote_is_replaced_by_fixed_message():
    ans, quote, ok = check(ai(quote="A fee of Rs. 500 is charged.", text="₹500 lagega"), DOC, "hinglish")
    assert not ok and quote is None
    assert ans == "Yeh baat document mein nahi likhi hai. Kripya bank se poochhein."


def test_not_found_localised():
    ans, _, ok = check(ai(found=False), DOC, "hi")
    assert not ok and ans == "यह बात दस्तावेज़ में नहीं लिखी है। कृपया बैंक से पूछें।"


def test_ids_masked_in_chat():
    ans, quote, ok = check(ai(quote="Account No.: 501002345678912", text="Khata 501002345678912 hai"), DOC, "en")
    assert ok and "501002345678912" not in ans + quote and "8912" in quote
