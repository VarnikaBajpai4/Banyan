# Context

Where things stand, for the next session on any account or device. Rewrite the parts that change; do not append a diary. History lives in git.

Last updated: 2026-12-23.

## Now

- The website is live at https://varnikabajpai4.github.io/Banyan/ and runs on the real data (`data/reddit/`). A screenshot can be added (picked, pasted or dropped) and is read on the phone with Tesseract.js, English and Hindi; the first one downloads about 6 MB. Added to an Android home screen, Banyan appears in the share menu: a shared text or screenshot opens Banyan and is checked (`web/manifest.webmanifest`, `web/sw.js`). Each push to `main` tests, builds and redeploys it. The home page plants the 4 biggest named families (each a preview of its 7 most reported versions); the example buttons use real messages (bank KYC, job, parcel). A result shows your line and the family's 10 most reported versions, with a button to show all. The index is 618 KB (168 KB as sent).
- Real data is in: `banyan import-reddit` turns the Reddit scam dataset (CC BY 4.0, 211,539 reports, 2020 to 2025) into 331 distinct Indian messages in `data/reddit/messages.jsonl`. The raw files sit in `data/raw/` (not in git; download steps in `README.md`). 53 engine tests and 16 website tests pass.
- Family labels: `data/reddit/labels.csv` gives 142 of the 331 real messages a family, in 17 families (job task 63, parcel address 21, investment group 10, bank KYC 7, KBC lottery 5, MetaMask KYC 5, and smaller ones). The rest are one-offs, noise or not scams. All 331 were checked in a second full pass on 2026-12-23: one label removed (a victim's warning post), ten added. Two kinds of real scam fit no family yet and wait for the owner: fake legal or debt notices, and fake traffic fines (challan, "RTO office" group).
- Engine v1 families: two versions are close if they share enough content words (Jaccard ≥ 0.18, the v0 rule) or their TF-IDF letter groups are similar (cosine ≥ 0.16, new). Families are chains of close pairs.
- Family test (all 142 labelled messages): of 2,282 pairs with the same label, v1 joins 934 (v0 joined 240 of 2,176); 63 joined pairs have different labels. 331 messages now make 192 families (v0: 270). The example data still makes its 4 correct families.
- The 51 wrong joins: bank KYC with SIM KYC (28, arguably one KYC lineage), reward points with the KYC messages, and one job message pulled in through a recruitment e-KYC message. That last one is the cost of chaining.
- Time-travel test on real data (cutoff 2025-01-01): unchanged, because matching is unchanged. Of 111 messages after the cutoff the tree flags 3, a blocklist 0; of 28 labelled new versions it puts 1 in the right family. Lowering the match bar from 0.35 to 0.25 would put 13 of 29 in the right family with none wrong, but the bar cannot be lowered safely until there are normal messages to count false alarms on.
- Categories: `data/categories.json` holds the 10 categories with English and Hindi advice (checked and corrected on 2026-12-23). A nearest-centroid classifier picks a category. Category test, cutoff 2025-01-01: of 33 labelled messages after it, the classifier picks the right category for 24, the tree finds the right family for 13, and the classifier is right for 11 that the tree missed. The index now carries each category's advice, first date, report count and the classifier. Checking a message returns a category in Python and in the website's JavaScript (same answer on all 331 real messages). The result page now leads with the category and its advice, then shows the tree as proof (approved by the owner).
- Normal messages: `banyan import-normal` builds 5,509 normal messages (UCI and Indian sets, not in git; steps in `README.md`). Bars are set so at most 1 in 1,000 normal messages trips them: match 0.25 (was 0.35), scam type 0.2. With these, on real data (cutoff 2025-01-01) the tree flags 18 of 111 later scams (was 3) and puts 12 of 28 labelled new versions in the right family (was 1); of 5,509 normal messages, 3 are called likely a scam and 2 get a scam type.
- Verdict (owner decision): the plain naive Bayes filter gives the verdict, and the tree and categories explain it. Held out (cutoff 2025-01-01): the filter flags 82 of 111 later scams and 2 of 1,352 normal messages; the tree alone flags 18 and 0. The trained filter is in `data/verdict_model.json` (word weights only) and runs on the website, giving the same answer as Python on 1,831 messages. A message with no family whose words read like a scam now gets the alert card. The normal set is mostly UK and Singapore chat and has no bank alerts or OTPs, so real false alarms may be higher.
- The thresholds were picked on the same labels they are scored on, and the labels are unchecked, so treat these numbers as a first measure, not a final result.

## Next

1. The owner decides where fake legal or debt notices and fake traffic fines go: a new family under an existing scam type, or a new scam type.
2. Add real bank alerts and OTP messages to the normal set, retrain the filter (`banyan train-verdict`) and recheck false alarms.
3. Multilingual families: Hindi and Hinglish versions still do not join their English family (the Devanagari KYC example stays apart).
4. More Indian data: messages from family and friends, with dates, especially Hindi and Hinglish (the Reddit data is English only).
5. Website v2: share cards, family pages and scam weather. Try the share menu on a real Android phone (add to home screen, then share a WhatsApp message to Banyan).

## Known small issues (from review, deferred)

- Website: orange "new words" mark the whole paste, so a long chat comes out mostly orange; a typed `[amount]` shows as a chip; Python and JavaScript differ on a link that starts with "-".
- In `clean.py`, "Act now.Live" (no space after a period) is read as a link.
- `fake_person` fires on words like "hr" and "main" in non-scam text.
- The command line shows a raw traceback for a bad path or bad row.
- Names and PAN numbers (`ABCDE1234F`) are not redacted yet; real messages shown on the site can hold the fake names scammers use, and screenshot noise. The Reddit messages still hold names, mostly the fake names scammers use.
- Reddit text is read from screenshots, so some words are misread and some chat text around the scam remains.
- Version IDs change when an earlier message for that version is added.
