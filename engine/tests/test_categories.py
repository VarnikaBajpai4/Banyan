import json
from datetime import date

import pytest

from conftest import EXAMPLE
from banyan.categories import DEFAULT, category_of, classify, load_categories, train
from banyan.clean import template
from banyan.data import load_messages
from banyan.evaluate import category_test
from banyan.index import build_index


def test_every_category_has_both_languages_and_each_family_one_category():
    categories = load_categories()
    assert len(categories) == 10
    for c in categories.values():
        for lang in ("en", "hi"):
            assert c[lang]["name"] and c[lang]["spot"] and c[lang]["do"]
    assert category_of(categories)["sim_kyc"] == "account_blocking"


def test_a_family_in_two_categories_is_refused(tmp_path):
    categories = json.loads(DEFAULT.read_text(encoding="utf-8"))
    categories["parcel"]["families"].append("job_task")
    path = tmp_path / "categories.json"
    path.write_text(json.dumps(categories), encoding="utf-8")
    with pytest.raises(ValueError, match="job_task"):
        load_categories(path)


def test_classifier_places_unseen_wording_in_the_right_category():
    model = train(load_messages(EXAMPLE), load_categories())
    assert classify(template("Your SBI account will be blocked today, update your PAN and KYC now"), model)[0] == "account_blocking"
    assert classify(template("Part time job from home, like videos and give hotel ratings, earn daily"), model)[0] == "job_task"


def test_category_test_counts_rescues_where_the_tree_missed():
    c = category_test(load_messages(EXAMPLE), date(2026, 7, 1), load_categories())
    assert c["tested"] > 0
    assert c["right_category"] >= c["right_family"]
    # Every right category is either one the tree also got, or a rescue.
    assert c["right_category"] - c["rescued"] <= c["right_family"]


def test_index_carries_category_advice_and_each_version_category():
    index = build_index(load_messages(EXAMPLE), load_categories())
    assert {v["category"] for v in index["versions"].values()} == {"account_blocking", "job_task"}
    blocking = index["categories"]["account_blocking"]
    assert blocking["hi"]["name"] and blocking["first_seen"] and blocking["reports"] > 0
    assert index["categories"]["sextortion"]["first_seen"] is None
    assert index["categories"]["sextortion"]["reports"] == 0
