from datetime import date

from banyan.data import Message
from banyan.similarity import cosine, jaccard, letter_groups, shingles, tfidf
from banyan.versions import group_versions


def msg(id_, text, day, channel="sms", hint="f"):
    return Message(id_, text, channel, date.fromisoformat(day), hint, True)


def test_similarity_basics():
    a = shingles("your kyc expires today")
    assert jaccard(a, a) == 1.0
    assert jaccard(a, shingles("electricity bill not paid")) < 0.2
    assert jaccard(frozenset(), frozenset()) == 0.0
    assert jaccard(shingles("आपका कार्ड आज ब्लॉक"), shingles("आपका कार्ड कल ब्लॉक")) > 0.4


def test_messages_differing_only_in_amount_and_link_share_a_version():
    versions = group_versions([
        msg("a", "Pay ₹25 today: bit.ly/x1", "2026-01-02"),
        msg("b", "Pay ₹30 today: bit.ly/y9", "2026-01-01"),
        msg("c", "Your electricity will be disconnected tonight", "2026-01-03"),
    ])
    assert len(versions) == 2
    pay = next(v for v in versions if "a" in v.message_ids)
    assert pay.reports == 2
    assert pay.first_seen == date(2026, 1, 1)
    assert pay.last_seen == date(2026, 1, 2)
    assert pay.sample == "Pay ₹30 today: [link:short]"


def test_version_ids_are_stable():
    first = group_versions([msg("a", "Pay ₹25 today: bit.ly/x1", "2026-01-02")])
    again = group_versions([msg("z", "Pay ₹99 today: bit.ly/q", "2026-02-02")])
    assert first[0].id == again[0].id
    assert first[0].id.startswith("v") and len(first[0].id) == 9


def test_letter_groups_catch_a_reworded_scam():
    a = "Hello, I am Priya from the recruitment team. We offer a part-time job rating hotels on Google Maps."
    b = "Hi dear, this is Neha, recruiter. Part time online job: give 5 star ratings to hotels on google maps daily."
    c = "Dear consumer, your electricity power will be disconnected tonight. Call the electricity officer now."
    d = "Your parcel is held at the warehouse due to incomplete address. Update your address to get delivery."
    va, vb, vc, vd = tfidf([letter_groups(t.lower()) for t in (a, b, c, d)])
    assert jaccard(shingles(a.lower()), shingles(b.lower())) < 0.35
    assert cosine(va, vb) > 0.16
    assert cosine(va, vc) < cosine(va, vb) and cosine(vc, vd) < 0.16
