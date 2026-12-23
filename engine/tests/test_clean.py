import pytest

from conftest import EXAMPLE
from banyan.clean import redact, template
from banyan.data import load_messages


def test_phone_numbers_become_placeholders():
    out = template("Call 9876543210 now")
    assert "[number]" in out
    assert "9876543210" not in out


def test_foreign_and_dotted_numbers_become_placeholders():
    assert template("text +44 7700 900123 now") == "text [number] now"
    assert template("call (555) 123-4567 or 555.123.4567") == "call [number] or [number]"
    assert template("on 2025-11-15 pay rs 2,000") == "on 2025-11-15 pay [amount]"
    assert template("a/c XX116 and Aadhaar ***4206") == "a/c [number] and aadhaar [number]"
    assert template("dear 70813XXXXX, msg @vip_help") == "dear [number], msg [handle]"
    assert template("card 4477XXXXXXXX8006 and 977***70") == "card [number] and [number]"


def test_amounts_become_placeholders():
    assert "[amount]" in template("Pay ₹25 today")
    assert "[amount]" in template("Earn Rs. 1,500 daily")
    assert "[amount]" in template("Send INR 500")
    assert "[amount]" in template("pay 50 USDT")


def test_links_are_typed():
    assert template("go to bit.ly/x1") == "go to [link:short]"
    assert template("join t.me/abc") == "join [link:telegram]"
    assert template("chat wa.me/919812345670") == "chat [link:whatsapp]"
    assert template("pay at https://prcl-kyc.top/pay") == "pay at [link:web]"
    assert template("pay at prcl-kyc.top/pay") == "pay at [link:web]"


def test_upi_and_email():
    assert template("send to raj@okaxis") == "send to [upi]"
    assert template("mail a@b.com") == "mail [email]"


def test_case_and_spaces_and_devanagari():
    assert template("  Dear   Customer ") == "dear customer"
    hindi = "आपका PAN कार्ड आज ब्लॉक हो जाएगा"
    assert template(hindi) == "आपका pan कार्ड आज ब्लॉक हो जाएगा"


def test_redact_keeps_case_and_amounts_but_hides_personal_details():
    out = redact("Pay ₹25 to raj@okaxis or call 9876543210: bit.ly/x1")
    assert out == "Pay ₹25 to [upi] or call [number]: [link:short]"


def test_example_data_loads_and_is_labelled():
    messages = load_messages(EXAMPLE)
    assert len(messages) >= 40
    assert all(m.example for m in messages)
    assert {m.family_hint for m in messages} == {"job_task", "kyc_pan", "electricity"}


def test_any_link_with_a_path_is_hidden():
    for link in ["abc.io/xyz123", "sbi-kyc.shop/a1b2", "192.168.1.1/login", "x.vip/p", "WWW.EXAMPLE.IN/x"]:
        assert template(f"open {link} now") == "open [link:web] now", link
    assert "ha[" not in template("habit.ly/x")


def test_phone_and_account_numbers_but_not_amounts():
    assert template("call +91 98765 43210") == "call [number]"
    assert template("call 98765-43210") == "call [number]"
    assert template("a/c 123456789012") == "a/c [number]"
    assert template("pay ₹250000") == "pay [amount]"
    assert "[number]" not in template("Earn 500 - 1000 daily")


def test_blank_message_rows_are_rejected(tmp_path):
    bad = tmp_path / "m.jsonl"
    bad.write_text('{"id": "x", "text": "  ", "channel": "sms", "date": "2026-01-01"}\n')
    with pytest.raises(ValueError, match="m.jsonl:1"):
        load_messages(bad)
