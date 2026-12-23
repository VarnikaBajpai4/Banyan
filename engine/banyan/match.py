import math
import re

from .categories import classify
from .clean import PLACEHOLDER, template
from .similarity import jaccard, shingles
from .verdict import score

MAX_CHARS = 2000
MIN_WORDS = 4
# Bars set on 5,134 normal messages: the lowest that flag at most 1 in 1,000 of them (docs/PLAN.md).
MATCH_AT = 0.25
VERY_LIKELY_AT = 0.6
CATEGORY_AT = 0.2
# Shown similarity stops below 1.0: the site never displays "100%".
MAX_SHOWN = 0.99
_PLACEHOLDER = re.compile(PLACEHOLDER)


def _shown(x: float) -> float:
    """Two decimals, rounding halves up, exactly as JavaScript's Math.round(x * 100) / 100."""
    return math.floor(x * 100 + 0.5) / 100


def _result(status: str, tpl: str, best=None, relatives=(), label=None, category=None, words=None) -> dict:
    return {
        "status": status, "template": tpl, "best": best, "relatives": list(relatives), "confidence_label": label,
        "category": category, "words": words,
    }


def _category(tpl: str, index: dict) -> dict | None:
    """The closest scam category, from the classifier in the index, or None below the bar:
    the classifier always picks some category, even for a normal message."""
    if "category_model" not in index:
        return None
    cid, score = classify(tpl, index["category_model"])
    return {"id": cid, "score": min(_shown(score), MAX_SHOWN)} if score >= CATEGORY_AT else None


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
        {"version": vid, "family": index["versions"][vid]["family"], "similarity": min(_shown(sim), MAX_SHOWN)}
        for sim, vid in scored[:4]
    ]
    category = _category(tpl, index)
    # The verdict model judges the words; the tree places the message. Either one can call it a scam.
    model = index.get("verdict_model")
    raw = score(tpl, model) if model else None
    words_likely = model is not None and raw > model["likely_above"]
    words_very = model is not None and raw > model["very_likely_above"]
    words = _shown(raw) if model else None
    best_sim, best = scored[0] if scored else (0.0, None)
    if best_sim >= MATCH_AT:
        label = "very likely a scam" if best_sim >= VERY_LIKELY_AT or words_very else "likely a scam"
        return _result("match", tpl, best, relatives, label, category, words)
    label = "very likely a scam" if words_very else "likely a scam" if words_likely else "not sure"
    return _result("no_family", tpl, relatives=relatives, label=label, category=category, words=words)
