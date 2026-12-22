# Banyan: design

Date: 2026-12-22. Status: draft for approval.

## 1. Intent

Banyan is a free website for anyone in India who gets a suspicious SMS, WhatsApp or Telegram message. You paste the message or upload a screenshot. Banyan says whether it is a scam, shows which scam family it belongs to, and draws that family as a simple tree: from the first version ever seen, through each change the scammers made, to the message you got. It then tells you what the scammers will do next if you reply, and what to do now.

Other checkers give a yes or no. Banyan tracks scam lineage, so it can:

- recognise a version nobody has seen before by its family,
- explain what changed, in plain words,
- predict the next step of the scam from how the family usually ends,
- show which versions are spreading now.

Why it is being built: to genuinely help people avoid scams, and to be the owner's main ML project for an MS in CS application (Georgia Tech first, Fall 2028 intake). The impressive part must be the model and the tree. The interface must stay simple, cute and easy for anyone, from a teenager to a grandparent.

## 2. Goals

1. A person can check a message in under 30 seconds on a low-end Android phone and understand the result without help.
2. The result shows: the verdict with an honest confidence, the family tree with the person's version highlighted, what changed, the tricks in their message, what happens next if they reply, and what to do.
3. A "How we know" screen shows the model's decision in 4 plain steps (see section 6.4).
4. A time-travel test proves that the family tree recognises new variants better than simple baselines. Its result is the project's headline number.
5. People can share a warning card to family WhatsApp groups.
6. Family pages and a "scam weather" page that journalists and researchers can link to.
7. English and Hindi interface.

## 3. Non-goals (for the first version)

- A WhatsApp or Telegram bot. It comes later, on the same engine.
- The "vaccine" (predicting future mutations). It comes after the time-travel test works.
- Phone calls, emails, fake websites and fake apps. Messages only.
- Languages other than English and Hindi in the interface. Messages in other Indian languages can still be checked, with lower confidence.
- User accounts or logins.

## 4. Anti-goals (failure even if it works)

- Saying a message is "safe" or "100%" anything.
- Storing a raw message, a phone number, a name or an account number on any server.
- Spending any money. Every part must run on free tools and free tiers.
- Looking like, or using the logo or name of, a government body, bank, India Post or any real organisation.
- Invented facts presented as real. Example data is always labelled as an example.
- A pretty interface hiding a thin model. If the tree is not real ML, the project has failed its purpose.

## 5. Constraints

- **Budget: ₹0.** No paid APIs, no paid hosting, no paid models.
- **Privacy:** India's DPDP Act 2023 applies. Messages are checked on the person's own phone (see section 7). Only cleaned templates, with personal details removed, ever leave the phone, and only if the person agrees.
- **Devices:** phone first, low-end Android, slow networks. Desktop also works.
- **Languages:** English, Hindi (Devanagari) and Hinglish (Hindi in Latin letters) messages must all work.
- **Channels:** SMS, WhatsApp and Telegram text messages, pasted or as screenshots.
- **Repository:** public on GitHub under the owner's account, with nothing in it that shows AI use (no AI attribution in commits, files or docs).

## 6. How it works: the engine

### 6.1 Approaches considered

| Approach | Trade-off | Verdict |
|---|---|---|
| A. Classic ML pipeline only | Explainable, cheap, research-grade; labels and explanations sound stiff | Not chosen alone |
| B. LLM does most of it | Fast demo, natural text; makes up parents and changes, costs money, weak as ML evidence | Rejected |
| C. Hybrid | Classic pipeline builds the real structure; a local LLM only writes plain-word labels and trick explanations, once per version, cached | **Chosen** |

C was chosen because the tree and the time-travel test must be real, testable ML, and the budget is ₹0. The LLM runs on the owner's Mac, offline, in batch. It never runs when a user checks a message.

### 6.2 Data

