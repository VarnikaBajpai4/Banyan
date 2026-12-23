import re

from .categories import classify
from .clean import PLACEHOLDER, template
from .similarity import jaccard, shingles

MAX_CHARS = 2000
MIN_WORDS = 4
MATCH_AT = 0.35
VERY_LIKELY_AT = 0.6
# Shown similarity stops below 1.0: the site never displays "100%".
MAX_SHOWN = 0.99
_PLACEHOLDER = re.compile(PLACEHOLDER)


def _result(status: str, tpl: str, best=None, relatives=(), label=None, category=None) -> dict:
    return {
        "status": status, "template": tpl, "best": best, "relatives": list(relatives), "confidence_label": label,
        "category": category,
    }


def _category(tpl: str, index: dict) -> dict | None:
    """The closest scam category, from the classifier in the index. It always picks one, so the page
    must decide when the score is too low to show; that bar needs normal messages to set."""
    if "category_model" not in index:
        return None
    cid, score = classify(tpl, index["category_model"])
    return {"id": cid, "score": min(round(score, 2), MAX_SHOWN)}


def _words_outside_placeholders(tpl: str) -> int:
    return len(_PLACEHOLDER.sub(" ", tpl).split())


def _ranked(tpl: str, index: dict) -> list[tuple[float, str]]:
    sets = shingles(tpl)
    scores = ((jaccard(sets, shingles(v["template"])), vid) for vid, v in index["versions"].items())
    # Highest similarity first; ties broken by version id so other ports give the same order.
    return sorted(scores, key=lambda s: (-s[0], s[1]))


def candidates(text: str) -> list[str]:
    """Templates worth scoring for a paste. A pasted chat usually ends with the scam,
    so keep its last part, and also try each line on its own."""
    text = text[-MAX_CHARS:]
    pieces = dict.fromkeys(template(p) for p in dict.fromkeys([text, *text.splitlines()]))
    return [p for p in pieces if _words_outside_placeholders(p) >= MIN_WORDS]


def check(text: str, index: dict) -> dict:
    """Place a message against the index. Never says a message is safe: a miss is "no known family"."""
    if not text.strip():
        return _result("no_text", "")
    pieces = candidates(text)
    if not pieces:
        return _result("too_short", template(text[-MAX_CHARS:]))

    tpl, scored = max(((p, _ranked(p, index)) for p in pieces), key=lambda pr: pr[1][0][0] if pr[1] else 0.0)
    relatives = [
        {"version": vid, "family": index["versions"][vid]["family"], "similarity": min(round(sim, 2), MAX_SHOWN)}
        for sim, vid in scored[:4]
    ]
    category = _category(tpl, index)
    if not scored or scored[0][0] < MATCH_AT:
        return _result("no_family", tpl, relatives=relatives, label="not sure", category=category)
    best_sim, best = scored[0]
    label = "very likely a scam" if best_sim >= VERY_LIKELY_AT else "likely a scam"
    return _result("match", tpl, best, relatives, label, category)
