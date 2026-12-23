# QuietInvoice — private invoices for freelancers

> Every freelancer paid onchain publishes their rate card to the world.
> One address reveals every client, every amount, and the whole balance.
> QuietInvoice turns a payment request into a **private invoice**:
> a pre-flight privacy-leak check, shielded settlement via **AnomaPay**,
> and receipts you disclose selectively — prove one payment without
> exposing your whole history.

Built for the **BNB Chain Privacy Hackathon**, AnomaPay track
"Onchain Privacy Made Easy" ($10,000). Submission deadline
**15 January 2027, 23:59 UTC** on HackQuest.

## The problem in 30 seconds

Privacy tools fail freelancers at the edges, not in the cryptography.
People shield the exact invoice amount, withdraw it 20 minutes later to
their public wallet, reuse one address for every client, and paste their
email into the memo — then wonder why the payment was traceable.
QuietInvoice makes those leaks visible *before* money moves, in plain
language, with a concrete fix for each one.

## Demo flow (2 minutes)

1. Open `index.html` (static, no build, no keys). It loads with the
   **leaky invoice** preset: score **0/100**, 3 reds + 5 yellows.
2. Click **"Preset: fixes applied"** — same $750 invoice, fresh Pay
   Address, non-exact shield/withdraw amounts, 48h delay, batched
   withdrawal, narrower receipt. Score **100/100**.
3. Switch receipt disclosure between *paid only / amount+date / full*
   and download the receipt as JSON or Markdown. Notice what each
   level reveals — and what it provably does not.
4. Paste a Pay Address into the format checker; break one character
   and watch it refuse. (Real CRC32 validation: `npm run sdk-check`.)
5. Read the **who-can-see-what** matrix. That table is the product:
   controlled disclosure, not anonymity.

CLI version of the same flow: `python3 demo.py` (three scenarios,
leak check → fixes → three receipt levels, all verified).

## What's inside

| File | What it is |
|---|---|
| `index.html` | Self-contained demo app (invoice builder, leak check, visibility matrix, Pay Address pre-check, receipt export) |
| `privacy_check.py` | The engine: 13 deterministic leak rules, 0–100 hygiene score, selective-disclosure receipts (create / verify / export JSON·Markdown·text) |
| `demo.py` | 60-second CLI walkthrough, three scenarios |
| `sdk-check.mjs` | **Real** AnomaPay SDK integration, credential-free layer (see below) |
| `test_privacy_check.py` | 15 unit tests: every rule fires independently, receipt tamper/over-disclosure rejected, salted commitments |
| `SUBMISSION.md` | HackQuest fields, X post draft, video pitch script (drafts — not yet published) |

## Run it

```bash
# Demo app: just open index.html, or
python3 -m http.server 8000        # then http://localhost:8000

# Engine + tests (Python 3.10+, no dependencies)
python3 demo.py
python3 -m unittest -v             # 15 tests

# Real AnomaPay SDK check (Node >= 22)
npm install
npm run sdk-check                  # 11 checks against @anomaorg/anoma-app-sdk@2.0.1
```

## The privacy-leak check (13 rules)

Red — identity-linking leaks: publicly linked receiving address ·
Pay Address reused across clients · shield amount exactly equals
invoice amount · payer shields the exact amount right before paying ·
memo contains email/handle/phone · withdraw within 15 minutes.

Yellow — correlation risks: withdraw within 2h · withdraw amount
exactly equals invoice amount · withdraw to public wallet ·
distinctive odd-cent amount fingerprint · public/indexable invoice
link · single unbatched withdrawal · payment timed exactly at the due
moment · full receipt disclosure.

Every finding ships with a one-sentence fix. The engine is
deterministic and offline: no keys, no chain calls, and it never
invents pool-size or anonymity-set numbers it cannot know.

## Selective-disclosure receipts

A receipt commits to the full invoice with SHA-256 (optionally salted,
so knowing the likely amount doesn't let anyone brute-force it) and
discloses only what its level allows:

- **paid_only** — proves payment happened; no amount, no payer.
- **amount_date** — for bookkeeping; still no payer or memo.
- **full** — the whole invoice, for the accountant who needs it.

`verify_receipt()` rejects receipts that disclose fields beyond their
level or lie about disclosed values. Export as JSON, Markdown or text.

## AnomaPay integration — what is real, what is gated

**Real today, no credentials needed** (verified 2026-12-23 against the
published `@anomaorg/anoma-app-sdk@2.0.1`, `npm run sdk-check`, 11/11):

- `initSdk()` WASM initialisation
- `createUserKeyring()` — four-keypair identity
- `getPayAddressFromKeyring()` / `encodePayAddress()` — Pay Address
  (184 chars, 135 bytes: 33+33+33 public keys + 32 nullifier
  commitment + 4 CRC32)
- `isValidPayAddress()` — accepts valid, rejects tampered/garbage
- `decodePayAddress()` — key extraction, encode round-trips

**Gated, deliberately not faked:** shielded settlement itself
(mint → transfer → burn). Per the official guide
(docs.anoma.net/build-simple-app), backend, indexer and Envio endpoint
access requires credentials issued by Heliax. Without them no deposit,
shielded balance or send can complete — so QuietInvoice shows the
settlement step as an integration point and never fabricates a
transaction hash. The production path once credentials exist:
connect wallet (wagmi/viem) → register discovery keys with the indexer
→ mint via Permit2 to the chain forwarder (BSC is in the documented
supported-chain list) → `ParametersDraftResolver` + `PayloadBuilder`
transfer to the invoice's Pay Address → burn to withdraw.

**Docs vs published package (found while integrating, worth knowing):**

- Docs use `initWasm()`, `TransferBackendClient`, `IndexerClient`,
  `EnvioClient`, `allSupportedChains` — none of these are exported by
  published 2.0.1. It exports `initSdk`, `TransferBuilder`,
  `ParametersDraftResolver`, `PayloadBuilder`, `SwapResolver` instead.
- Docs describe the Pay Address as 180 characters; the published SDK
  produces 184.
- In Node, `initSdk()` loads its WASM via `fetch()` on a `file://`
  URL, which Node's fetch cannot do. `sdk-check.mjs` includes a small
  `file:` fetch polyfill; browsers need nothing.

## Honest boundaries

- Shielded transfers stay between the parties; **pool entry and exit
  are publicly visible**. This is controlled disclosure, not anonymity,
  and the UI says so.
- The leak check is hygiene guidance, not a guarantee: it cannot see
  off-chain information an observer already has.
- No real funds move in this demo; demo keyrings are throwaway and
  never persisted. Never send funds to a demo Pay Address.

## Who it's for

Cross-border freelancers and small agencies whose public payment history
exposes their rate card and client list; creators who don't want donor
lists public; small teams paying suppliers. The invoice is the entry
point everyone already understands — no ZK knowledge required.

## Roadmap after the hackathon

Heliax credentials → live BSC settlement behind the same UI ·
per-client Pay Address book with reuse warnings · invoice links with
expiry · receipt verification page for auditors · batching assistant
that schedules withdrawals.

## License

MIT — see `LICENSE`.
