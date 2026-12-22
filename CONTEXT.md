# Context

Where things stand, for the next session on any account or device. Rewrite the parts that change; do not append a diary. History lives in git.

Last updated: 2026-12-22.

## Now

- The design in `docs/design.md` is approved.
- Engine v0 works on invented example data (`data/example/messages.jsonl`): cleaning, versions, families, trees, typed changes with English and Hindi labels, tricks, matching, the index the website will load, and the time-travel test. 32 tests pass. A fresh code review ran; its critical and important findings are fixed. Commands are in `README.md`.
- Example time-travel result (not real): of 20 messages after 2026-07-01 the tree flags 11, a blocklist 2; of 8 new versions the tree puts 4 in the right family, a blocklist 0. The misses are the Hindi and Hinglish versions and the courier version.
- Website v1 is live at https://varnikabajpai4.github.io/Banyan/ (example data). Paste a message, see the verdict, the family tree with the closest version glowing, how the model decided, the tricks and what to do, in English or Hindi. Works on phones and wide screens. Each push to `main` tests, builds and redeploys it.

## Next

1. Real data: collect dated scam messages (public datasets with clear licences, public posts, forwards from family and friends) into `data/real/`, hand-label families for a sample.
2. Engine v1: multilingual families (embeddings run offline), the stage script per family, and the plain-classifier baseline for the time-travel test.
3. Website v2: read screenshots (OCR in the browser), the Android share menu (PWA), share cards, family pages and scam weather.

## Known small issues (from review, deferred)

- Website: orange "new words" mark the whole paste, so a long chat comes out mostly orange; a typed `[amount]` shows as a chip; Python and JavaScript differ on a link that starts with "-".

- In `clean.py`, "Act now.Live" (no space after a period) is read as a link, and dotted phone numbers like `98765.43210` are not caught.
- `fake_person` fires on words like "hr" and "main" in non-scam text.
- The command line shows a raw traceback for a bad path or bad row.
- Names, PAN numbers (`ABCDE1234F`) and partial account numbers (`XX1234`) are not redacted yet.
- Version IDs change when an earlier message for that version is added.