1. **Sources:** public scam and spam message datasets (Kaggle, research datasets), scam messages people post publicly with dates (for example on Reddit), public advisories that quote scam text, and messages the owner, friends and family forward. Check each source's licence and terms before use, and record it.
2. **Every message needs a date.** Trees and the time-travel test depend on when each version was first seen. Undated messages can train the classifier but cannot place versions in a tree.
3. **Cleaning:** remove names, phone numbers, account numbers, UPI IDs and links' unique parts; keep the link's type (shortener, look-alike domain, `t.me`, `wa.me`).
4. **Templates:** replace variable parts with typed placeholders: `[amount]`, `[link:shortener]`, `[number]`, `[name]`, `[date]`, `[brand]`.

Getting enough dated data is the biggest risk (section 11). Data collection is the first milestone.

### 6.3 Pipeline

```mermaid
flowchart LR
  A[Raw messages + dates] --> B[Clean and template]
  B --> C[Versions: near-identical templates]
  C --> D[Families: clusters of versions]
  D --> E[Tree per family: parent = earlier, closest version]
  E --> F[Typed changes between parent and child]
  F --> G[Local LLM: plain-word labels and tricks, cached]
  G --> H[Static index files for the website]
  D --> I[Time-travel test]
```

1. **Versions:** group near-identical templates (for example MinHash or character n-gram similarity above a threshold). One version = one fruit on the tree.
2. **Families:** cluster versions by meaning, using a multilingual text model run offline on the Mac, so English, Hindi and Hinglish versions of one scam can join one family.
3. **Trees:** inside each family, each version's parent is the earlier version it is closest to (a time-respecting minimum spanning tree). The first version is the trunk. Edge weight = edit distance between templates. This rule is simple, explainable and testable.
4. **Typed changes:** compare each version with its parent and label the change with a fixed set of types: brand swap, language or script change, channel change, new link type, new amount or fee, new deadline or threat, new step (for example "join our Telegram group"), added document. Rules do the typing; the LLM only phrases it ("became PAN card").
5. **Stages:** each family has a short stage script (hook, trust, trap, loss, or fewer for one-step scams), drafted by the local LLM and checked by the owner. Each version is tagged with its stage. This powers "what happens next if you reply".
6. **Tricks:** a fixed list (rush, tiny fee, fake person, fake document, fake link, fear of blocking, too-good money, secrecy). Rules and the LLM tag each version; the owner checks the families that matter most.
7. **Status and trend:** a version is "spreading" if its reports grew recently, and "stopped" if none arrived for a set period. Exact thresholds are left to the builder.
8. **Verdict and confidence:** a message is a scam match when its similarity to a known version passes a threshold. A light classifier (for example logistic regression on character n-grams) handles messages that match no family. Confidence is calibrated on held-out data, so "92% sure" means something.

### 6.4 "How we know" (shown to users)

1. We hide the parts that change (the template, with placeholders shown).
2. We find its closest relatives (top matches with percentages, including one from another family for contrast).
3. We spot what changed from its parent (typed changes as chips).
4. We grow it onto the tree (its place, as a new branch if nothing matches closely).

Every number on this screen comes from the real pipeline.

### 6.5 Time-travel test (the proof)

- Split by date: build families and trees from messages before a cut-off date, then test on versions first seen after it.
- Measure how often each method puts a new version in the correct family, and how often it flags it as a scam at all.
- Baselines: exact blocklist matching, and a plain text classifier with no families.
- Report the result in the README and the paper. The number must come from real data, never examples.

## 7. How it works: the website

### 7.1 Architecture (₹0)

- **Static website** on Cloudflare Pages (the owner already deploys there). No server runs the check.
- **Checking happens on the phone:** the website downloads a compact index of templates and versions, then matches the message in the browser. Screenshots are read in the browser with an OCR library that supports Hindi. The message never leaves the phone. This is both the free option and the strongest privacy promise: "Your message never leaves your phone."
- **Offline engine:** the Python pipeline runs on the owner's Mac or in free GitHub Actions, rebuilds the index, and publishes it with the site.
- **Optional "add to the tree":** after a check, the person may choose to send the cleaned template (never the raw message) to grow the tree. This uses a free serverless endpoint and database (for example Cloudflare Workers with D1). Check current free-tier limits before building.
- **Installable app (PWA):** so on Android it appears in the Share menu. Long-press a message, tap Share, pick Banyan.

