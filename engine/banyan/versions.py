import hashlib
from dataclasses import dataclass
from datetime import date

from .clean import redact, template
from .data import Message
from .similarity import jaccard, link_groups, shingles


@dataclass(frozen=True)
class Version:
    id: str
    template: str
    sample: str
    channel: str
    first_seen: date
    last_seen: date
    reports: int
    message_ids: list[str]
    family_hint: str


def stable_id(prefix: str, text: str) -> str:
    return prefix + hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def group_versions(messages: list[Message], threshold: float = 0.9) -> list[Version]:
    """One version = messages that are near-identical once personal details and amounts are hidden."""
    templates = [template(m.text) for m in messages]
    versions = []
    for group in link_groups([shingles(t) for t in templates], lambda a, b: jaccard(a, b) >= threshold):
        members = sorted(group, key=lambda i: (messages[i].first_seen, messages[i].id))
        first = messages[members[0]]
        versions.append(
            Version(
                id=stable_id("v", templates[members[0]]),
                template=templates[members[0]],
                sample=redact(first.text),
                channel=first.channel,
                first_seen=first.first_seen,
                last_seen=max(messages[i].first_seen for i in members),
                reports=len(members),
                message_ids=[messages[i].id for i in members],
                family_hint=first.family_hint,
            )
        )
    return sorted(versions, key=lambda v: (v.first_seen, v.id))
