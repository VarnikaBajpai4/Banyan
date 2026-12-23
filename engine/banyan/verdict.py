"""The verdict model: a plain naive Bayes scam filter over content words.

It answers "does this look like a scam?". The family tree and the categories explain the answer.
The model keeps one weight per word, so it can ship in the index without the private normal
messages it learned from.
"""

import hashlib
import math
from collections import Counter

from .clean import template
from .similarity import plain_sum, words

# Words seen fewer times than this in all training messages are left out of the shipped model,
# so no word from a single private message (a name, say) is kept.
MIN_COUNT = 2
# Bars: the lowest that flag at most this share of held-out normal messages.
LIKELY_SHARE = 0.001
VERY_LIKELY_SHARE = 0.0


def features(tpl: str) -> list[str]:
    """Content words of a template, each once, sorted so that every port sums in the same order."""
    return sorted(w for w in words(tpl) if not w.startswith("["))


def train(scams: list[str], normal: list[str]) -> dict:
    """Weight of a word = log P(word | scam) - log P(word | normal), with add-one smoothing.
    Equal priors: the two training sets differ hugely in size."""
    counts = {
        True: Counter(w for t in scams for w in features(template(t))),
        False: Counter(w for t in normal for w in features(template(t))),
    }
    vocab = counts[True].keys() | counts[False].keys()
    totals = {label: sum(c.values()) + len(vocab) for label, c in counts.items()}

    def weight(w: str) -> float:
        return math.log((counts[True][w] + 1) / totals[True]) - math.log((counts[False][w] + 1) / totals[False])

    kept = {w: round(weight(w), 4) for w in vocab if counts[True][w] + counts[False][w] >= MIN_COUNT}
    return {"weights": kept, "unseen": round(weight(""), 4)}


def score(tpl: str, model: dict) -> float:
    """Above 0, the words fit scams better than normal messages."""
    return plain_sum(model["weights"].get(w, model["unseen"]) for w in features(tpl))


def bucket(text: str) -> int:
    """A fixed quarter (0 to 3) for each normal message: 0 and 1 train, 2 and 3 set the bars.
    The test in evaluate.py trains on 0 and 1, sets the bars on 2 and tests on 3."""
    return hashlib.sha1(text.encode("utf-8")).digest()[0] % 4


def bar_for(scores: list[float], share: float) -> float:
    """The lowest bar that lets through at most share of these scores (a score must be above it)."""
    allowed = math.floor(len(scores) * share)
    ranked = sorted(scores, reverse=True)
    return ranked[allowed] if allowed < len(ranked) else -math.inf


def with_bars(model: dict, normal_scores: list[float]) -> dict:
    return {
        **model,
        "likely_above": round(bar_for(normal_scores, LIKELY_SHARE), 4),
        "very_likely_above": round(bar_for(normal_scores, VERY_LIKELY_SHARE), 4),
    }


def calibrated(scams: list[str], normal: list[str]) -> dict:
    """Set the bars on normal messages the probe model never saw, then train on everything."""
    probe = train(scams, [t for t in normal if bucket(t) < 2])
    scores = [score(template(t), probe) for t in normal if bucket(t) >= 2]
    return with_bars(train(scams, normal), scores)
