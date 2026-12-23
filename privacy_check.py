"""QuietInvoice privacy leak check — deterministic, no keys, no chain calls.

Design rules:
- Every finding is explainable in one sentence and has a concrete fix.
- No fake chain data: pool-size / anonymity-set claims are never invented.
- Shielded settlement (AnomaPay) is an integration point, not simulated here.
  The credential-free part that IS real lives in sdk-check.mjs
  (keyring + Pay Address via @anomaorg/anoma-app-sdk).
"""
import hashlib
import json
import re

SEVERITY_WEIGHT = {"red": 30, "yellow": 12, "green": 0}

DISCLOSED_FIELDS = {
    "paid_only": {"commitment", "level", "paid", "invoice_id", "version"},
    "amount_date": {"commitment", "level", "paid", "invoice_id", "version",
                    "amount", "currency", "date"},
    "full": {"commitment", "level", "paid", "invoice_id", "version",
             "amount", "currency", "date", "payer", "memo"},
}

_IDENTITY_RE = re.compile(
    r"[\w.+-]+@[\w-]+\.[\w.]+|(?:\+?\d[\s-]?){7,}\d|t\.me/|@[A-Za-z0-9_]{3,}")


def check(inv):
    """Optional keys: amount, shield_amount, withdraw_amount, hours_between,
    address_public, pay_address_reused, withdraw_to_public, receipt_level,
    memo, invoice_link_public, batch_count, pays_exactly_at_due,
    payer_shields_exact_amount -> list of (severity, title, fix)."""
    f = []
    amount = inv.get("amount")
    if inv.get("address_public"):
        f.append(("red", "Receiving address is publicly linked to your identity",
                  "Use a fresh AnomaPay Pay Address for this invoice; never reuse a public wallet address."))
    if inv.get("pay_address_reused"):
        f.append(("red", "Same Pay Address reused across clients",
                  "One Pay Address per client (or per invoice). Reuse lets clients correlate each other's payments."))
    if amount is not None and inv.get("shield_amount") == amount:
        f.append(("red", "Shield amount exactly equals invoice amount",
                  "Exact-amount matching links the pool entry to this invoice. Shield a different, larger amount."))
    if inv.get("payer_shields_exact_amount"):
        f.append(("red", "Payer shields exactly the invoice amount just before paying",
                  "Ask the payer to shield ahead of time and not in the exact invoice amount."))
    if _IDENTITY_RE.search(inv.get("memo") or ""):
        f.append(("red", "Memo contains contact/identity details",
                  "Memos travel with receipts. Keep names, emails, handles and phone numbers out of the memo."))
    hours = inv.get("hours_between", 99)
    if hours < 0.25:
        f.append(("red", "Withdraw within 15 minutes of shielding (timing correlation)",
                  "Immediate in-and-out is the easiest pattern to correlate. Wait, or batch with other payments."))
    elif hours < 2:
        f.append(("yellow", "Withdraw within 2h of shielding (timing correlation)",
                  "Delay withdrawal or batch it with other payments."))
    if amount is not None and inv.get("withdraw_amount") == amount:
        f.append(("yellow", "Withdraw amount exactly equals invoice amount",
                  "Vary the withdrawal amount; exact in/out amounts fingerprint the invoice."))
    if inv.get("withdraw_to_public"):
        f.append(("yellow", "Withdrawing straight to a public wallet",
                  "Anyone can then trace amount + time. Withdraw to a fresh address."))
    if isinstance(amount, (int, float)) and amount != int(amount):
        f.append(("yellow", "Distinctive non-round amount acts as a fingerprint",
                  "Odd-cent amounts are searchable. Where possible invoice round amounts or split settlement."))
    if inv.get("invoice_link_public"):
        f.append(("yellow", "Invoice link is public / indexable",
                  "Share the invoice link only with the payer; a public link ties amount, date and identity together."))
    if inv.get("batch_count") == 1:
        f.append(("yellow", "Single unbatched withdrawal",
                  "Batch several payments into one withdrawal so amounts and timing blur together."))
    if inv.get("pays_exactly_at_due"):
        f.append(("yellow", "Payment timed exactly at the invoice due moment",
                  "A payment landing exactly on a known deadline is correlatable. Settle inside a window, not at an instant."))
    if inv.get("receipt_level") == "full":
        f.append(("yellow", "Full receipt disclosure selected",
                  "Share 'paid only' or 'amount+date' unless the accountant needs the full invoice."))
    if not f:
        f.append(("green", "No obvious amount/timing/address leaks",
                  "Shielded transfer stays between parties; pool entry/exit remain publicly visible - "
                  "this is controlled disclosure, not anonymity."))
    return f


