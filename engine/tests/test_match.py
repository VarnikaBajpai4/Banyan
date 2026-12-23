import json

import pytest

from conftest import EXAMPLE
from banyan.data import load_messages
from banyan.index import build_index
from banyan.match import check


@pytest.fixture(scope="module")
def index():
    return build_index(load_messages(EXAMPLE))


def test_index_shape(index):
    assert index["example"] is True
    assert len(index["families"]) == 4
    assert len(index["versions"]) == 20
    roots = [v for v in index["versions"].values() if v["parent"] is None]
    assert len(roots) == len(index["families"])
    child = next(v for v in index["versions"].values() if v["changes"])
    assert {"kind", "detail", "en", "hi"} <= set(child["changes"][0])
    assert {v["status"] for v in index["versions"].values()} <= {"spreading", "quiet", "stopped"}
    assert sorted(f["label"] for f in index["families"]) == ["electricity", "job_task", "kyc_pan", "kyc_pan"]


def test_empty_input(index):
    assert check("   \n ", index)["status"] == "no_text"


def test_link_only(index):
    result = check("bit.ly/abc123", index)
    assert result["status"] == "too_short"
    assert result["best"] is None


def test_unknown_message_is_never_called_safe(index):
    result = check("Your OTP for login is 482910. Do not share it with anyone.", index)
    assert result["status"] == "no_family"
    assert result["confidence_label"] == "not sure"


def test_new_variant_matches_its_family(index):
    text = ("Hello, I am Meera from Talent HR. Simple part-time job: rate restaurants on Google Maps "
            "and earn ₹40 per review. Earn ₹1,500 daily from home. Interested? Reply YES")
    result = check(text, index)
    assert result["status"] == "match"
    assert index["versions"][result["best"]]["family_hint"] == "job_task"
    assert result["confidence_label"] in {"very likely a scam", "likely a scam"}
    assert len(result["relatives"]) == 4


def test_no_output_claims_certainty(index):
    texts = ["", "bit.ly/x", "Your OTP is 482910", "Dear customer, your bank KYC expires today. Update now: bit.ly/x"]
    for text in texts:
        dumped = json.dumps(check(text, index), ensure_ascii=False).lower()
        assert "safe" not in dumped and "100%" not in dumped


def test_scam_at_the_end_of_a_long_chat_is_found(index):
    chat = ("Mom: did you eat?\n" * 300) + "Dear customer, your bank KYC expires today. Update now: bit.ly/x"
    assert check(chat, index)["status"] == "match"


def test_exact_match_never_shows_full_similarity(index):
    text = "Dear customer, your bank KYC expires today. Update now or your account will be blocked: bit.ly/q"
    assert max(r["similarity"] for r in check(text, index)["relatives"]) < 1.0
