import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Message:
    id: str
    text: str
    channel: str
    first_seen: date
    family_hint: str
    example: bool


def load_messages(path: Path) -> list[Message]:
    messages = []
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or not str(row.get("text", "")).strip():
                raise ValueError("row must be an object with non-empty text")
            messages.append(
                Message(
                    id=row["id"],
                    text=row["text"],
                    channel=row["channel"],
                    first_seen=date.fromisoformat(row["date"]),
                    family_hint=row.get("family_hint", ""),
                    example=bool(row.get("example", False)),
                )
            )
        except (KeyError, ValueError) as err:
            raise ValueError(f"{path}:{line_no}: bad message row: {err}") from err
    return messages
