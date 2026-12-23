import json
from datetime import date

from conftest import EXAMPLE
from banyan.data import load_messages
from banyan.evaluate import baseline_test
from banyan.normal import fix_encoding, import_normal

CHATS = [
    "Ok see you at 7 then", "Did you eat? Mom is asking", "Running late, start without me",
    "Can you send the notes from class today", "Happy birthday! Have a great day", "I reached home",
]


def test_fix_encoding_undoes_double_decoding():
    assert fix_encoding("ItÃ¢â‚¬â„¢s done") == "It’s done"
    assert fix_encoding("Itâ€™s fine") == "It’s fine"
    assert fix_encoding("already fine, नमस्ते") == "already fine, नमस्ते"


def test_import_keeps_ham_drops_market_chatter_and_repeats(tmp_path):
    (tmp_path / "uci").mkdir()
    (tmp_path / "india").mkdir()
    (tmp_path / "uci" / "SMSSpamCollection").write_text(
        "ham\tOk lar, call 9876543210\nspam\tWin a prize now\nham\tOk lar, call 9123456789\n", encoding="utf-8"
    )
    (tmp_path / "india" / "spam_ham_india.csv").write_text(
        "Msg,Label\nHi team I will join at 3,ham\nThe stocks we hold will rise today,ham\nFree data claim now,spam\n",
        encoding="utf-8",
    )
    out = tmp_path / "normal.jsonl"
    assert import_normal(tmp_path, out) == {"uci": 1, "india": 1}
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert [r["text"] for r in rows] == ["Ok lar, call [number]", "Hi team I will join at 3"]


def test_baseline_test_scores_tree_and_plain_filter_on_the_same_messages():
    b = baseline_test(load_messages(EXAMPLE), date(2026, 7, 1), CHATS * 2)
    assert b["scams"] == 20
    assert 0 < b["normal"] < len(CHATS) * 2
    for key in ("tree_scams", "baseline_scams"):
        assert 0 <= b[key] <= b["scams"]
    for key in ("tree_normal", "baseline_normal"):
        assert 0 <= b[key] <= b["normal"]
