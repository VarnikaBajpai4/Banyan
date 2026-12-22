from datetime import date

from banyan.changes import Change, change_label, language, typed_changes
from banyan.clean import redact, template
from banyan.tricks import tag_tricks
from banyan.versions import Version


def ver(text, channel="sms"):
    return Version("v", template(text), redact(text), channel, date(2026, 1, 1), date(2026, 1, 1), 1, [], "f")


def kinds(parent_text, child_text, parent_channel="sms", child_channel="sms"):
    return {c.kind: c.detail for c in typed_changes(ver(parent_text, parent_channel), ver(child_text, child_channel))}


def test_language():
    assert language(template("Your PAN card will be blocked today")) == "english"
    assert language(template("आपका PAN कार्ड आज ब्लॉक हो जाएगा")) == "hindi"
    assert language(template("Ghar baithe rating do, roz ₹1,500 kamao, YES bhejo")) == "hinglish"


def test_language_and_channel_changes():
    found = kinds("Your PAN card will be blocked", "आपका PAN कार्ड ब्लॉक हो जाएगा", "sms", "whatsapp")
    assert found["language"] == "english → hindi"
    assert found["channel"] == "sms → whatsapp"


def test_brand_change():
    found = kinds("Your bank KYC expires. Update now", "Your PAN KYC expires. Update now")
    assert found["brand"] == "bank → PAN"


def test_new_step_fee_deadline_document():
    assert kinds("Like videos and earn", "Like videos and earn. Join t.me/abc")["new_step"] == "join a Telegram group"
    assert kinds("Your bill is pending", "Your bill is pending. Pay ₹10 to update")["fee"] == "asks you to pay"
    assert "deadline" in kinds("Your KYC expires", "Your KYC expires in 2 hours")
    assert "deadline" in kinds("आपका कार्ड ब्लॉक होगा", "आपका कार्ड आज ब्लॉक होगा")
    assert "document" in kinds("Rate hotels and earn", "Rate hotels and earn. Company letter attached")


def test_no_changes_for_identical_versions():
    assert typed_changes(ver("Your KYC expires today"), ver("Your KYC expires today")) == []


def test_labels():
    assert change_label(Change("language", "english → hindi"), "en") == "switched to Hindi"
    assert change_label(Change("brand", "bank → PAN"), "en") == "became PAN"
    assert change_label(Change("new_step", "join a Telegram group"), "en") == "now asks you to join a Telegram group"
    assert change_label(Change("language", "english → hindi"), "hi") == "हिंदी में बदला"
    for kind in ("language", "channel", "brand", "link", "fee", "deadline", "new_step", "document"):
        detail = {"language": "english → hindi", "channel": "sms → whatsapp", "brand": "bank → PAN",
                  "new_step": "call a number"}.get(kind, "x")
        assert change_label(Change(kind, detail), "en")
        assert change_label(Change(kind, detail), "hi")


def test_tricks():
    assert "rush" in tag_tricks("Pay ₹25 today")
    assert "tiny_fee" in tag_tricks("Pay ₹25 today")
    assert "tiny_fee" not in tag_tricks("pay ₹1,000 and get ₹1,300 back")
    assert "easy_money" in tag_tricks("Earn ₹2,000 daily from home")
    assert "fake_person" in tag_tricks("I'm Riya from HR")
    assert "fake_document" in tag_tricks("Company letter attached")
    assert "fake_link" in tag_tricks("Update now: [link:short]")
    assert "fear_of_blocking" in tag_tricks("your account will be blocked")
    assert tag_tricks("See you at dinner") == []
