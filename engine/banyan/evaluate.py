from datetime import date
from itertools import combinations

from . import verdict
from .categories import category_of, classify, train
from .clean import template
from .data import Message
from .families import group_families
from .index import build_index
from .match import check
from .versions import group_versions


def time_travel(messages: list[Message], cutoff: date) -> dict:
    """Build from messages before the cutoff, then test on what arrived after it.

    Two views, each comparing the family tree with a blocklist of exact templates already seen:
    - all messages after the cutoff: how many each method flags as a scam;
    - new versions (first seen after the cutoff): how many the tree places in the right family.
      A blocklist catches none of these by definition, which is the gap the tree exists to fill.
    Counts, not percentages, so nothing ever reads "100%".
    """
    before = [m for m in messages if m.first_seen < cutoff]
    after = [m for m in messages if m.first_seen >= cutoff]
    if not before or not after:
        raise ValueError(f"cutoff {cutoff} must fall between the first and last message dates")
    index = build_index(before)
    seen = {template(m.text) for m in before}
    by_id = {m.id: m for m in messages}
    new_versions = [v for v in group_versions(messages) if v.first_seen >= cutoff]

    all_results = [check(m.text, index) for m in after]
    new_results = [(v, check(by_id[v.message_ids[0]].text, index)) for v in new_versions]
    matched = [(v, r) for v, r in new_results if r["status"] == "match"]

    return {
        "cutoff": cutoff.isoformat(),
        "all_messages": len(after),
        "all_tree_caught": sum(r["status"] == "match" for r in all_results),
        "all_blocklist_caught": sum(template(m.text) in seen for m in after),
        "new_versions": len(new_versions),
        "new_tree_caught": len(matched),
        "new_tree_right_family": sum(
            bool(v.family_hint) and index["versions"][r["best"]]["family_hint"] == v.family_hint for v, r in matched
        ),
        "new_labelled": sum(bool(v.family_hint) for v in new_versions),
        "new_blocklist_caught": sum(v.template in seen for v in new_versions),
        "example_data": index["example"],
        "labelled": any(m.family_hint for m in messages),
    }


def family_pairs(messages: list[Message]) -> dict:
    """Compare the engine's families with the hand labels, over every pair of labelled messages.

    Same-label pairs the engine joins measure how well families hold together; joined pairs
    that share a label measure how often the engine joins the right things.
    """
    family_of = {}
    for fid, versions in group_families(group_versions(messages)).items():
        for v in versions:
            family_of.update(dict.fromkeys(v.message_ids, fid))
    labelled = [m for m in messages if m.family_hint]
    pairs = [(a.family_hint == b.family_hint, family_of[a.id] == family_of[b.id]) for a, b in combinations(labelled, 2)]
    return {
        "labelled": len(labelled),
        "same_label": sum(label for label, _ in pairs),
        "same_label_joined": sum(label and joined for label, joined in pairs),
        "joined": sum(joined for _, joined in pairs),
    }


def category_test(messages: list[Message], cutoff: date, categories: dict) -> dict:
    """Train the category classifier and build the tree from messages before the cutoff, then
    compare them on the labelled messages after it: right category against right family."""
    of = category_of(categories)
    before = [m for m in messages if m.first_seen < cutoff]
    after = [m for m in messages if m.first_seen >= cutoff and m.family_hint in of]
    if not after:
        raise ValueError(f"no labelled message after {cutoff}")
    model, index = train(before, categories), build_index(before)
    right_category = right_family = rescued = 0
    for m in after:
        r = check(m.text, index)
        family_ok = r["status"] == "match" and index["versions"][r["best"]]["family_hint"] == m.family_hint
        category_ok = classify(template(m.text), model)[0] == of[m.family_hint]
        right_family += family_ok
        right_category += category_ok
        rescued += category_ok and not family_ok
    return {"tested": len(after), "right_category": right_category, "right_family": right_family, "rescued": rescued}


def baseline_test(messages: list[Message], cutoff: date, normal: list[str]) -> dict:
    """The family tree against the plain scam filter (the verdict model), on the same test: scams
    after the cutoff and a held-out quarter of the normal messages. Both learn only from messages
    before the cutoff; the filter's bars come from another quarter it was not trained on."""
    before = [m for m in messages if m.first_seen < cutoff]
    after = [m.text for m in messages if m.first_seen >= cutoff]
    probe = verdict.train([m.text for m in before], [t for t in normal if verdict.bucket(t) < 2])
    model = verdict.with_bars(probe, [verdict.score(template(t), probe) for t in normal if verdict.bucket(t) == 2])
    normal_test = [t for t in normal if verdict.bucket(t) == 3]
    index = build_index(before)

    def tree_flags(text: str) -> bool:
        return check(text, index)["status"] == "match"

    def filter_flags(text: str) -> bool:
        return verdict.score(template(text), model) > model["likely_above"]

    return {
        "scams": len(after),
        "normal": len(normal_test),
        "tree_scams": sum(map(tree_flags, after)),
        "tree_normal": sum(map(tree_flags, normal_test)),
        "baseline_scams": sum(map(filter_flags, after)),
        "baseline_normal": sum(map(filter_flags, normal_test)),
        "both_scams": sum(tree_flags(t) or filter_flags(t) for t in after),
    }


def false_alarms(normal: list[str], index: dict) -> dict:
    """How many normal messages the checker calls likely a scam, and how many it gives a scam type."""
    results = [check(t, index) for t in normal]
    return {
        "normal": len(normal),
        "flagged": sum(r["confidence_label"] not in (None, "not sure") for r in results),
        "given_category": sum(r.get("category") is not None for r in results),
    }
