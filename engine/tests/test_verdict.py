import math

from conftest import EXAMPLE
from banyan.clean import template
from banyan.data import load_messages
from banyan.index import build_index
from banyan.match import check
from banyan.verdict import bar_for, calibrated, score, train

SCAMS = [
    "Your KYC is pending, update now or your account will be blocked",
    "You won a lucky draw prize, pay the fee to claim your prize now",
    "Part time job, like videos and earn daily, pay to unlock tasks",
] * 3
NORMAL = ["Are we still meeting for lunch tomorrow", "Running late, start without me", "Did you eat? Mom is asking",
          "Happy birthday, have a great day", "Send me the class notes please", "I reached home safely"] * 3


def test_scam_words_score_above_normal_words():
    model = train(SCAMS, NORMAL)
    assert score(template("Update your KYC now or the account will be blocked"), model) > 0
    assert score(template("Are you home for lunch"), model) < 0


def test_rare_words_stay_out_of_the_shipped_model():
    model = train(SCAMS + ["Priyanka sent the prize"], NORMAL)
    assert "priyanka" not in model["weights"]
    assert "prize" in model["weights"]


def test_bar_lets_through_at_most_the_share():
    scores = [float(s) for s in range(1000)]
    assert bar_for(scores, 0.001) == 998.0
    assert sum(s > bar_for(scores, 0.001) for s in scores) == 1
    assert bar_for(scores, 0.0) == 999.0
    assert bar_for([], 0.001) == -math.inf


def test_words_alone_can_give_a_scam_verdict_without_a_family():
    model = calibrated(SCAMS, NORMAL)
    index = build_index(load_messages(EXAMPLE), verdict=model)
    lottery = check("You won a lucky draw prize, pay the fee now to claim your prize", index)
    assert lottery["status"] == "no_family" and lottery["confidence_label"] != "not sure"
    lunch = check("Are we still meeting for lunch tomorrow at one", index)
    assert lunch["confidence_label"] == "not sure"
