from datetime import date

from conftest import EXAMPLE
from banyan.__main__ import main
from banyan.data import load_messages
from banyan.evaluate import time_travel


def test_time_travel_on_example_data():
    result = time_travel(load_messages(EXAMPLE), date(2026, 7, 1))
    assert result["new_versions"] > 0
    # A blocklist only knows exact templates, so it cannot catch a new version by definition.
    assert result["new_blocklist_caught"] == 0
    assert result["new_tree_right_family"] > 0
    assert result["new_tree_caught"] >= result["new_tree_right_family"]
    # On every message after the cutoff, the blocklist catches repeats of old versions.
    assert 0 < result["all_blocklist_caught"] < result["all_tree_caught"] <= result["all_messages"]
    assert result["example_data"] is True


def test_cli_build_check_eval(tmp_path, capsys):
    out = tmp_path / "index.json"
    main(["build", str(EXAMPLE), str(out)])
    assert out.exists()
    main(["check", str(out), "Dear customer, your bank KYC expires today. Update now: bit.ly/zz"])
    assert '"status": "match"' in capsys.readouterr().out
    main(["eval", str(EXAMPLE), "2026-07-01"])
    printed = capsys.readouterr().out
    assert "Example data" in printed
    assert "100%" not in printed and "%" not in printed
