# QuietInvoice — submission pack (DRAFTS, nothing published yet)

Hackathon: BNB Chain Privacy Hackathon · AnomaPay track "Onchain Privacy
Made Easy" ($10,000) · Deadline **2027-01-15 23:59 UTC** (2027-01-16 07:59
Asia/Shanghai) · Judging ends 2027-01-22 23:59 UTC · Platform: HackQuest
https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon

Required four items: ① codebase link ② app website ③ X post introducing
the product ④ video pitch. Status of each is tracked at the bottom.

---

## 1. HackQuest fields (copy-ready)

**Project name:** QuietInvoice

**One-liner:** Private invoices for freelancers — a pre-flight
privacy-leak check, AnomaPay shielded settlement, and receipts you
disclose selectively.

**Description:**
Every freelancer paid onchain publishes their rate card to the world:
one address reveals every client, every amount, and the whole balance.
Privacy tools fail at the edges, not in the cryptography — people shield
the exact invoice amount, withdraw 20 minutes later to a public wallet,
reuse one address for every client, and paste their email into the memo.

QuietInvoice turns a payment request into a private invoice. Before
money moves, a deterministic 13-rule leak check flags amount, timing,
address, memo and disclosure leaks in plain language, each with a
concrete fix and a 0–100 hygiene score. Settlement is designed around
AnomaPay shielded transfers to a per-invoice Pay Address. After payment,
selective-disclosure receipts (paid-only / amount+date / full) let you
prove one payment to an accountant or auditor without exposing your
whole history — the receipt commits to the full invoice by SHA-256 and
verification rejects over-disclosure.

What is real today: the AnomaPay identity layer runs on the published
@anomaorg/anoma-app-sdk@2.0.1 — keyring generation, Pay Address
encode/validate/decode, tamper rejection (11/11 checks, `npm run
sdk-check`). Shielded settlement (mint/transfer/burn) needs Heliax-issued
backend/indexer credentials per the official docs, so it is shown as an
integration point and never faked — no simulated tx hashes. Honest
boundary, stated in the UI: pool entry/exit are publicly visible; this
is controlled disclosure, not anonymity.

**Track fit:** makes onchain privacy easier to use *and* understand —
the invoice is an entry point that needs no ZK knowledge, the
who-can-see-what matrix teaches the model in one table, and the leak
check turns abstract correlation risks into checkable items.

**Tech:** static HTML demo (no build) · Python engine + 15 unit tests ·
Node ≥22 + @anomaorg/anoma-app-sdk 2.0.1 · MIT.

**Links:** codebase [TODO public repo] · app [TODO deploy] ·
X post [TODO] · video [TODO]

---

## 2. X post draft (thread, EN — DO NOT POST until approved)

Verify official handles before tagging; do not tag unverified accounts.
Attach: demo GIF/video (leaky 0/100 → fixed 100/100) + visibility matrix.

**Post 1 (hook):**
Every freelancer paid onchain publishes their rate card to the world.

One address = every client, every amount, your whole balance.

We built QuietInvoice: private invoices with a privacy-leak check
before money moves. 🧵

**Post 2 (the leaks):**
Shielded payments still leak at the edges:
• shielding the exact invoice amount
• withdrawing 20 min later to a public wallet
• one address reused for every client
• your email sitting in the memo

QuietInvoice flags all of it — 13 rules, plain language, a fix for each.

**Post 3 (receipts):**
Paid? Prove it without exposing everything.

Receipts disclose selectively: paid-only, amount+date, or full invoice —
committed by hash, verifiable, over-disclosure rejected.

Your accountant sees one payment. Not your whole history.

**Post 4 (honest scope + CTA):**
Built on AnomaPay for the BNB Chain Privacy Hackathon.

Real today: SDK keyring + Pay Address (validate/decode/tamper-reject).
Settlement plugs into mint→transfer→burn once backend credentials land.
Pool entry/exit stay visible — controlled disclosure, not anonymity.

Try the demo: [link] · Code: [link]

---

## 3. Video pitch script (90–120s, recorded — not a live meeting)

Format: screen recording + voiceover (or captions), 16:9, readable UI,
no real wallet/balance/keys on screen. End card: app + repo links.

| Time | Visual | Voiceover |
|---|---|---|
| 0–15s | Public explorer-style view: one address, client list, amounts (mock data, labelled) | "If you get paid onchain, anyone with your address sees every client, every amount, your whole balance. Your rate card is public." |
| 15–35s | QuietInvoice, leaky preset: score 0/100, reds appear | "Shielding alone doesn't fix it. Exact amounts, fast withdrawals, reused addresses, emails in memos — QuietInvoice checks 13 leak patterns before money moves." |
| 35–55s | Click "fixes applied": score 100/100 | "Same invoice, fixes applied: fresh Pay Address, non-exact amounts, delayed batched withdrawal. One hundred out of one hundred." |
| 55–75s | Who-can-see-what matrix; Pay Address checker, break a character → refused | "This table is the model: payer sees the invoice, public sees nothing, auditor sees only what you disclose. Pay Addresses are real AnomaPay SDK — tampered ones are rejected." |
| 75–95s | Receipt levels switching; download JSON | "After payment, disclose selectively: paid-only, amount and date, or full. Prove one payment without exposing your history." |
| 95–110s | End card: name, links, honest-boundary line | "QuietInvoice — controlled disclosure, not anonymity. Built on AnomaPay for the BNB Chain Privacy Hackathon. Demo and code below." |

Recording checklist: demo data only · captions burned in · check audio
levels · first 3 seconds must show the hook (public rate card) ·
export ≤ 2 min.

---

## 4. Remaining before submission (owner: main agent / user approval)

- [ ] Public codebase repo (push this folder; .gitignore already set)
- [ ] Deploy `index.html` as the app website (static host)
- [ ] Apply for Heliax backend/indexer credentials (Anoma Discord) —
      if granted, wire mint/transfer/burn and re-record demo
- [ ] Record video pitch from script above
- [ ] Publish X thread (user online + explicit approval; verify handles)
- [ ] HackQuest registration + submit four links (≥48h before deadline)
- [ ] Confirm prize currency/split + any payout KYC on the track page
      before counting the $10k (not publicly confirmed as of 2026-12-23)
