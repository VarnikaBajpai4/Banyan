# Banyan

Banyan checks an SMS, WhatsApp or Telegram message for scams and shows that scam's family tree: the first version ever seen, each change the scammers made, and the version you got. It is free, it is built for India, and it works in English and Hindi.

A banyan tree drops new roots from its branches and grows new trunks. Scams spread the same way.

**Try it:** https://varnikabajpai4.github.io/Banyan/ (built from 331 real scam messages shared on Reddit, 2020 to 2025).

**Status:** the engine and website work on real data. Most of it is English; Hindi and more Indian data are next. See `CONTEXT.md`.

## How it works

1. A message is pasted, shared to Banyan from the Android share menu, or read from a screenshot on the phone with Tesseract.js (English and Hindi). Each message is cleaned: phone numbers, UPI IDs, emails and the unique part of links are removed, and amounts become `[amount]`.
2. Near-identical messages form a **version**.
3. Versions form a **family** when they are linked by a chain of close pairs. A pair is close if it shares enough whole words (near copies) or enough rare letter groups, weighted by TF-IDF (reworded copies).
4. Inside a family, each version's **parent** is the earlier version it is most similar to. That gives the tree.
5. Each branch is labelled with what changed: a new brand, a new language, a new channel, a fee, a deadline, a new step such as "join a Telegram group", or a fake document.
6. A new message is checked two ways. A plain scam filter (naive Bayes over its words, trained on real scams and normal messages) says whether it reads like a scam. The tree places it on the closest branch. Either one can call it a scam; the tree and the category explain why.
7. Above the families sit 10 hand-written **categories** (for example account blocking, fake job tasks, parcel scams), each with plain advice in English and Hindi. A small classifier (nearest centroid over the same TF-IDF letter groups) picks a category for a message even when no family matches.

The **time-travel test** builds the trees from messages before a date, then checks messages that arrived after it, against a blocklist of messages already seen. Details: `docs/design.md`.

## Commands

Python 3.12, standard library only. From the repo root:

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
```

Then from `engine/`:

```bash
../.venv/bin/pytest -q
```

```bash
../.venv/bin/python -m banyan build ../data/example/messages.jsonl out/index.json
```

```bash
../.venv/bin/python -m banyan check out/index.json "Dear customer, your bank KYC expires today. Update now: bit.ly/x"
```

```bash
../.venv/bin/python -m banyan eval ../data/example/messages.jsonl 2026-07-01
```

Real data: download the 7 `scam_data_pt*.csv.zip` files from [mobile-scam-analysis/mms-characterization](https://github.com/mobile-scam-analysis/mms-characterization/tree/main/scam_data) into `data/raw/` and unzip them there. Git ignores `data/raw/`. Then, from `engine/`:

```bash
../.venv/bin/python -m banyan import-reddit ../data/raw ../data/reddit/messages.jsonl --labels ../data/reddit/labels.csv
```

```bash
../.venv/bin/python -m banyan eval ../data/reddit/messages.jsonl 2025-01-01 --normal ../data/normal/messages.jsonl
```

Normal (not scam) messages, used to count false alarms: download `spam_ham_india.csv` from [junioralive/india-spam-sms-classification](https://github.com/junioralive/india-spam-sms-classification/tree/main/dataset) into `data/raw/india/`, and the [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/) zip into `data/raw/uci/` and unzip it there. Then, from `engine/`:

```bash
../.venv/bin/python -m banyan import-normal ../data/raw ../data/normal/messages.jsonl
```

Then train the scam filter. It writes `data/verdict_model.json`, which is in git, so the website build can use it without the private normal messages:

```bash
../.venv/bin/python -m banyan train-verdict ../data/reddit/messages.jsonl ../data/normal/messages.jsonl
```

Website, from the repo root (it needs the index built first):

```bash
python3 -m http.server 8765 --directory web
```

```bash
cd web && node --test
```

## Where things live

- `engine/banyan/`: the engine. `clean.py`, `versions.py`, `families.py`, `categories.py` (category classifier), `verdict.py` (scam filter), `tree.py`, `changes.py`, `tricks.py`, `index.py` (what the website loads), `match.py` (checking a message), `evaluate.py` (time-travel test), `__main__.py` (command line).
- `engine/tests/`: tests.
- `web/`: the website. `js/clean.js`, `js/similarity.js`, `js/match.js` (the engine's checking, in JavaScript), `js/tree.js` (draws the family tree), `js/app.js` (the page), `js/text.js` (every English and Hindi string). `tests/parity.test.mjs` checks the JavaScript gives the same answers as Python.
- `web/manifest.webmanifest` and `web/sw.js`: make the site installable and add Banyan to the Android share menu. The service worker only catches shares (a POST to `./share`), keeps them in the phone's cache for the page to read and delete, and lets every other request through.
- `.github/workflows/pages.yml`: tests, builds and publishes the website on every push to `main`.
- `data/example/messages.jsonl`: invented example messages, each marked `"example": true`, used by the tests. Not real data, and no result from it is a real result.
- `data/reddit/messages.jsonl`: real Indian scam reports from Reddit, cleaned and with personal details hidden, made by `engine/banyan/reddit.py`. `data/raw/`: the downloaded source files (not in git).
- `data/normal/messages.jsonl`: normal messages with personal details hidden, made by `engine/banyan/normal.py`. Not in git: they are people's private chats, so each person rebuilds the file from the downloads.
- `data/verdict_model.json`: the trained scam filter (one weight per word, words seen at least twice, and its two bars), made by `engine/banyan/verdict.py`.
- `data/categories.json`: the 10 categories, the family labels under each, and their name, "how to spot it" and "what to do" in English and Hindi. Written by hand.
- `data/reddit/labels.csv`: hand-written family labels for the real messages (`id`, `family`, then the date and the start of the text to read while labelling). A blank family means no label: a one-off message, noise, or not a scam. Edit it in any spreadsheet, then rerun the import.
- `docs/design.md`: the design. `docs/PLAN.md`: architecture, parts and decisions. `docs/plans/`: build plans. `CONTEXT.md`: where things stand.

## Rules

- Free to run: no paid API, model, hosting or service.
- A message is checked on the person's own phone. No raw message, screenshot, phone number, name, account number or UPI ID is ever sent to or stored on a server. The screenshot reader (Tesseract.js 7.0.0 and its English and Hindi data, about 6 MB) is downloaded from the jsDelivr CDN only when someone first adds a screenshot.
- Banyan never calls a message "safe" and never shows "100%".
- Every number shown comes from the real pipeline. Example data is always labelled.

## Data credit

`data/reddit/messages.jsonl` is derived from the dataset of Lu, Medeiros, Butler and Traynor, "Read This Paper to Get $50 Million: An Analysis of Mobile Messaging Scams Using Reddit Data" ([arXiv 2605.16656](https://arxiv.org/abs/2605.16656), [data](https://github.com/mobile-scam-analysis/mms-characterization)), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: only reports with Indian signs are kept; phone screen text and screenshot noise are removed; numbers, links, emails, UPI IDs and usernames are replaced with placeholders; repeated messages are kept once, at their earliest date.

The normal messages come from the [SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/) by Almeida and Gómez Hidalgo (2011, CC BY 4.0) and the [Indian Telecom SMS Spam Collection](https://github.com/junioralive/india-spam-sms-classification) (MIT). Only their normal ("ham") messages are used, with personal details hidden; from the Indian set, messages about stocks and markets are dropped, because many of them are stock-tip scam chatter.
