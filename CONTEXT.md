# Context

Where things stand, for the next session on any account or device. Rewrite the parts that change; do not append a diary. History lives in git.

Last updated: 2026-12-22.

## Now

- Website v1 is live at https://varnikabajpai4.github.io/Banyan/. It still runs on the invented example data (`data/example/`). Each push to `main` tests, builds and redeploys it.
- Real data is in: `banyan import-reddit` turns the Reddit scam dataset (CC BY 4.0, 211,539 reports, 2020 to 2025) into 331 distinct Indian messages in `data/reddit/messages.jsonl`. The raw files sit in `data/raw/` (not in git; download steps in `README.md`). 38 engine tests and 15 parity tests pass.
- Family labels: `data/reddit/labels.csv` gives 133 of the 331 real messages a family, in 17 families (job task 62, parcel address 21, bank KYC 7, KBC lottery 5, MetaMask KYC 5, and smaller ones). The rest are one-offs, noise or not scams. **This is a first pass that the owner has not checked yet.**
- Real result with labels (cutoff 2025-01-01): of 111 messages after the cutoff the tree flags 3, a blocklist 0; of 28 labelled new versions the tree puts 1 in the right family.
- Family test (all 133 labelled messages): of 2,176 pairs with the same label the engine joins 240; of 261 pairs it joins, 240 share a label. So the engine is precise but splits real families apart: the version and family rules compare exact words and letter groups, and real scammers reword each message. The thresholds were tuned on clean invented data.

## Next

1. The owner checks the labels in `data/reddit/labels.csv`: is each family one scam script, and should any unlabelled message join a family?
2. Engine v1: a similarity that survives rewording (TF-IDF or small offline embeddings) for families and matching. Goal: raise the 240 joined same-label pairs while keeping wrong joins near 21; then the plain-classifier baseline for the time-travel test, and multilingual families.
3. More Indian data: messages from family and friends, with dates, especially Hindi and Hinglish (the Reddit data is English only).
4. Switch the website to real data once families hold together, with a name for each family.
5. Website v2: read screenshots (OCR in the browser), the Android share menu (PWA), share cards, family pages and scam weather.

## Known small issues (from review, deferred)

- Website: orange "new words" mark the whole paste, so a long chat comes out mostly orange; a typed `[amount]` shows as a chip; Python and JavaScript differ on a link that starts with "-".
- In `clean.py`, "Act now.Live" (no space after a period) is read as a link.
- `fake_person` fires on words like "hr" and "main" in non-scam text.
- The command line shows a raw traceback for a bad path or bad row.
- Names and PAN numbers (`ABCDE1234F`) are not redacted yet. The Reddit messages still hold names, mostly the fake names scammers use.
- Reddit text is read from screenshots, so some words are misread and some chat text around the scam remains.
- Version IDs change when an earlier message for that version is added.