The exact frontend framework is left to the builder; keep it light so it loads fast on slow networks.

### 7.2 Pages

1. **Home:** a paste box, a screenshot button, the scam weather below it.
2. **Result:** verdict pill, the cute tree with "You got this one", your message with changed words in orange, "See the 3 tricks and what to do", "What happens next if you reply", "How we know", share card.
3. **Family page:** the full tree, every version's message, stages, tricks, trend. Linkable.
4. **Scam weather:** families and versions spreading now.
5. **About and privacy:** how it works, what is stored (only opt-in cleaned templates), example data labels.

### 7.3 Look

The approved direction is the cute sticker tree from the design mockup (kept locally, not in git): soft colors, chunky dark outlines, rounded type. The trunk is the first version. Each fruit is a version with an icon for who the scam pretends to be. Short branch tags say what changed. Bigger leaf clusters mean more reports. Stopped branches are grey and bare. Your fruit glows. The interface stays simple; the model is the star.

The final visual system is designed at build time, starting from this direction. `PRODUCT.md` holds the product facts for it.

### 7.4 What to do (fixed content, both languages)

- Do not click the link, do not reply, do not pay.
- If money was lost, call **1930** at once, or report at **cybercrime.gov.in**.
- Block and report the sender in the app.
- Warn your family with the share card.

## 8. Content model

The example tree (part-time job / task scam, 9 versions across SMS, WhatsApp and Telegram) agreed on 2026-12-22 is the reference. Each version holds:

| Field | Example |
|---|---|
| Version ID, parent ID | v7, parent v6 |
| Family ID | part-time-job-task |
| First seen, last seen | Nov 2026, today |
| Channel, language | WhatsApp, Hinglish |
| Template | "…har review ka [amount]… [link]" |
| Sample message (cleaned) | for display |
| Typed changes from parent | language: English to Hinglish; added: fake document |
| Plain-word change label (EN, HI) | "switched to Hinglish, added a fake company letter" |
| Tricks | fake person, fake document, small numbers |
| Stage | hook (1 of 4) |
| Reports, trend | 240, +180% this week |
| Status | spreading or stopped |
| Related families | fake investment (via v3) |

Each family holds: name and one-line summary (EN, HI), channels, stage script, total reports, versions.

## 9. Success

- Time-travel test beats both baselines on new-variant family recall.
- A test with real people (family, friends, at least one older adult): they check a real scam message and can explain the result back without help.
- Share cards get shared; at least one outside link to a family page.
- A public repo, a clear README with the headline number, and later a paper.

## 10. Milestones

1. Data: collect, clean and date messages; pick 5 to 10 families to cover well.
2. Engine: versions, families, trees, typed changes, stages, tricks, verdict.
3. Time-travel test and baselines.
4. Website: check flow, result page, tree, "How we know", Hindi.
5. Launch: share cards, family pages, scam weather, PWA share target, opt-in "add to the tree".
6. Later: vaccine, WhatsApp bot, paper.

## 11. Risks

- **Too little dated data.** Mitigation: start collecting now from many sources; narrow to the families with the best data; say honestly in the README what the data covers.
- **Wrong verdicts.** Mitigation: calibrated confidence, never "safe", clear "we are not sure" state.
- **Index too big for slow phones.** Mitigation: compact templates only; load per family if needed.
- **Scraping terms.** Mitigation: check each source's terms; prefer datasets and opt-in forwards.
- **Competitors improve.** The lineage tree, next-step prediction and time-travel proof are the edge.

## 12. Left to the builder

- Exact similarity methods, thresholds and the multilingual model, chosen after checking current library docs.
- Frontend framework and OCR library.
- Index file format and size budget.
- Trend and "stopped" thresholds.
- Folder layout of the repository.

## 13. Settled on 2026-12-22

- Name: Banyan. The banyan tree drops new roots from its branches and grows new trunks, the way scams spawn new versions.
- Folder: `~/Desktop/Projects/Banyan`, its own GitHub repository.
- Who builds: the owner reviews all code and must be able to explain every part.
