import re
from dataclasses import dataclass

from .clean import DEVANAGARI
from .versions import Version

DEADLINE = re.compile(r"\btoday\b|\btonight\b|\b\d+ hours?\b|\bimmediately\b|\baaj\b|\bturant\b|आज")
DOCUMENT = re.compile(r"\bpdf\b|\bletter\b|\battached\b|\bcertificate\b")
_PAY = re.compile(r"\bpay\b")
_LINK = re.compile(r"\[link:(\w+)\]")
_HINGLISH = frozenset(
    "aap aapka hai karein karo ji kamao bhejo baje kat jayega nahi ghar baithe roz raat kyunki pichle mahine turant".split()
)
# Who or what the scam pretends to be, in the order labels list them.
_BRANDS = [
    ("bank", r"\bbank\b"),
    ("PAN", r"\bpan\b"),
    ("Aadhaar", r"\baadhaar\b"),
    ("India Post", r"\bindia post\b"),
    ("courier", r"\bparcel\b|\bcourier\b"),
    ("electricity", r"\belectricity\b|\bbijli\b"),
    ("Amazon", r"\bamazon\b"),
    ("YouTube", r"\byoutube\b"),
    ("Google Maps", r"\bgoogle maps\b"),
    ("movies", r"\bmovies?\b"),
    ("crypto", r"\busdt\b|\bcrypto\b"),
]
_NEW_STEPS = [
    ("join a Telegram group", lambda t: "telegram" in t),
    ("download an app", lambda t: re.search(r"\bapp\b", t) is not None),
    ("call a number", lambda t: "[number]" in t and re.search(r"\bcall\b|\bhelpline\b", t) is not None),
]
_CHANNEL_NAMES = {"sms": "SMS", "whatsapp": "WhatsApp", "telegram": "Telegram"}
_LANG_HI = {"hindi": "हिंदी", "english": "अंग्रेज़ी", "hinglish": "हिंग्लिश"}
_STEP_HI = {
    "join a Telegram group": "अब टेलीग्राम ग्रुप में बुलाता है",
    "download an app": "अब ऐप डाउनलोड करवाता है",
    "call a number": "अब फ़ोन करवाता है",
}


@dataclass(frozen=True)
class Change:
    kind: str
    detail: str


def language(text: str) -> str:
    letters = [ch for ch in text if ch.isalpha()]
    devanagari = sum(re.match(f"[{DEVANAGARI}]", ch) is not None for ch in letters)
    if letters and devanagari / len(letters) > 0.3:
        return "hindi"
    if len(_HINGLISH & set(re.findall(r"[a-z]+", text))) >= 2:
        return "hinglish"
    return "english"


def _brands(text: str) -> list[str]:
    return [name for name, pattern in _BRANDS if re.search(pattern, text)]


def typed_changes(parent: Version, child: Version) -> list[Change]:
    """What the scammers changed between a version and its parent, from a fixed list of kinds."""
    p, c = parent.template, child.template
    changes = []

    p_lang, c_lang = language(p), language(c)
    if p_lang != c_lang:
        changes.append(Change("language", f"{p_lang} → {c_lang}"))
    # "message" means the source did not say which app the message came in.
    if parent.channel != child.channel and "message" not in (parent.channel, child.channel):
        changes.append(Change("channel", f"{parent.channel} → {child.channel}"))

    p_brands, c_brands = _brands(p), _brands(c)
    added = [b for b in c_brands if b not in p_brands]
    if added:
        removed = [b for b in p_brands if b not in c_brands]
        changes.append(Change("brand", f"{' + '.join(removed) or 'none'} → {' + '.join(added)}"))

    p_links = set(_LINK.findall(p)) - {"telegram"}
    c_links = set(_LINK.findall(c)) - {"telegram"}
    if c_links and c_links != p_links:
        changes.append(Change("link", f"{', '.join(sorted(p_links)) or 'none'} → {', '.join(sorted(c_links))}"))

    if _PAY.search(c) and "[amount]" in c and not _PAY.search(p):
        changes.append(Change("fee", "asks you to pay"))

    new_deadlines = set(DEADLINE.findall(c)) - set(DEADLINE.findall(p))
    if new_deadlines:
        changes.append(Change("deadline", ", ".join(sorted(new_deadlines))))

    for step, present in _NEW_STEPS:
        if present(c) and not present(p):
            changes.append(Change("new_step", step))

    if DOCUMENT.search(c) and not DOCUMENT.search(p):
        changes.append(Change("document", "adds a document"))

    return changes


def change_label(change: Change, lang: str) -> str:
    """A few plain words for a branch tag, in English ("en") or Hindi ("hi")."""
    after = change.detail.split(" → ")[-1]
    if lang == "hi":
        return {
            "language": f"{_LANG_HI.get(after, after)} में बदला",
            "channel": f"{_CHANNEL_NAMES.get(after, after)} पर आया",
            "brand": f"अब {after} के नाम से",
            "link": "अलग तरह का लिंक",
            "fee": "अब पैसे माँगता है",
            "deadline": "जल्दी करने का दबाव जोड़ा",
            "new_step": _STEP_HI.get(change.detail, "नया कदम जोड़ा"),
            "document": "नकली दस्तावेज़ जोड़ा",
        }[change.kind]
    return {
        "language": f"switched to {after.title()}",
        "channel": f"moved to {_CHANNEL_NAMES.get(after, after)}",
        "brand": f"became {after}",
        "link": "uses a different kind of link",
        "fee": "now asks you to pay",
        "deadline": "added a deadline",
        "new_step": f"now asks you to {change.detail}",
        "document": "added a fake document",
    }[change.kind]
