from .similarity import cosine, jaccard, letter_groups, link_groups, tfidf, words
from .versions import Version, stable_id


def group_families(versions: list[Version], words_at: float = 0.18, letters_at: float = 0.16) -> dict[str, list[Version]]:
    """A family = versions linked by a chain of close pairs. A pair is close if it shares enough
    content words (near copies) or its TF-IDF letter groups are similar enough (reworded copies).
    Keyed by the root template's hash."""
    vectors = tfidf([letter_groups(v.template) for v in versions])
    items = [(words(v.template), vec) for v, vec in zip(versions, vectors)]

    def close(a, b) -> bool:
        return jaccard(a[0], b[0]) >= words_at or cosine(a[1], b[1]) >= letters_at

    families = {}
    for group in link_groups(items, close):
        members = sorted((versions[i] for i in group), key=lambda v: (v.first_seen, v.id))
        families[stable_id("f", members[0].template)] = members
    return families
