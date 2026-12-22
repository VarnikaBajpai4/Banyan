from .similarity import link_groups, words
from .versions import Version, stable_id


def group_families(versions: list[Version], threshold: float = 0.18) -> dict[str, list[Version]]:
    """A family = versions linked by a chain of shared content words. Keyed by the root template's hash."""
    families = {}
    for group in link_groups([words(v.template) for v in versions], threshold):
        members = sorted((versions[i] for i in group), key=lambda v: (v.first_seen, v.id))
        families[stable_id("f", members[0].template)] = members
    return families
