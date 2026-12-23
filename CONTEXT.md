# Context

Where things stand, for the next session on any account or device. Rewrite the parts that change; do not append a diary. History lives in git.

Last updated: 2026-12-23.

## Now

- Website v1 is live at https://varnikabajpai4.github.io/Banyan/. It still runs on the invented example data (`data/example/`). Each push to `main` tests, builds and redeploys it.
- Real data is in: `banyan import-reddit` turns the Reddit scam dataset (CC BY 4.0, 211,539 reports, 2020 to 2025) into 331 distinct Indian messages in `data/reddit/messages.jsonl`. The raw files sit in `data/raw/` (not in git; download steps in `README.md`). 46 engine tests and 16 website tests pass.
- Family labels: `data/reddit/labels.csv` gives 133 of the 331 real messages a family, in 17 families (job task 62, parcel address 21, bank KYC 7, KBC lottery 5, MetaMask KYC 5, and smaller ones). The rest are one-offs, noise or not scams. **This is a first pass that the owner has not checked yet.**
- Engine v1 families: two versions are close if they share enough content words (Jaccard ≥ 0.18, the v0 rule) or their TF-IDF letter groups are similar (cosine ≥ 0.16, new). Families are chains of close pairs.
- Family test (all 133 labelled messages): of 2,176 pairs with the same label, v1 joins 893 (v0 joined 240); 51 joined pairs have different labels (v0: 21). 331 messages now make 192 families (v0: 270). The example data still makes its 4 correct families.
- The 51 wrong joins: bank KYC with SIM KYC (28, arguably one KYC lineage), reward points with the KYC messages, and one job message pulled in through a recruitment e-KYC message. That last one is the cost of chaining.
- Time-travel test on real data (cutoff 2025-01-01): unchanged, because matching is unchanged. Of 111 messages after the cutoff the tree flags 3, a blocklist 0; of 28 labelled new versions it puts 1 in the right family. Lowering the match bar from 0.35 to 0.25 would put 13 of 29 in the right family with none wrong, but the bar cannot be lowered safely until there are normal messages to count false alarms on.
- Categories: `data/categories.json` holds the 10 categories with English and Hindi advice (a first draft for the owner to check). A nearest-centroid classifier picks a category. Category test, cutoff 2025-01-01: of 29 labelled messages after it, the classifier picks the right category for 21, the tree finds the right family for 2, and the classifier is right for 19 that the tree missed. The index now carries each category's advice, first date, report count and the classifier. Checking a message returns a category in Python and in the website's JavaScript (same answer on all 331 real messages). The result page now leads with the category and its advice, then shows the tree as proof (approved by the owner). The site still runs on example data, which teaches only 2 categories, and shows a category only at a score of 0.1 or more, a placeholder bar.
- The thresholds were picked on the same labels they are scored on, and the labels are unchecked, so treat these numbers as a first measure, not a final result.

## Next

1. The owner checks the labels in `data/reddit/labels.csv`, then the family test is rerun.
2. The owner checks the advice wording in `data/categories.json`.
3. Add normal messages (bank alerts, OTPs, delivery updates, personal chats) from a public dataset with a clear licence, so false alarms can be counted. Then tune the match bar, set a "no category" bar for the classifier, and add the plain-classifier baseline to the time-travel test.
4. Multilingual families: Hindi and Hinglish versions still do not join their English family (the Devanagari KYC example stays apart).
5. More Indian data: messages from family and friends, with dates, especially Hindi and Hinglish (the Reddit data is English only).
6. Switch the website to real data once families hold together, with a name for each family.
7. Website v2: read screenshots (OCR in the browser), the Android share menu (PWA), share cards, family pages and scam weather.

## Known small issues (from review, deferred)

- Website: orange "new words" mark the whole paste, so a long chat comes out mostly orange; a typed `[amount]` shows as a chip; Python and JavaScript differ on a link that starts with "-".
- In `clean.py`, "Act now.Live" (no space after a period) is read as a link.
- `fake_person` fires on words like "hr" and "main" in non-scam text.
- The command line shows a raw traceback for a bad path or bad row.
- Names and PAN numbers (`ABCDE1234F`) are not redacted yet. The Reddit messages still hold names, mostly the fake names scammers use.
- Reddit text is read from screenshots, so some words are misread and some chat text around the scam remains.
- Version IDs change when an earlier message for that version is added.
