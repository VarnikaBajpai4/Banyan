# Product

## Platform

web

## Stack

delegated: a phone-first website (installable as a PWA so it can appear in Android's Share menu) on top of a Python engine that matches messages to scam families. The exact frontend framework is decided in the build plan.

## Users

Everyone in India who receives a suspicious SMS or WhatsApp message: teenagers, working adults and older parents alike. They arrive with one message on their phone and one question: "Is this a scam, and what do I do?" Many are not tech-savvy, and many read Hindi more easily than English.

Secondary readers: journalists, researchers and bank fraud teams who browse scam family pages, and reviewers (Georgia Tech admissions, recruiters) who judge the project.

## Product Purpose

Banyan checks a pasted message or screenshot, gives a verdict, and shows where the scam came from: its family, the first version ever seen, and each change the scammers made on the way to the message the person received. It explains the tricks in plain words and tells the person what to do.

Success: people avoid the scam (they do not click or pay), people share warning cards with family groups, experts cite the family pages, and the project stands as a strong portfolio piece.

## Positioning

Other scam checkers (ScamShield, ScamShield AI, Ruk bhAI, Bitdefender Scamio, WhatsApp Scam Alert) give a yes or no verdict. Banyan tracks scam lineage: families, versions and mutations, so it can recognise a never-seen variant by its family, explain what changed, and warn early when a new branch starts spreading.

## Operating Context

Used on a phone, usually right after a message arrives, often in a hurry or a little scared. Input comes from WhatsApp or SMS by copy-paste, screenshot upload or Android's Share menu. Results get shared back into family WhatsApp groups.

## Capabilities and Constraints

- Inputs: pasted text, screenshot (OCR, including Hindi), Android share target.
- Output: verdict with confidence, scam family and version, the family story from first version to the user's message, the tricks in the user's message, and what to do (do not click, do not pay, report to 1930 or cybercrime.gov.in, warn family).
- Personal data (names, numbers, account details) is removed before anything is stored. India's DPDP Act 2023 applies.
- The site never says a message is 100% safe.
- Budget is ₹0: free tools and free tiers only. Messages are checked in the browser, on the person's own phone.
- Languages at launch: English and Hindi interface. Messages in other Indian languages can still be checked.
- Undecided: the full family-tree browsing view for experts (metro map style was liked) and the WhatsApp bot, which comes later.

## Brand Commitments

Name: Banyan. The banyan tree drops new roots from its branches and grows new trunks, the way scams spawn new versions. One-line pitch: "We track scams like viruses, so we can catch the next variant before it reaches your phone."

## Evidence on Hand

No real data yet. All scam messages, counts and dates in mockups are synthetic and must be labelled as examples. Public scam SMS datasets will seed the first version.

## Product Principles

- Plain words first: a 65-year-old must understand every screen without help.
- Show the real message, never an abstraction of it, so people recognise what they received.
- Every visual element carries information; nothing is decoration.
- Honest confidence: say how sure the verdict is, and never claim certainty.
- Make warning others the easiest next step.

## Accessibility & Inclusion

Large readable text, high contrast, Hindi script support, works on low-end Android phones and slow networks.
