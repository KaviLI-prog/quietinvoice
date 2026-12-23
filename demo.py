"""QuietInvoice 60-second demo: three invoices, leak check -> fix -> receipt.
Run: python3 demo.py   (no keys, no network, no funds)"""
from privacy_check import check, export_receipt, score, receipt, verify_receipt

SCENARIOS = [
    ("1. The leaky invoice (how most freelancers get paid today)",
     dict(amount=750, shield_amount=750, withdraw_amount=750, hours_between=0.5,
          address_public=True, pay_address_reused=True, withdraw_to_public=True,
          receipt_level="full", batch_count=1, currency="USDC",
          date="2027-01-10", payer="Client A", memo="GEO audit")),
    ("2. Same invoice, fixes applied",
     dict(amount=750, shield_amount=900, withdraw_amount=500, hours_between=48,
          address_public=False, pay_address_reused=False, withdraw_to_public=False,
          receipt_level="amount_date", batch_count=4, currency="USDC",
          date="2027-01-10", payer="Client A", memo="GEO audit")),
    ("3. Odd-cent fingerprint + identity in memo",
     dict(amount=749.37, shield_amount=1000, hours_between=72,
          receipt_level="paid_only", currency="USDC", date="2027-01-10",
          payer="Client B", memo="thanks! reach me at me@example.com")),
]

for title, inv in SCENARIOS:
    findings = check(inv)
    print(f"\n=== {title} ===")
    for sev, name, fix in findings:
        print(f"[{sev.upper():6}] {name}\n         fix: {fix}")
    print(f"privacy hygiene score: {score(findings)}/100")

inv = SCENARIOS[1][1]
print("\n=== Selective-disclosure receipts for scenario 2 ===")
for level in ("paid_only", "amount_date", "full"):
    r = receipt(inv, level, salt="demo-salt-keep-private")
    ok = verify_receipt(inv, r, salt="demo-salt-keep-private")
    print(f"\n--- {level} (verify: {ok}) ---")
    print(export_receipt(inv, level, "text", salt="demo-salt-keep-private"))
print("\nSettlement itself is AnomaPay shielded transfer (mint -> transfer -> burn).")
print("Credential-free identity layer is real: run `npm run sdk-check`.")
print("Backend/indexer access needs Heliax-issued credentials - see README.")
