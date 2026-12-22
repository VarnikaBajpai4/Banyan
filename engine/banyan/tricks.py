import re

from .changes import DEADLINE, DOCUMENT

# A fee this small feels harmless to pay; the page behind it then asks for card details.
TINY_FEE_LIMIT = 100

_PAY_AMOUNT = re.compile(r"\bpay\s*(?:₹|rs\.?|inr)\s*(\d[\d,]*)")
_RULES = [
    ("fake_person", re.compile(r"\b(?:i am|i'm|main) [a-z]+|\bhr\b|\bofficer\b|\breceptionist\b|\bhelpline\b")),
    ("fake_link", re.compile(r"\[link:")),
    ("fear_of_blocking", re.compile(r"block|disconnect|\bkat jayega\b|ब्लॉक|suspend|on hold")),
    ("easy_money", re.compile(r"\bearn|\bkamao\b|\bprofit\b|\bget [^.]{0,20}\bback\b|\bdaily\b")),
    ("secrecy", re.compile(r"do not tell|don't tell|keep (?:this|it) secret|kisi ko mat")),
]


def tag_tricks(sample: str) -> list[str]:
    """Tricks used in a message. Reads the redacted sample, which still has the amounts."""
    text = sample.lower()
    tricks = []
    if DEADLINE.search(text):
        tricks.append("rush")
    fees = [int(a.replace(",", "")) for a in _PAY_AMOUNT.findall(text)]
    if fees and min(fees) <= TINY_FEE_LIMIT:
        tricks.append("tiny_fee")
    if DOCUMENT.search(text):
        tricks.append("fake_document")
    tricks += [name for name, pattern in _RULES if pattern.search(text)]
    return tricks
