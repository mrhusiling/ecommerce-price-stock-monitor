import tempfile
import unittest
from pathlib import Path

from monitor import compute_diff, export_report, parse_snapshot


class TestPriceStockMonitor(unittest.TestCase):
    def test_detects_price_drop_and_stockout(self) -> None:
        base = Path(__file__).resolve().parent.parent / "sample_data"
        d1 = parse_snapshot((base / "snapshot_day1.html").read_text(encoding="utf-8"))
        d2 = parse_snapshot((base / "snapshot_day2.html").read_text(encoding="utf-8"))
        diffs = compute_diff(d1, d2)
        self.assertEqual(len(diffs), 2)
        self.assertEqual(diffs[0]["delta_usd"], -30.0)
        self.assertIn("PRICE_DROP", diffs[0]["event"])
        self.assertIn("Out of Stock", diffs[1]["event"])

    def test_exports_excel_and_webhook_json(self) -> None:
        base = Path(__file__).resolve().parent.parent / "sample_data"
        d1 = parse_snapshot((base / "snapshot_day1.html").read_text(encoding="utf-8"))
        d2 = parse_snapshot((base / "snapshot_day2.html").read_text(encoding="utf-8"))
        diffs = compute_diff(d1, d2)
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = Path(tmp) / "diff.xlsx"
            hook = Path(tmp) / "hook.json"
            export_report(diffs, d2, xlsx, hook)
            self.assertTrue(xlsx.exists())
            self.assertTrue(hook.exists())


if __name__ == "__main__":
    unittest.main()