def score(findings):
    """0-100 privacy hygiene score; 100 = no findings."""
    return max(0, 100 - sum(SEVERITY_WEIGHT[s] for s, _, _ in findings))


def _commitment(inv, salt=""):
    canonical = json.dumps(inv, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(salt.encode() + canonical).hexdigest()


def receipt(inv, level="paid_only", salt=""):
    """Selective-disclosure receipt. Commitment hashes the full invoice;
    disclosed fields depend on level. A private salt stops amount-guessing
    brute force; keep it with the full invoice copy."""
    if level not in DISCLOSED_FIELDS:
        raise ValueError(f"unknown receipt level: {level}")
    commit = _commitment(inv, salt)
    r = {"version": 1, "invoice_id": commit[:12], "commitment": commit,
         "level": level, "paid": True}
    if level in ("amount_date", "full"):
        r.update(amount=inv["amount"], currency=inv.get("currency", "USDC"),
                 date=inv.get("date", ""))
    if level == "full":
        r.update(payer=inv.get("payer", ""), memo=inv.get("memo", ""))
    return r


def verify_receipt(inv, r, salt=""):
    """True iff commitment matches AND no field beyond the level is
    disclosed AND every disclosed value is true."""
    level = r.get("level")
    if level not in DISCLOSED_FIELDS or set(r) - DISCLOSED_FIELDS[level]:
        return False
    if r.get("commitment") != _commitment(inv, salt):
        return False
    for field in ("amount", "currency", "date", "payer", "memo"):
        if field in r:
            expected = inv.get(field, "USDC" if field == "currency" else "")
            if r[field] != expected:
                return False
    return r.get("paid") is True


def export_receipt(inv, level="paid_only", fmt="json", salt=""):
    """Render a receipt for sharing: fmt in {json, markdown, text}."""
    r = receipt(inv, level, salt)
    if fmt == "json":
        return json.dumps(r, indent=2, sort_keys=True)
    lines = [f"QuietInvoice receipt {r['invoice_id']}",
             f"Status: {'PAID' if r['paid'] else 'UNPAID'}",
             f"Disclosure level: {r['level']}"]
    if "amount" in r:
        lines.append(f"Amount: {r['amount']} {r['currency']} on {r['date']}")
    if "payer" in r:
        lines += [f"Payer: {r['payer']}", f"Memo: {r['memo']}"]
    lines.append(f"Commitment (SHA-256 of full invoice): {r['commitment']}")
    lines.append("Verify: recompute the commitment from the full invoice; "
                 "undisclosed fields stay private.")
    if fmt == "text":
        return "\n".join(lines)
    if fmt == "markdown":
        return "## " + lines[0] + "\n\n" + "\n".join(f"- {x}" for x in lines[1:]) + "\n"
    raise ValueError(f"unknown format: {fmt}")


VISIBILITY = {
    "payer": {"invoice": True, "amount": True, "your_balance": False, "other_clients": False},
    "you": {"invoice": True, "amount": True, "your_balance": True, "other_clients": True},
    "public": {"invoice": False, "amount": False, "your_balance": False, "other_clients": False},
    "auditor_with_receipt": {"invoice": "only disclosed fields", "amount": "if disclosed",
                             "your_balance": False, "other_clients": False},
}

if __name__ == "__main__":
    demo = dict(amount=750, shield_amount=750, withdraw_amount=750, hours_between=0.5,
                address_public=True, pay_address_reused=True, withdraw_to_public=True,
                receipt_level="full", currency="USDC", date="2027-01-10",
                payer="Client A", memo="GEO audit")
    findings = check(demo)
    for sev, title, fix in findings:
        print(sev.upper(), title, "->", fix)
    print("score:", score(findings), "/100")
    print(export_receipt(demo, "paid_only", "markdown"))
