from collections import Counter
from datetime import date

from .categories import category_of, train
from .changes import change_label, language, typed_changes
from .data import Message
from .families import group_families
from .tree import build_tree
from .tricks import tag_tricks
from .versions import group_versions

SPREADING_DAYS = 30
STOPPED_DAYS = 60


def status(last_seen: date, data_end: date) -> str:
    days = (data_end - last_seen).days
    if days <= SPREADING_DAYS:
        return "spreading"
    return "stopped" if days >= STOPPED_DAYS else "quiet"


def build_index(messages: list[Message], categories: dict | None = None, verdict: dict | None = None) -> dict:
    """Everything the website needs: families, every version with its parent, changes and tricks,
    and, when given, each category's advice, the category of every labelled version and the verdict model."""
    if not messages:
        raise ValueError("no messages to build an index from")
    data_end = max(m.first_seen for m in messages)
    of = category_of(categories) if categories else {}
    families, versions = [], {}
    for family_id, members in group_families(group_versions(messages)).items():
        parents = build_tree(members)
        by_id = {v.id: v for v in members}
        for v in members:
            parent = parents[v.id]
            changes = typed_changes(by_id[parent], v) if parent else []
            versions[v.id] = {
                "family": family_id,
                "parent": parent,
                "template": v.template,
                "sample": v.sample,
                "channel": v.channel,
                "language": language(v.template),
                "first_seen": v.first_seen.isoformat(),
                "last_seen": v.last_seen.isoformat(),
                "reports": v.reports,
                "status": status(v.last_seen, data_end),
                "changes": [
                    {"kind": c.kind, "detail": c.detail, "en": change_label(c, "en"), "hi": change_label(c, "hi")}
                    for c in changes
                ],
                "tricks": tag_tricks(v.sample),
                "family_hint": v.family_hint,
                # Only a hand label decides a version's category. The classifier is for checking new
                # messages; it always picks some category, so it would also place noise.
                "category": of.get(v.family_hint, ""),
            }
        families.append({
            "id": family_id,
            "root": members[0].id,
            "versions": [v.id for v in members],
            "reports": sum(v.reports for v in members),
            "channels": sorted({v.channel for v in members}),
            "label": _label(members),
        })
    index = {
        "example": any(m.example for m in messages),
        "data_end": data_end.isoformat(),
        "messages": len(messages),
        "families": families,
        "versions": versions,
    }
    if verdict:
        index["verdict_model"] = verdict
    if categories:
        index["categories"] = {cid: _category_summary(cid, c, versions) for cid, c in categories.items()}
        if any(m.family_hint in of for m in messages):
            index["category_model"] = train(messages, categories)
    return index


def _category_summary(cid: str, category: dict, versions: dict) -> dict:
    """The category's advice, plus when it was first seen and how often, over its labelled versions."""
    members = [v for v in versions.values() if v["category"] == cid]
    return {
        "en": category["en"],
        "hi": category["hi"],
        "first_seen": min((v["first_seen"] for v in members), default=None),
        "reports": sum(v["reports"] for v in members),
    }


def _label(members: list) -> str:
    """The family's most common hand label across its versions, ties to the first alphabetically;
    "" when none of its versions is labelled. The website names a family by this label."""
    counts = Counter(v.family_hint for v in members if v.family_hint)
    return min(counts, key=lambda h: (-counts[h], h)) if counts else ""
