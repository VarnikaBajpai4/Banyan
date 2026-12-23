import re

PLACEHOLDER = r"\[[a-z:]+\]"
DEVANAGARI = "\u0900-\u097f"

# Not preceded by a word character, dot or hyphen, so "habit.ly/x" is not read as "bit.ly/x".
_START = r"(?<![\w.-])"
_KNOWN_TLDS = "com|in|net|org|top|xyz|info|co|site|online|link|live|app|shop|vip|icu|cc|me|io|ly"

# Order matters: emails before UPI IDs (both contain "@"), and specific link
# hosts before the generic web-link rule.
_PERSONAL = [
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "[email]"),
    (r"[\w.-]+@[a-zA-Z][a-zA-Z0-9]+\b", "[upi]"),
    (r"(?<![\w.])@\w{3,}", "[handle]"),
    (_START + r"(?:https?://)?(?:www\.)?(?:t|telegram)\.me/\S*", "[link:telegram]"),
    (_START + r"(?:https?://)?(?:www\.)?(?:wa\.me|chat\.whatsapp\.com)/\S*", "[link:whatsapp]"),
    (_START + r"(?:https?://)?(?:bit\.ly|tinyurl\.com|cutt\.ly|is\.gd|rb\.gy|t\.co|shorturl\.at)/\S*", "[link:short]"),
    (
        # Any URL, any host or IP followed by a path, or a bare host on a known TLD.
        r"https?://\S+|\bwww\.\S+"
        r"|\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?/\S*"
        r"|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,24}/\S*"
        rf"|\b(?:[a-z0-9-]+\.)+(?:{_KNOWN_TLDS})\b",
        "[link:web]",
    ),
    # Indian mobile numbers (with optional +91 or 0), long account-style numbers,
    # numbers with any other country code, 3-3-4 numbers such as (555) 123-4567, and
    # partly hidden numbers such as XX1234, ***4206, 70813XXXXX or 4477XXXXXXXX8006.
    # Shorter digit runs are left alone so amounts and OTP-length numbers survive.
    (
        r"(?<!\d)(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)|(?<![\d₹])\d{9,18}(?!\d)"
        r"|\+\d{1,3}(?:[ ().-]*\d){7,14}(?!\d)|(?<!\d)\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?!\d)"
        r"|(?<![\w*])(?:\d{1,6}[*x]{3,}\d{0,6}|[*x]{2,}\d{2,6})(?![\w*])",
        "[number]",
    ),
]
_PERSONAL_RE = [(re.compile(p, re.IGNORECASE), r) for p, r in _PERSONAL]
_AMOUNT_RE = re.compile(
    r"(?:₹|\brs\.?|\binr)\s*\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s*(?:usdt|rupees)\b", re.IGNORECASE
)


def redact(text: str) -> str:
    """Remove personal details and unique link parts, keeping case and amounts, for display."""
    for pattern, placeholder in _PERSONAL_RE:
        text = pattern.sub(placeholder, text)
    return " ".join(text.split())


def template(text: str) -> str:
    """The comparable form of a message: redacted, amounts hidden, lower case."""
    return _AMOUNT_RE.sub("[amount]", redact(text)).lower()
