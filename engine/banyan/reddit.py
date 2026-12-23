"""Import the Reddit scam reports of Lu et al. (2026), CC BY 4.0.

Source: github.com/mobile-scam-analysis/mms-characterization. Each row is the text
read from one screenshot that a person posted to a scam subreddit, with the post time.
"""

import csv
import json
import re
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from .clean import redact, template
from .versions import stable_id

# Signs that a report is about an Indian scam, checked before redaction hides numbers.
# Rupee amounts are case-sensitive and must end the number, so "RS1234RU" tracking codes and
# OCR misreads such as "Inr" for "Ihr" do not count.
INDIA = re.compile(
    r"₹|\b(?:Rs|RS|INR)\.?:?\s?\d[\d,]*(?:\.\d+)?(?![\d,A-Za-z])|\b(?:UPI|INR)\b|\+91"
    r"|(?i:\b(?:paytm|phonepe|aadha?ar|kyc|sbi|hdfc|icici|lakh|crore|trai|bsnl|jio|airtel"
    r"|pan card|axis bank|india post)\b)"
)

# Phone and app screen text that the screenshot reader picked up with the message.
_SCREEN = re.compile(
    r"messages and calls are end-to-end encrypted\.?|no one outside of this chat, not even whatsapp, can read or listen to them\.?"
    r"|tap to learn more\.?|only people in this chat can read, listen to, or share them\.?"
    r"|learn more|not in your contacts|this sender is not in your contact list|report junk|tap to load preview"
    r"|\btext message\b|\bimessage\b|\bdelivered\b|uses a default timer for disappearing messages(?: in new chats)?\.?"
    r"|new messages will disappear from this chat \d* ?(?:days|hours) after they're sent, except when kept\.?"
    r"|tap to set your own default timer\.?|disappearing messages|last seen today at"
    r"|phone number from [a-z]+|not a contact|no common groups|business account|joined in the last month"
    r"|report this suspected spam\??|reporting helps stop unwanted messages from this number\.?"
    r"|receive messages from this sender|rcs chat with|texting with|\(sms/mms\)"
    r"|why this looks like spam|similar messages that you received were identified as spam\.?"
    r"|(?:if )?you recognize this number, you can add them to your contacts\.?|can't reply to this short code\.?"
    r"|is not in your contact list"
    r"|\b\d{1,2}:\d{2}(?:\s?[ap]m)?\b",
    re.IGNORECASE,
)
# Landline and toll-free numbers. Not hidden in pasted messages, where a run this short
# can be an amount, but report screenshots show them often.
_LANDLINE = re.compile(r"(?<![\d.,₹])\d{7,8}(?![\d.,])")
_STRIP = "()[]<>{}|.,:;!?'\"`~-_=+*#©®°%&^/\\"
_WORD = re.compile(r"[^\W\d_]{3,}")
# A word seen in this many different reports is a real word. Screenshot misreads are rare,
# so the reports themselves tell real text from noise.
MIN_REPORTS = 25
# Share of a message's words that must be real words.
MIN_REAL = 0.7
MIN_WORDS = 8
# Longer rows are mostly news articles or whole chats, not one scam message.
MAX_CHARS = 1500


def parse_date(value: str) -> date | None:
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%m/%d/%y %H:%M"):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            pass
    return None


def vocabulary(texts) -> set[str]:
    counts = Counter(w for text in texts for w in set(_WORD.findall(text.lower())))
    return {w for w, n in counts.items() if n >= MIN_REPORTS}


def clean_screen_text(text: str, vocab: set[str]) -> str | None:
    """The message without phone screen text, edge noise or personal details; None if it is mostly noise."""
    words = _LANDLINE.sub("[number]", redact(_SCREEN.sub(" ", text))).split()
    cores = [w.strip(_STRIP).lower() for w in words]
    good = [c in vocab or w.startswith("[") for w, c in zip(words, cores)]
    runs = [i for i in range(len(words) - 2) if all(good[i : i + 3])]
    if not runs:
        return None
    first, last = runs[0], runs[-1] + 3
    real = [c for c in cores[first:last] if _WORD.fullmatch(c)]
    if len(real) < MIN_WORDS or sum(c in vocab for c in real) < MIN_REAL * len(real):
        return None
    return " ".join(words[first:last])


def channel(text: str) -> str:
    lower = text.lower()
    if "whatsapp" in lower or "end-to-end encrypted" in lower:
        return "whatsapp"
    if "telegram" in lower:
        return "telegram"
    return "message"


def read_rows(raw_dir: Path):
    """Rows of all parts in order. Only part 1 has a header; rows cut at a part edge are skipped."""
    csv.field_size_limit(sys.maxsize)
    parts = sorted(Path(raw_dir).glob("scam_data_pt*.csv"), key=lambda p: int(p.stem.removeprefix("scam_data_pt")))
    if not parts:
        raise FileNotFoundError(f"no scam_data_pt*.csv files in {raw_dir}")
    for part in parts:
        with part.open(newline="", encoding="utf-8", errors="replace") as fh:
            for row in csv.reader(fh):
                if len(row) == 7 and row[3] != "timestamp":
                    yield row


def read_labels(path: Path) -> dict[str, str]:
    """Hand-written family labels: a CSV with id and family columns. A blank family means no label."""
    with path.open(newline="", encoding="utf-8") as fh:
        return {row["id"]: row["family"].strip() for row in csv.DictReader(fh) if row["family"].strip()}


def import_reddit(raw_dir: Path, out: Path, labels: dict[str, str] | None = None) -> tuple[int, int, int]:
    """Write the Indian reports as Banyan messages, one per distinct template, at its earliest date."""
    labels = labels or {}
    vocab = vocabulary(row[0] for row in read_rows(raw_dir))
    earliest: dict[str, tuple[date, str, str]] = {}
    seen = 0
    for row in read_rows(raw_dir):
        seen += 1
        raw, day = row[0], parse_date(row[3])
        if day is None or not INDIA.search(raw):
            continue
        text = clean_screen_text(raw, vocab)
        if text is None or len(text) > MAX_CHARS:
            continue
        key = template(text)
        if key not in earliest or day < earliest[key][0]:
            earliest[key] = (day, text, channel(raw))

    rows = sorted(earliest.values())
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for day, text, chan in rows:
            mid = stable_id("r", template(text))
            row = {"id": mid, "text": text, "channel": chan, "date": day.isoformat(), "source": "reddit"}
            if mid in labels:
                row["family_hint"] = labels[mid]
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(rows), seen, sum(stable_id("r", template(text)) in labels for _, text, _ in rows)
