"""Import normal (not scam) messages, used only to count false alarms.

Sources: the UCI SMS Spam Collection (Almeida and Gomez Hidalgo, 2011, CC BY 4.0) and the
Indian Telecom SMS Spam Collection (github.com/junioralive/india-spam-sms-classification, MIT).
Only their "ham" rows are used.
"""

import csv
import json
import re
from pathlib import Path

from .clean import redact, template
from .versions import stable_id

# Many "ham" rows in the Indian set are chatter from stock-tip groups (a scam type) or market news.
# They are dropped so that "normal" means normal.
MARKET = re.compile(
    r"\b(?:stocks?|index|nifty|banknifty|sensex|macd|profits?|market|invest\w*|trading|traders?|shares?"
    r"|portfolio|bullish|bearish|crypto|dollar|fibonacci|bollinger|dividend|ipo)\b",
    re.IGNORECASE,
)


def fix_encoding(text: str) -> str:
    """Undo UTF-8 text that was decoded as Windows-1252 or Latin-1, up to three times over."""
    for _ in range(3):
        for codec in ("cp1252", "latin-1"):
            try:
                fixed = text.encode(codec).decode("utf-8")
                break
            except (UnicodeEncodeError, UnicodeDecodeError):
                fixed = text
        if fixed == text:
            return text
        text = fixed
    return text


def read_uci(path: Path) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    return [text for label, _, text in (line.partition("\t") for line in lines) if label == "ham"]


def read_india(path: Path) -> list[str]:
    with Path(path).open(newline="", encoding="utf-8") as fh:
        texts = [fix_encoding(row["Msg"]) for row in csv.DictReader(fh) if row["Label"] == "ham"]
    return [t for t in texts if not MARKET.search(t)]


def import_normal(raw_dir: Path, out: Path) -> dict[str, int]:
    """Write each distinct normal message once, with personal details hidden. Returns counts per source."""
    sources = {
        "uci": read_uci(Path(raw_dir) / "uci" / "SMSSpamCollection"),
        "india": read_india(Path(raw_dir) / "india" / "spam_ham_india.csv"),
    }
    seen, counts = set(), {}
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for source, texts in sources.items():
            counts[source] = 0
            for text in texts:
                text = redact(text)
                key = template(text)
                if not key or key in seen:
                    continue
                seen.add(key)
                counts[source] += 1
                fh.write(json.dumps({"id": stable_id("n", key), "text": text, "source": source}, ensure_ascii=False) + "\n")
    return counts


def load_normal(path: Path) -> list[str]:
    return [json.loads(line)["text"] for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
