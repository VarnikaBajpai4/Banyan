from conftest import EXAMPLE
from banyan.data import load_messages
from banyan.families import group_families
from banyan.similarity import jaccard, shingles
from banyan.tree import build_tree
from banyan.versions import group_versions


def example_families():
    return group_families(group_versions(load_messages(EXAMPLE)))


def test_families_follow_the_hand_labels():
    families = example_families()
    for versions in families.values():
        assert len({v.family_hint for v in versions}) == 1
    hints = sorted(v[0].family_hint for v in families.values())
    # Known limit of character similarity: the Devanagari KYC version shares
    # almost no characters with the English ones, so it forms its own family.
    # Multilingual embeddings (a later plan) should merge it.
    assert hints == ["electricity", "job_task", "kyc_pan", "kyc_pan"]


def test_tree_parents_are_earlier_and_closest():
    for versions in example_families().values():
        parents = build_tree(versions)
        by_id = {v.id: v for v in versions}
        roots = [vid for vid, parent in parents.items() if parent is None]
        assert roots == [min(versions, key=lambda v: v.first_seen).id]
        for vid, parent in parents.items():
            if parent is None:
                continue
            child = by_id[vid]
            assert by_id[parent].first_seen <= child.first_seen
            earlier = [v for v in versions if v.first_seen <= child.first_seen and v.id != vid]
            best = max(jaccard(shingles(child.template), shingles(v.template)) for v in earlier)
            assert jaccard(shingles(child.template), shingles(by_id[parent].template)) == best
