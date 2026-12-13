import unittest,hmac,hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from backend.agent.tools import init_sandbox
from sandbox.app.dashboard import get_collection_summary
from sandbox.app.dialer import place_outbound_call,ComplianceWindowError
from sandbox.app.whatsapp import verify_webhook_signature

class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): init_sandbox()
    def test_dashboard_total_after_fix(self):
     self.assertEqual(
        get_collection_summary()["total_collected_inr"],
        124500
    )
    def test_settled_amount_excludes_failed(self):
        import sqlite3
        from sandbox.app.dashboard import DB_PATH
        with sqlite3.connect(DB_PATH) as c:
            v=c.execute("SELECT SUM(amount) FROM transactions WHERE tx_date=? AND status='SUCCESS'",("2026-12-12",)).fetchone()[0]
        self.assertEqual(v,124500)

class DialerTests(unittest.TestCase):
    def test_blocks_after_7pm(self):
        at=datetime(2026,12,12,19,4,tzinfo=ZoneInfo("Asia/Kolkata"))
        with self.assertRaises(ComplianceWindowError): place_outbound_call("AG-1","+910000000000",at)
    def test_allows_inside_window(self):
        at=datetime(2026,12,12,11,0,tzinfo=ZoneInfo("Asia/Kolkata"))
        self.assertEqual(place_outbound_call("AG-1","+910000000000",at)["status"],"simulated_allowed")

class WebhookTests(unittest.TestCase):
    def test_valid_hmac(self):
        body=b'{"event":"delivered"}'; key="test-secret"
        sig="sha256="+hmac.new(key.encode(),body,hashlib.sha256).hexdigest()
        self.assertTrue(verify_webhook_signature(body,sig,key))
    def test_invalid_signature(self): self.assertFalse(verify_webhook_signature(b"x","sha256=invalid","secret"))
    def test_prefix_only_rejected(self): self.assertFalse(verify_webhook_signature(b"x","sha256=anything","secret"))

if __name__=="__main__": unittest.main()
