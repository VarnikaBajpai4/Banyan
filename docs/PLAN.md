# Plan

## Product

Banyan checks a pasted message or screenshot from SMS, WhatsApp or Telegram. It gives a verdict with an honest confidence, places the message in its scam family tree (first version, each change, the person's own version), explains the tricks, predicts what the scammers do next, and says what to do. It is free, works on low-end Android phones, and speaks English and Hindi.

Done for the first version: a person checks a real scam message on their phone and can explain the result without help; the time-travel test beats both baselines; share cards, family pages and the scam weather page work. Full detail: `docs/design.md`.

## Architecture

```mermaid
flowchart LR
  subgraph Offline["Offline engine (Python, owner's Mac or free CI)"]
    raw[(Dated messages)] --> clean[Clean + template]
    clean --> versions[Versions]
    versions --> families[Families]
    families --> trees[Trees + typed changes]
    trees --> labels[Local LLM: plain-word labels, cached]
    labels --> index[Static index files]
    families --> eval[Time-travel test]
  end
  subgraph Phone["In the browser, on the phone"]
    paste([Paste or screenshot]) --> ocr[OCR]
    ocr --> match[Match against index]
    paste --> match
    match --> result[Verdict, tree, tricks, next step, what to do]
  end
  index --> match
  result -. opt-in cleaned template .-> worker[Free serverless endpoint + DB]
  worker --> raw
```

## Parts

| Part | What it does | Status |
|---|---|---|
| Data | Collect, clean, template and date scam messages | building: 49 invented example messages in `data/example/`; 331 real Indian messages from the Reddit dataset in `data/reddit/`, 133 with first-pass family labels; label check and Hindi data todo |
| Engine | Versions, families, trees, typed changes, stages, tricks, verdict | building: v0 done except stages and the calibrated classifier |
| Labels | Plain-word change labels and trick text (EN, HI) | building: rule-based labels in v0; local LLM polish later |
| Time-travel test | Proves new-variant recall against blocklist and plain classifier | building: runs against the blocklist; plain classifier baseline todo |
| Website | Paste or screenshot, result page, cute tree, "How we know", Hindi | building: v1 done (paste, verdict, tree, how we know, tricks, what to do, English and Hindi); screenshot reading and the Android share menu todo |
| Growth | Opt-in "add to the tree", share cards, family pages, scam weather, PWA share target | todo |

Status is todo, building or done. Update the table and the diagram when a part changes.

## Notes for the JavaScript port (website plan)

- Python's `\d`, `\w` and `\b` match Unicode (for example Devanagari digits); JavaScript's do not, even with `/u`. Use explicit classes such as `[0-9०-९]`.
- `shingles` and the 2,000-character cut count code points. In JavaScript use `Array.from(text)`, or emoji split and similarity changes.
- Ranking ties break by version ID, ascending. Copy that order.
- Port `match.candidates` (how a pasted chat is split) as its own function, so it can be tested alone.
- Before porting, consider moving the keyword lists in `changes.py` and `tricks.py` into one table per concept, and the change labels into one table per language, so the port copies two tables instead of several lists.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-22 | Track scam lineage (families, versions, trees), not just yes or no | Existing checkers (ScamShield, ScamShield AI, Ruk bhAI, Scamio, WhatsApp Scam Alert) only give a verdict; lineage lets us catch new variants, explain changes and predict the next step |
| 2026-12-22 | Website first, not a bot | The owner and their circle do not use Telegram; WhatsApp bots cost money per reply; a site shows the tree best |
| 2026-12-22 | Hybrid engine: classic ML builds the tree, a local LLM only writes labels | The tree must be real, testable ML; an LLM-led engine would invent parents and cost money |
| 2026-12-22 | Check messages in the browser; static site | Budget is ₹0, and the message never leaving the phone is the strongest privacy promise |
| 2026-12-22 | Cute sticker-style tree as the look | The owner wants the model to be the impressive part and the interface to be simple and friendly for all ages |
| 2026-12-22 | Name: Banyan | A banyan drops new roots from its branches and grows new trunks, the way scams spawn new versions |
| 2026-12-22 | Work stays uncommitted on `main`; no branch | The owner asked for no commits; the repo had no commits, so a branch would add nothing. The owner commits after review |
| 2026-12-22 | Commands, rules and layout live in `README.md`; local editor and assistant notes stay out of git | The owner's public GitHub must show no tool traces; `README.md`, `CONTEXT.md` and `docs/` carry everything a new session needs |
| 2026-12-22 | Build plans live in `docs/plans/` | Keeps them in git for both devices, with no tool names in paths |
| 2026-12-22 | Engine v0 uses only the Python standard library | The same simple maths (character 3-grams, Jaccard) must be ported to JavaScript for in-browser checking; no dependency to install or pay for |
| 2026-12-22 | Develop on 46 invented example messages, all marked `"example": true` | No real dated data yet; the example set lets every part be built and tested. Every number from it is labelled as example output |
| 2026-12-22 | A version = messages whose templates have character 3-gram Jaccard ≥ 0.9 | At 0.8, real changes such as "bank" to "Aadhaar" merged into one version; 0.9 gave the 20 hand-labelled versions. Re-tune on real data |
| 2026-12-22 | A family = versions chained by content-word Jaccard ≥ 0.18 | Character 3-grams linked the KYC and electricity scams (0.29) above some links inside a family; whole words separated them (highest cross-family 0.15). The margin is thin on example data |
| 2026-12-22 | A version's parent = the earlier version with the highest character 3-gram Jaccard | The rule from the design: simple, explainable, testable |
| 2026-12-22 | Matching uses character 3-gram Jaccard; "match" at ≥ 0.35, "very likely" at ≥ 0.6 | Portable to JavaScript; thresholds from the example data. They become calibrated confidence once the classifier exists |
| 2026-12-22 | Version status has 3 states: spreading (report in the last 30 days of data), quiet, stopped (no report for 60 days) | The design named 2 states; the gap between 30 and 60 days needed a name |
| 2026-12-22 | Rule-based change labels and tricks in v0, no local LLM yet | Ollama is not installed and the Mac has 8 GB of memory; rules give fixed, testable labels now. A small local model can polish wording later |
| 2026-12-22 | Tricks are read from the redacted sample, which keeps amounts | "Tiny fee" needs the amount (≤ ₹100); amounts are not personal data |
| 2026-12-22 | Known limit: Hindi (Devanagari) and Hinglish versions often fail to join their English family | Character and word overlap across scripts is near zero. Multilingual embeddings (next engine plan) should fix it |
| 2026-12-22 | Any link with a path, any IP link and bare hosts on common scam TLDs become `[link:web]` | Review found that a fixed TLD list let `abc.io/xyz123` and `192.168.1.1/login` reach the index |
| 2026-12-22 | `[number]` = Indian mobile numbers (optional +91 or 0, spaces or hyphens) and 9 to 18 digit account-style numbers | The old "any 6+ digits" rule turned `₹250000` into `₹[number]`, so the same scam got different templates |
| 2026-12-22 | A pasted chat keeps its last 2,000 characters, and each line is also checked alone | The scam usually comes last in a pasted chat; the old "first 2,000" rule missed it |
| 2026-12-22 | Shown similarity is capped at 0.99, and the time-travel test prints counts, not percentages | The site never shows "100%" |
| 2026-12-22 | Time-travel test reports two views: all messages after the cutoff (tree vs blocklist), and new versions (tree right-family vs blocklist) | A blocklist catches no new version by definition, so a new-versions-only comparison is 0 by construction. The all-messages view is the fair comparison. Example result (not real): all 20 later messages, tree 11, blocklist 2; 8 new versions, tree 4 in the right family, blocklist 0 |
| 2026-12-22 | Message rows with empty text are rejected with their line number | Empty texts shared one version ID and silently overwrote each other |
| 2026-12-22 | Host on GitHub Pages, deployed by a GitHub Actions workflow, instead of Cloudflare Pages | The GitHub CLI was already signed in and the Cloudflare CLI was not installed; both are free. The workflow runs the engine and website tests, builds the index and publishes `web/` |
| 2026-12-22 | Website v1 is plain HTML, CSS and JavaScript modules, no framework, no build step | Fast on low-end phones and nothing to install; the page is small enough not to need a framework |
| 2026-12-22 | `web/js/clean.js`, `similarity.js` and `match.js` port the Python engine; `web/tests/parity.test.mjs` checks both give the same status, template and best version | The site and the time-travel test must judge a message the same way |
| 2026-12-22 | The generated `web/data/index.json` is not in git; the workflow builds it | One source of truth (the messages file), no stale copy |
| 2026-12-22 | On the tree, only the branches leading to the user's version carry change tags; stopped versions stay in their own colours but faded | Tags on every branch crowded a phone screen; full grey made the example tree look dead because most example versions are old |
| 2026-12-22 | Family names come from a small table keyed by the hand label (`web/js/text.js`) | The engine has no family names yet; real data will need names written per family |
| 2026-12-22 | Home page is a grove scene: every known scam family planted as its own tree on one hill, sized by reports, with a wooden name sign; the result is a scene with the verdict and the tapped version floating either side of the user's family tree | The owner wanted the page to use its space and look crafted; drawing the families themselves fills the space with the product's real data instead of decoration |
| 2026-12-22 | First real data: the Reddit scam dataset of Lu et al. (CC BY 4.0), filtered to reports with Indian signs | Searches found most "Indian scam" datasets are AI-written or undated, which would give fake trees; this one is real, dated (post time) and allows reuse with credit. It is English only and mostly from the US and Canada, so it gives 331 Indian messages |
| 2026-12-22 | Rupee and INR signs are case-sensitive and must end the number | Lower-case matching kept parcel codes like "RS1234RU" and OCR misreads like "Inr" for the German "Ihr" |
| 2026-12-22 | Screenshot noise is cut with a vocabulary built from the reports: a word seen in 25 or more reports is real; a message is trimmed to its first and last run of 3 real words and dropped if under 70% of its words are real | Status bars and misread icons leave junk at the edges and whole rows of garbage; the reports themselves tell real words from noise, with no dictionary to install |
| 2026-12-22 | Phone and app screen text (WhatsApp privacy and disappearing-message notices, "not a contact", spam warnings) is removed by a phrase list found from the most repeated 5-word phrases | These phrases appear in many reports and made fake families |
| 2026-12-22 | Redaction now also hides foreign and 3-3-4 phone numbers, part-masked numbers (XX1234, 4477XXXXXXXX8006) and @usernames, in both Python and JavaScript; the importer also hides 7 to 8 digit landline numbers | Real reports hold all of these. Landlines are hidden only in the importer, because in a pasted message a run that short can be an amount |
| 2026-12-22 | A message from an unknown app gets channel "message", and a change to or from it is not a channel change | Most screenshots do not show which app the message came in |
| 2026-12-22 | The cleaned real messages file is committed; the raw download is not | Anyone can rebuild the tree without the 83 MB download; the committed file holds no raw numbers or links |
| 2026-12-22 | The time-travel test says "not measured" for family accuracy when the data has no family labels | A count of 0 would read as a result |
| 2026-12-23 | Real messages get IDs from a hash of their cleaned template, not their row number | Labels are keyed by ID, so they must survive a rerun of the import. A cleaning change still changes IDs, and the import warns when labels stop matching |
| 2026-12-23 | Family labels live in `data/reddit/labels.csv` (id, family, date, text start), separate from the generated messages file | The import regenerates the messages file; labels written by hand must not be overwritten, and a CSV is easy to check in a spreadsheet |
| 2026-12-23 | A family label means one scam script (for example job task, SIM KYC, bank KYC), not a broad type; one-offs, noise and non-scams get no label | The engine builds lineages of one script. Unlabelled messages are left out of family scoring, so noise cannot count for or against the engine |
| 2026-12-23 | Add a family test: over all labelled message pairs, count same-label pairs the engine joins and joined pairs that share a label | The time-travel test only scores new versions the tree flags, which is a handful on real data; pair counts measure the families directly and show the trade-off engine v1 must improve |
