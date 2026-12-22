from datetime import date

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


def build_index(messages: list[Message]) -> dict:
    """Everything the website needs: families, and every version with its parent, changes and tricks."""
    if not messages:
        raise ValueError("no messages to build an index from")
    data_end = max(m.first_seen for m in messages)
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
            }
        families.append({
            "id": family_id,
            "root": members[0].id,
            "versions": [v.id for v in members],
            "reports": sum(v.reports for v in members),
            "channels": sorted({v.channel for v in members}),
        })
    return {
        "example": any(m.example for m in messages),
        "data_end": data_end.isoformat(),
        "messages": len(messages),
        "families": families,
        "versions": versions,
    }
