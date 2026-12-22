from .similarity import jaccard, shingles
from .versions import Version


def build_tree(versions: list[Version]) -> dict[str, str | None]:
    """Each version's parent is the most similar version seen before it; the earliest is the root."""
    ordered = sorted(versions, key=lambda v: (v.first_seen, v.id))
    sets = {v.id: shingles(v.template) for v in ordered}
    parents: dict[str, str | None] = {}
    for i, child in enumerate(ordered):
        earlier = ordered[:i]
        parents[child.id] = (
            max(earlier, key=lambda v: jaccard(sets[child.id], sets[v.id])).id if earlier else None
        )
    return parents
