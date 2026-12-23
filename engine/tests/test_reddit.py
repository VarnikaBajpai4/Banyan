import csv
import json

from banyan import reddit
from banyan.reddit import channel, clean_screen_text, import_reddit, parse_date, read_labels, vocabulary

HEADER = ["Extracted Text", "Phone Number", "Email", "timestamp", "Semantically Cleaned Text", "cleaned", "cluster"]
KYC = "12:14 oH) La Dear customer your SBI KYC is pending. Update today or your account will be blocked. Call +91 98765 43210"


def write_parts(tmp_path, part1, part2):
    for n, rows in ((1, [HEADER, *part1]), (2, part2)):
        with (tmp_path / f"scam_data_pt{n}.csv").open("w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows([r + [""] * (7 - len(r)) if len(r) > 1 else r for r in rows])


def test_parse_date_reads_both_formats():
    assert parse_date("2025-09-04T14:24:09Z").isoformat() == "2025-09-04"
    assert parse_date("2/12/23 13:21").isoformat() == "2023-02-12"
    assert parse_date("") is None


def test_screen_noise_and_personal_details_are_removed():
    vocab = vocabulary([KYC.replace("Dear", "")] * 25 + [KYC] * 25)
    out = clean_screen_text("Xq " + KYC + " vbn", vocab)
    assert out == "Dear customer your SBI KYC is pending. Update today or your account will be blocked. Call [number]"


def test_mostly_noise_is_dropped():
    vocab = vocabulary([KYC] * 25)
    assert clean_screen_text("Dear customer your Qzx Vbnm Plok Wert Yuio Asdf Ghjk Zxcv Bnmq", vocab) is None
    assert clean_screen_text("Dear customer your account", vocab) is None


def test_channel_comes_from_the_screen():
    assert channel("Messages and calls are end-to-end encrypted. Hi") == "whatsapp"
    assert channel("join our Telegram group") == "telegram"
    assert channel("Your parcel is held") == "message"


def test_import_keeps_indian_reports_once_at_the_earliest_date(tmp_path, monkeypatch):
    monkeypatch.setattr(reddit, "MIN_REPORTS", 1)
    us = "Your USPS package is held at the depot. Pay the small fee today to release it now please"
    write_parts(
        tmp_path,
        [["", "", "", "2025-03-10T06:00:00Z"], [KYC, "", "", "2025-03-10T06:00:00Z"], [us, "", "", "2025-03-11T06:00:00Z"]],
        [[KYC.replace("98765 43210", "91234 56789"), "", "", "1/5/25 10:00"], [KYC, "", "", ""], ["cut row"]],
    )
    out = tmp_path / "messages.jsonl"
    assert import_reddit(tmp_path, out) == (1, 5, 0)
    (row,) = [json.loads(line) for line in out.read_text().splitlines()]
    assert row["date"] == "2025-01-05"
    assert row["channel"] == "message"
    assert "98765" not in row["text"] and "91234" not in row["text"]


def test_labels_become_family_hints(tmp_path, monkeypatch):
    monkeypatch.setattr(reddit, "MIN_REPORTS", 1)
    write_parts(tmp_path, [[KYC, "", "", "2025-03-10T06:00:00Z"]], [])
    out = tmp_path / "messages.jsonl"
    import_reddit(tmp_path, out)
    mid = json.loads(out.read_text())["id"]
    (tmp_path / "labels.csv").write_text(f"id,family,text\n{mid},sim_kyc,x\nrother, ,y\n", encoding="utf-8")
    labels = read_labels(tmp_path / "labels.csv")
    assert labels == {mid: "sim_kyc"}
    assert import_reddit(tmp_path, out, labels) == (1, 1, 1)
    assert json.loads(out.read_text())["family_hint"] == "sim_kyc"
