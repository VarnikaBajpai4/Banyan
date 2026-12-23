from datetime import date

from .clean import template
from .data import Message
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
        "new_blocklist_caught": sum(v.template in seen for v in new_versions),
        "example_data": index["example"],
        "labelled": any(m.family_hint for m in messages),
    }
