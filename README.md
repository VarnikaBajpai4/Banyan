# Banyan

Banyan checks an SMS, WhatsApp or Telegram message for scams and shows that scam's family tree: the first version ever seen, each change the scammers made, and the version you got. It is free, it is built for India, and it works in English and Hindi.

A banyan tree drops new roots from its branches and grows new trunks. Scams spread the same way.

**Status:** the engine works on invented example data. The website is not built yet. See `CONTEXT.md`.

## How it works

1. Each message is cleaned: phone numbers, UPI IDs, emails and the unique part of links are removed, and amounts become `[amount]`.
2. Near-identical messages form a **version**.
3. Versions that share their key words form a **family**.
4. Inside a family, each version's **parent** is the earlier version it is most similar to. That gives the tree.
5. Each branch is labelled with what changed: a new brand, a new language, a new channel, a fee, a deadline, a new step such as "join a Telegram group", or a fake document.
6. A new message is checked against every version and placed on the closest branch.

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

## Where things live

- `engine/banyan/`: the engine. `clean.py`, `versions.py`, `families.py`, `tree.py`, `changes.py`, `tricks.py`, `index.py` (what the website loads), `match.py` (checking a message), `evaluate.py` (time-travel test), `__main__.py` (command line).
- `engine/tests/`: tests.
- `data/example/messages.jsonl`: invented example messages, each marked `"example": true`. Not real data, and no result from it is a real result.
- `docs/design.md`: the design. `docs/PLAN.md`: architecture, parts and decisions. `docs/plans/`: build plans. `CONTEXT.md`: where things stand.

## Rules

- Free to run: no paid API, model, hosting or service.
- A message is checked on the person's own phone. No raw message, phone number, name, account number or UPI ID is ever sent to or stored on a server.
- Banyan never calls a message "safe" and never shows "100%".
- Every number shown comes from the real pipeline. Example data is always labelled.
