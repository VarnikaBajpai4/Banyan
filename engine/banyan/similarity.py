import re
from functools import lru_cache

from .clean import DEVANAGARI, PLACEHOLDER


@lru_cache(maxsize=None)
def shingles(text: str, n: int = 3) -> frozenset[str]:
    """Overlapping character n-grams. Works the same for Latin and Devanagari text."""
    if len(text) <= n:
        return frozenset([text]) if text else frozenset()
    return frozenset(text[i : i + n] for i in range(len(text) - n + 1))


_WORD = re.compile(r"\[[a-z:]+\]|[\wऀ-ॿ]+")
# Very common English and Hinglish words carry no family signal.
_STOP = frozenset(
    "a an the and or to of in on for from at is are be will was your you we our us i am it its "
    "this that with by now ho do ka ki ke ko pe hai".split()
)


def words(text: str) -> frozenset[str]:
    """Content words and placeholders. Used for families, where whole-word overlap separates scams better."""
    return frozenset(w for w in _WORD.findall(text) if w not in _STOP)


def jaccard(a: frozenset, b: frozenset) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def link_groups(sets: list[frozenset], threshold: float) -> list[list[int]]:
    """Group indexes whose sets are linked, directly or through a chain, at or above threshold."""
    parent = list(range(len(sets)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            if jaccard(sets[i], sets[j]) >= threshold:
                parent[find(i)] = find(j)

    groups: dict[int, list[int]] = {}
    for i in range(len(sets)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())
