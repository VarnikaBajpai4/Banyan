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
    families --> cats[Categories: family to category map, hand-written advice]
    cats --> clf[Category classifier]
    cats --> index
    clf --> index
    trees --> labels[Local LLM: plain-word labels, cached]
    labels --> index[Static index files]
    families --> eval[Time-travel test]
  end
  subgraph Phone["In the browser, on the phone"]
    paste([Paste or screenshot]) --> ocr[OCR]
    ocr --> match[Match against index]
    paste --> match
    match --> result[Category and its advice, then verdict, tree, tricks, next step]
  end
  index --> match
  result -. opt-in cleaned template .-> worker[Free serverless endpoint + DB]
  worker --> raw
```

## Parts

| Part | What it does | Status |
|---|---|---|
| Data | Collect, clean, template and date scam messages, plus normal messages for false alarms | building: 5,509 normal messages (UCI and Indian sets, not in git); 49 invented example messages in `data/example/`; 331 real Indian messages from the Reddit dataset in `data/reddit/`, 142 with checked family labels; Hindi data todo |
| Engine | Versions, families, trees, typed changes, stages, tricks, verdict | building: v1 families (words or TF-IDF letter groups) and the naive Bayes verdict done; stages, calibrated matching and multilingual families todo |
| Categories | 10 general scam types above the families, each with "how to spot it" and "what to do" in English and Hindi; every family label maps to one; a classifier picks a category for any message | done for the example data; advice wording and the score bar still need the owner and normal messages: the 10 categories with English and Hindi advice (`data/categories.json`, owner to check the wording), the classifier and its test are done, the index carries each category's advice and the classifier, and the website's checking returns a category (same as Python on all 331 real messages); the result page now leads with the category and its advice (owner approved the mockup). The result-page layout changes only after the owner approves it |
| Labels | Plain-word change labels and trick text (EN, HI) | building: rule-based labels in v0; local LLM polish later |
| Time-travel test | Proves new-variant recall against blocklist and plain classifier | building: runs against the blocklist and the plain naive Bayes filter (now also the verdict), with false alarms counted on 5,509 normal messages |
| Website | Paste or screenshot, result page, cute tree, "How we know", Hindi | building: runs on the real data (paste, screenshot or Android share menu, verdict, category advice, focused tree, how we know, English and Hindi) |
| Growth | Opt-in "add to the tree", share cards, family pages, scam weather, PWA share target | building: PWA share target done; the rest todo |

Status is todo, building or done. Update the table and the diagram when a part changes.

### Three levels

1. **Category** (top, about 8 to 10, written once by hand): the general type of scam and plain advice that holds for every scam of that type, such as "never share an OTP".
2. **Family** (middle): one scam script. Each family label maps to exactly one category.
3. **Lineage** (bottom): the real dated versions and their tree, built by the engine. This stays the ML part.

The result page leads with the category and its advice, then shows the family tree as proof. A category classifier can still give the right advice when no family matches, which matters while family matching on real data is weak.

The 10 categories, confirmed by the owner, and the family labels under them:

| Category | Family labels |
|---|---|
| Account blocking or KYC | bank_kyc, sim_kyc, electricity, metamask_kyc |
| Fake job tasks | job_task |
| Parcel or address | parcel_address |
| Lottery or prize | kbc_lottery, charity_lottery |
| Fake money credited | fake_credit, null_bonus, reward_points |
| Investment groups | investment_group |
| Romance or wrong number | wrong_number, celebrity_romance |
| Sextortion or threats | sextortion |
| Impersonation | forgot_wallet (someone poses as a friend or relative and asks for money) |
| Fake deals | cheap_gift_card (goods or gift cards offered far below their price) |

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
| 2026-12-22 | Matching uses character 3-gram Jaccard; "match" at ≥ 0.35 (now 0.25, see below), "very likely" at ≥ 0.6 | Portable to JavaScript; thresholds from the example data. They become calibrated confidence once the classifier exists |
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
| 2026-12-23 | Engine v1 families: a pair of versions is close if content-word Jaccard ≥ 0.18 or TF-IDF cosine over letter groups ≥ 0.16; families are chains of close pairs (replaces the word-only rule) | On the real labels, v1 joins 893 of 2,176 same-label pairs against 240 for v0, with 51 wrong joins against 21, nearly all between the KYC families. TF-IDF alone split the 20-version example set into 7 families, because weights from 20 messages are unstable; the word rule keeps that set right, so a pair needs only one of the two |
| 2026-12-23 | Letter groups are 4-character pieces of the content words joined in message order; numbers, placeholders and stop words are left out | Compared on the labels: 4 beat 3 (everything chained together) and 5 (too strict); pieces taken across words beat pieces inside each word (896 joined with 375 wrong); plain TF-IDF on whole words joined fewer pairs |
| 2026-12-23 | Chains (single link) stay, without average link or a mutual-nearest-neighbour rule | Average link and mutual neighbours cut wrong joins but also cut most right ones (under 360 joined). Chains have a cliff: at 0.14 the real data collapses into giant families, so 0.16 is close to the edge and must be rechecked as data grows |
| 2026-12-23 | Matching is unchanged in v1 (character 3-gram Jaccard, bar 0.35), so the website code does not change | TF-IDF matching did not beat it on the time-travel test. A lower bar (0.25) finds far more right families, but without normal messages there is no way to count the false alarms it would cause |

| 2026-12-23 | Add a category level above families: 10 hand-written scam types with English and Hindi advice, each family mapped to one, and a classifier that picks a category for any message; the result page leads with the category and its advice, then the tree as proof | The owner expected a "parent" to mean a general scam type with plain advice, which the lineage tree does not give. A category classifier can give the right advice even when no family matches. The lineage tree stays the ML centre. Layout changes wait for the owner's approval |
| 2026-12-23 | Add Impersonation (forgot_wallet) and Fake deals (cheap_gift_card) as categories 9 and 10 | The owner chose new categories over folding them in: a "friend" asking for money and a too-cheap offer each need their own advice |
| 2026-12-23 | Categories, their family labels and their English and Hindi advice live in one hand-written file, `data/categories.json`; the engine refuses a family listed under two categories | One source for the engine (training labels) and the website (advice); a family under two categories would make labels ambiguous |
| 2026-12-23 | Category classifier: nearest centroid over TF-IDF letter groups (each category's centroid is the normalised sum of its messages' vectors) | Compared on the real labels: centroid on letter groups 122 of 133 right leaving one out, 21 of 29 on the time split; centroid on words was close (121, 22); naive Bayes ignored the small categories (sextortion, impersonation, investment 0 right); nearest neighbour was similar but keeps every message. Letter groups share code with families and survive misspelling |
| 2026-12-23 | Add a category test to `banyan eval`: train and build before the cutoff, then count right categories, right families, and right categories where the family was wrong | It measures the claim behind categories. Real data, cutoff 2025-01-01: right category 21 of 29, right family 2 of 29, 19 rescued |
| 2026-12-23 | In the index, a version's category comes only from its hand label; the classifier is not run over unlabelled versions | The classifier always picks some category, so it placed noise and non-scam rows too and made dates wrong (fake deals "since 2020"). It needs a "no category" bar, which needs normal messages to set |
| 2026-12-23 | Checking a message (Python and JavaScript) also returns the closest category and its score; the index carries the classifier (IDF table and one centroid per category) | The page can then give category advice even when no family matches. The parity test now compares the category too; a one-off run on all 331 real messages gave the same category for every one, with score differences under 1e-14 |
| 2026-12-23 | The page shows a category only above a score bar; the mockup uses 0.1 as a placeholder | The classifier always picks some category. On example data a lottery message scored 0.04 for "job task", because the example set only teaches 2 categories. The real bar comes after normal messages are added |
| 2026-12-23 | Digits in letter groups are found with a regex (`\d`, Unicode Nd) instead of `str.isdigit` | JavaScript's `\p{Nd}` matches exactly the same characters, so the two ports agree |
| 2026-12-23 | The result card leads with the category: verdict as a small kicker, category name, "first seen" and report count, how to spot it, what to do, then the three warning chips and 1930. The tree is titled "The proof: its family tree" with the family line above it. With no family but a category, the card says the message looks most like that type. With neither, the plain "not sure" card stays | Owner approved the mockup. Advice the person can act on comes first; the tree backs it up |
| 2026-12-23 | The lower "What to do" list becomes "After that" with only the two points the card does not cover (block and report, warn your family) | Its first two points repeated the card's chips and the 1930 line |
| 2026-12-23 | Normal messages for false alarms: the "ham" rows of the UCI SMS Spam Collection (CC BY 4.0) and the Indian Telecom SMS Spam Collection (MIT), redacted, 5,509 distinct; kept out of git | They are private chats with names, so the repo holds only the import code. Gap: neither set has real bank alerts or OTP messages, the normal messages most like scams |
| 2026-12-23 | From the Indian set, "ham" rows with stock or market words are dropped, and double-decoded text is repaired | About 300 of its 1,522 "ham" rows are stock-tip group chatter (a scam type) or market news; 172 rows were garbled by a double encoding |
| 2026-12-23 | Bars set by one rule: the lowest bar that flags at most 1 in 1,000 normal messages. Match bar 0.25 (was 0.35); scam-type bar 0.2 (was the 0.1 placeholder), now in the engine and the JavaScript port | Real data, cutoff 2025-01-01, 5,134 scorable normal messages: match 0.25 flags 2 normal and 18 of 111 later scams (0.35: 0 and 3); scam type 0.2 is given to 2 normal and 14 of 29 labelled scams (0.1: 211 normal). The bars were picked on the same messages they are scored on |
| 2026-12-23 | Plain-classifier baseline: multinomial naive Bayes over content words, equal priors, trained on scams before the cutoff and half of the normal messages, tested on the other half | The design's second baseline. Result: at its plain decision bar it flags 92 of 111 later scams and 185 of 2,727 normal; held to the tree's 1 false alarm it still flags 79 scams against the tree's 18. For "is this a scam?", a plain classifier beats the tree. The tree's value is the explanation (family, changes, advice). Caveat: the normal set is mostly UK and Singapore chat, easy to tell apart from Indian scams |
| 2026-12-23 | The verdict now comes from the plain scam filter or the tree: a message is "likely a scam" if its word score passes the filter's bar or it matches a family; "very likely" if either passes its higher bar. The tree and the categories explain the result. This replaces the design goal "the time-travel test beats both baselines" with: the filter detects, the tree explains and catches reworded versions | Owner decision. On real data (cutoff 2025-01-01, held-out quarter of normal messages) the filter flags 82 of 111 later scams and 2 of 1,352 normal; the tree flags 18 and 0 |
| 2026-12-23 | The filter ships as `data/verdict_model.json` in git: one log-odds weight per word, only words seen at least twice, rounded to 4 places, plus the weight for unseen words and two bars | The normal messages are private and stay out of git; a word table cannot be read back into a message, and dropping words seen once drops one-off names |
| 2026-12-23 | Filter bars from normal messages it never trained on: normal messages split into fixed quarters by hash; the shipped model's bars come from quarters 2 and 3 scored by a model trained on 0 and 1. "Likely" lets through at most 1 in 1,000 normal messages, "very likely" none. The eval trains on 0 and 1, sets bars on 2 and tests on 3 | Bars set and tested on the same messages would be too kind |
| 2026-12-23 | The labels compare raw scores with the bars; shown numbers round halves up in both ports; scores the website must reproduce are added left to right in a fixed order (sorted words, Python without `sum`, cosine without swapping its arguments) | Python 3.12's `sum` compensates float rounding and JavaScript does not, and `round` rounds halves to even. After the fix, Python and JavaScript agree on label, word score and category for all 1,831 messages tried (331 scams, 1,500 normal) |
| 2026-12-23 | "How we know" gets a step "We read its words", and wide screens keep all steps on one row | The page must explain the new verdict; with 5 steps a 4-column grid left one alone on a row |
| 2026-12-23 | The live site is built from the real data (`data/reddit/`); the example data stays for the tests | Owner decision. The site now shows real families, all 10 categories and the real banner ("331 real scam messages shared on Reddit, 2020 to 2025") |
| 2026-12-23 | Each family in the index carries its most common hand label; the site names families from a table keyed by label (18 labels, English and Hindi) and calls an unlabelled family "unnamed" | The root version is often unlabelled in real data; the old fallback, the first words of the root, showed screenshot noise |
| 2026-12-23 | The grove plants the 4 biggest named families, each drawn as a preview of its 7 most reported versions and their ancestors | Six full real trees (up to 39 versions, 13 side by side) became thin smudges with overlapping signs |
| 2026-12-23 | A result draws the user's line and the family's 10 most reported versions (with ancestors), with a "Show all" button; a version with no recorded change is "A later version" with "only small changes in wording" | The 39-version job tree drew as a strip at the bottom of the stage; every unchanged version was wrongly called "Started here" |
| 2026-12-23 | The category model stores only letter groups found in at least 4 labelled messages, rounded to 4 places, and the index is written without spaces | The category model was 603 KB of a 1.3 MB index. Dropped groups count as unseen, so on the real data the category test (21 of 29) and the false alarms did not change. The index is now 618 KB, 168 KB gzipped |
| 2026-12-23 | Example buttons use real messages from the three biggest families (bank KYC, job, parcel), with screenshot noise trimmed and a sample link where the link was hidden | Each lands in its family with the right category |
| 2026-12-23 | Screenshots are read on the phone with Tesseract.js 7.0.0 (English and Hindi, `4.0.0_best_int` data), loaded from jsDelivr only when someone first adds a screenshot; a screenshot can be picked, pasted or dropped, and its text is checked like pasted text | Free and on the phone, so the picture is never uploaded. Lazy loading keeps the normal page light: the first screenshot downloads about 5.8 MB (engine 1.5 MB, English 2.9 MB, Hindi 1.4 MB), then the browser caches it. Checked end to end with an English SMS screenshot (read exactly, matched the Bank KYC family) and a pasted Hindi WhatsApp screenshot (read exactly, "very likely a scam" from its words) |
| 2026-12-23 | The Tesseract.js version is pinned (`@7.0.0`) | A floating version could change behaviour, or be swapped, without a change in this repo. The page loads that code from a third party, so the pin is the guard |
| 2026-12-23 | Android share menu: a web app manifest with a `share_target` (POST, multipart, fields title, text, url and an image file) and a service worker that catches the POST to `./share`, keeps the text or picture in Cache Storage, and answers with a 303 redirect to `./?shared=1`; the page reads the share, deletes it, and checks it (pictures through the screenshot reader) | Files can only be shared by POST, and GitHub Pages cannot take a POST, so the service worker answers it on the phone; nothing is uploaded. Tested in the browser with a shared WhatsApp-style text and a shared screenshot: both matched their families, and the stored share was gone afterwards. The share menu shows Banyan once the site is added to the home screen |
| 2026-12-23 | The service worker does nothing else: no offline cache of the page or data | Caching the index would serve stale data after each deploy; one job is easier to trust and to explain |
| 2026-12-23 | Home-screen icons: the tree on the sky colour at 62% size, 192 and 512 px PNG, marked "any maskable" | Android crops icons to shapes; the padding keeps the tree inside the safe zone |
| 2026-12-23 | Second full pass over all 331 real messages: remove the label of one victim's warning post (it describes sextortion but is not a scam message); add 8 investment scams to investment_group (trading platforms, 1-hour returns, crypto arbitrage, mining rental, a fake investment agreement, a fake news advert), one cash-rewards message to reward_points and one review task job to job_task | Labels drive the category classifier and the family test. Investment had 2 examples. After the pass: category test 24 of 33 (was 21 of 29), 11 right where the tree missed; family test 934 of 2,282 same-label pairs joined, 63 wrong joins |
| 2026-12-23 | Advice fixes: account blocking now says real companies never ask for KYC, PAN or a bill through a link or a personal number (not "never by SMS", which is false); fake money adds that receiving money never needs a UPI PIN; investment says to check SEBI registration before investing; the Hindi name for impersonation becomes "जान-पहचान वाला बनकर" | Advice must be true in every case and name the most common trap |
