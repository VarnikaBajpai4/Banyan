import math
import re
from collections import Counter
from functools import lru_cache

from .clean import DEVANAGARI, PLACEHOLDER


@lru_cache(maxsize=None)
def shingles(text: str, n: int = 3) -> frozenset[str]:
    """Overlapping character n-grams. Works the same for Latin and Devanagari text."""
    if len(text) <= n:
        return frozenset([text]) if text else frozenset()
    return frozenset(text[i : i + n] for i in range(len(text) - n + 1))


_WORD = re.compile(r"\[[a-z:]+\]|[\wऀ-ॿ]+")
# A decimal digit in any script (Unicode Nd), the same set as JavaScript's \p{Nd}.
_DIGIT = re.compile(r"\d")
# Very common English and Hinglish words carry no family signal.
_STOP = frozenset(
    "a an the and or to of in on for from at is are be will was your you we our us i am it its "
    "this that with by now ho do ka ki ke ko pe hai".split()
)


def words(text: str) -> frozenset[str]:
    """Content words and placeholders."""
    return frozenset(w for w in _WORD.findall(text) if w not in _STOP)


def letter_groups(text: str, n: int = 4) -> list[str]:
    """Character n-grams of a message's content words, in their order. Placeholders, numbers and
    stop words are left out, so the groups carry the wording of the scam and survive rewording."""
    kept = [
        w for w in _WORD.findall(text)
        if len(w) >= 3 and w not in _STOP and not w.startswith("[") and not _DIGIT.search(w)
    ]
    joined = " ".join(kept)
    return [joined[i : i + n] for i in range(len(joined) - n + 1)]


def idf_table(docs: list[list[str]]) -> dict[str, float]:
    """How rare each group is: a group found in many messages gets a small weight, a rare one a big weight."""
    df = Counter(g for doc in docs for g in set(doc))
    return {g: math.log((1 + len(docs)) / (1 + n)) for g, n in df.items()}


def weigh(doc: list[str], idf: dict[str, float], unseen: float) -> dict[str, float]:
    """A unit-length TF-IDF vector. unseen is the weight of a group the idf table has never met."""
    return unit({g: (1 + math.log(c)) * idf.get(g, unseen) for g, c in Counter(doc).items()})


def plain_sum(values) -> float:
    """Left-to-right addition. Python 3.12's sum() compensates rounding on floats and JavaScript does
    not, so scores that the website must reproduce bit for bit are added this way."""
    total = 0.0
    for v in values:
        total += v
    return total


def unit(weights: dict[str, float]) -> dict[str, float]:
    norm = math.sqrt(plain_sum(w * w for w in weights.values())) or 1.0
    return {g: w / norm for g, w in weights.items()}


def tfidf(docs: list[list[str]]) -> list[dict[str, float]]:
    idf = idf_table(docs)
    return [weigh(doc, idf, 0.0) for doc in docs]


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    """Loops over a in its own order, as the JavaScript port does, so both add in the same order."""
    return plain_sum(w * b.get(g, 0.0) for g, w in a.items())


def jaccard(a: frozenset, b: frozenset) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def link_groups(items: list, linked) -> list[list[int]]:
    """Group indexes whose items are linked, directly or through a chain. linked(a, b) says if two items link."""
    parent = list(range(len(items)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if linked(items[i], items[j]):
                parent[find(i)] = find(j)

    groups: dict[int, list[int]] = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())
