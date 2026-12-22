# Context

Where things stand, for the next session on any account or device. Rewrite the parts that change; do not append a diary. History lives in git.

Last updated: 2026-12-22.

## Now

- The design in `docs/design.md` is approved.
- Engine v0 works on invented example data (`data/example/messages.jsonl`): cleaning, versions, families, trees, typed changes with English and Hindi labels, tricks, matching, the index the website will load, and the time-travel test. 32 tests pass. A fresh code review ran; its critical and important findings are fixed. Commands are in `README.md`.
- Example time-travel result (not real): of 20 messages after 2026-07-01 the tree flags 11, a blocklist 2; of 8 new versions the tree puts 4 in the right family, a blocklist 0. The misses are the Hindi and Hinglish versions and the courier version.
- Nothing is committed yet. The owner reviews, then commits with their own identity.

## Next

1. Owner reviews the engine code and commits.
2. Real data: collect dated scam messages (public datasets with clear licences, public posts, forwards from family and friends) into `data/real/`, hand-label families for a sample.
3. Engine v1: multilingual families (embeddings run offline), the stage script per family, and the plain-classifier baseline for the time-travel test.
4. Website plan: paste or screenshot, in-browser matching (port `clean.py`, `similarity.py`, `match.py` to JavaScript), cute tree, "How we know", English and Hindi.

## Known small issues (from review, deferred)

- In `clean.py`, "Act now.Live" (no space after a period) is read as a link, and dotted phone numbers like `98765.43210` are not caught.
- `fake_person` fires on words like "hr" and "main" in non-scam text.
- The command line shows a raw traceback for a bad path or bad row.
- Names, PAN numbers (`ABCDE1234F`) and partial account numbers (`XX1234`) are not redacted yet.
- Version IDs change when an earlier message for that version is added.
