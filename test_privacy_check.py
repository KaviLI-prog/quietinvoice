"""QuietInvoice tests — run: python3 -m unittest -v  (or python3 test_privacy_check.py)"""
import json
import unittest

from privacy_check import (VISIBILITY, check, export_receipt, receipt, score,
                           verify_receipt)

BAD = dict(amount=750, shield_amount=750, withdraw_amount=750, hours_between=0.5,
           address_public=True, pay_address_reused=True, withdraw_to_public=True,
           receipt_level="full", currency="USDC", date="2027-01-10",
           payer="Client A", memo="GEO audit, mail me at a@b.com")
GOOD = dict(amount=750, shield_amount=900, withdraw_amount=500, hours_between=48,
            address_public=False, pay_address_reused=False, withdraw_to_public=False,
            receipt_level="paid_only", batch_count=4, currency="USDC",
            date="2027-01-10", payer="Client A", memo="GEO audit")


class CheckRules(unittest.TestCase):
    def test_bad_invoice_flags_reds(self):
        reds = [f for f in check(BAD) if f[0] == "red"]
        self.assertGreaterEqual(len(reds), 4)  # public addr, reuse, exact shield, memo identity

    def test_good_invoice_is_green(self):
        self.assertEqual(check(GOOD)[0][0], "green")
        self.assertEqual(score(check(GOOD)), 100)

    def test_score_drops_with_findings(self):
        self.assertLess(score(check(BAD)), 50)
        self.assertGreaterEqual(score(check(BAD)), 0)

    def test_each_rule_fires_independently(self):
        cases = [
            ({"address_public": True}, "red"),
            ({"pay_address_reused": True}, "red"),
            ({"amount": 100, "shield_amount": 100}, "red"),
            ({"payer_shields_exact_amount": True}, "red"),
            ({"memo": "ping @somehandle"}, "red"),
            ({"hours_between": 0.1}, "red"),
            ({"hours_between": 1}, "yellow"),
            ({"amount": 100, "withdraw_amount": 100}, "yellow"),
            ({"withdraw_to_public": True}, "yellow"),
            ({"amount": 749.37}, "yellow"),
            ({"invoice_link_public": True}, "yellow"),
            ({"batch_count": 1}, "yellow"),
            ({"pays_exactly_at_due": True}, "yellow"),
            ({"receipt_level": "full"}, "yellow"),
        ]
        for inv, sev in cases:
            with self.subTest(inv=inv):
                self.assertIn(sev, [f[0] for f in check(inv)])

    def test_every_finding_has_a_fix(self):
        for sev, title, fix in check(BAD) + check(GOOD):
            self.assertTrue(title and fix)


class Receipts(unittest.TestCase):
    def test_paid_only_hides_amount_and_payer(self):
        r = receipt(BAD, "paid_only")
        self.assertNotIn("amount", r)
        self.assertNotIn("payer", r)
        self.assertEqual(len(r["commitment"]), 64)

    def test_amount_date_hides_payer(self):
        r = receipt(BAD, "amount_date")
        self.assertEqual(r["amount"], 750)
        self.assertNotIn("payer", r)

    def test_full_discloses_payer_and_memo(self):
        r = receipt(BAD, "full")
        self.assertEqual(r["payer"], "Client A")

    def test_verify_roundtrip_all_levels(self):
        for level in ("paid_only", "amount_date", "full"):
            self.assertTrue(verify_receipt(BAD, receipt(BAD, level)))

    def test_verify_rejects_tampering_and_overdisclosure(self):
        r = receipt(BAD, "paid_only")
        r["amount"] = 750  # field beyond level
        self.assertFalse(verify_receipt(BAD, r))
        r2 = receipt(BAD, "amount_date")
        r2["amount"] = 1  # lying about disclosed value
        self.assertFalse(verify_receipt(BAD, r2))
        other = dict(BAD, amount=999)
        self.assertFalse(verify_receipt(other, receipt(BAD, "paid_only")))

    def test_salt_changes_commitment_and_verifies(self):
        r = receipt(BAD, "paid_only", salt="s3cret")
        self.assertNotEqual(r["commitment"], receipt(BAD, "paid_only")["commitment"])
        self.assertTrue(verify_receipt(BAD, r, salt="s3cret"))
        self.assertFalse(verify_receipt(BAD, r))

    def test_unknown_level_rejected(self):
        with self.assertRaises(ValueError):
            receipt(BAD, "everything")

    def test_exports(self):
        parsed = json.loads(export_receipt(BAD, "amount_date", "json"))
        self.assertEqual(parsed["amount"], 750)
        md = export_receipt(BAD, "paid_only", "markdown")
        self.assertIn("PAID", md)
        self.assertNotIn("Amount:", md)
        txt = export_receipt(BAD, "full", "text")
        self.assertIn("Client A", txt)
        with self.assertRaises(ValueError):
            export_receipt(BAD, "paid_only", "pdf")


class Visibility(unittest.TestCase):
    def test_public_sees_nothing(self):
        self.assertFalse(any(VISIBILITY["public"].values()))

    def test_auditor_sees_only_disclosed(self):
        self.assertFalse(VISIBILITY["auditor_with_receipt"]["your_balance"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
