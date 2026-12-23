import json
import math
from collections import Counter
from pathlib import Path

from .clean import template
from .data import Message
from .similarity import cosine, idf_table, letter_groups, unit, weigh

DEFAULT = Path(__file__).resolve().parents[2] / "data" / "categories.json"


def load_categories(path: Path = DEFAULT) -> dict:
    """The hand-written categories: for each, its family labels and its name and advice in English and Hindi."""
    categories = json.loads(Path(path).read_text(encoding="utf-8"))
    families = Counter(f for c in categories.values() for f in c["families"])
    if repeated := [f for f, n in families.items() if n > 1]:
        raise ValueError(f"{path}: families in more than one category: {repeated}")
    return categories


def category_of(categories: dict) -> dict[str, str]:
    return {f: cid for cid, c in categories.items() for f in c["families"]}


def train(messages: list[Message], categories: dict) -> dict:
    """A nearest-centroid classifier: each category's centroid is the normalised sum of its
    messages' TF-IDF letter-group vectors. Only messages whose family label maps to a category train it."""
    of = category_of(categories)
    labelled = [(letter_groups(template(m.text)), of[m.family_hint]) for m in messages if m.family_hint in of]
    if not labelled:
        raise ValueError("no message has a family label that maps to a category")
    idf = idf_table([groups for groups, _ in labelled])
    unseen = math.log(1 + len(labelled))
    sums: dict[str, Counter] = {}
    for groups, cid in labelled:
        sums.setdefault(cid, Counter()).update(weigh(groups, idf, unseen))
    return {"idf": idf, "unseen": unseen, "centroids": {cid: unit(total) for cid, total in sums.items()}}


def classify(tpl: str, model: dict) -> tuple[str, float]:
    """The closest category to a template, and its cosine similarity. Ties go to the first id alphabetically."""
    vector = weigh(letter_groups(tpl), model["idf"], model["unseen"])
    scores = sorted(((cosine(vector, c), cid) for cid, c in model["centroids"].items()), key=lambda s: (-s[0], s[1]))
    best, cid = scores[0]
    return cid, best
