"""Run from the azure-lifecycle folder: python -m unittest discover tests"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from models import SERVICES
from routes.main import _enrich


def sample(status, days):
    eol = None if days is None else (date.today() + timedelta(days=days)).isoformat()
    return {"status": status, "eolDate": eol, "replacement": None}


class LifecycleTests(unittest.TestCase):
    def test_past_date_becomes_end_of_life(self):
        s = _enrich(sample("Deprecated", -1))
        self.assertEqual((s["status"], s["risk"]), ("End of Life", "Critical"))

    def test_last_day_of_support_still_counts(self):
        self.assertEqual(_enrich(sample("Deprecated", 0))["status"], "Deprecated")

    def test_future_and_missing_dates_keep_status(self):
        self.assertEqual(_enrich(sample("Deprecated", 400))["risk"], "High")
        self.assertEqual(_enrich(sample("GA", None))["status"], "GA")

    def test_service_list_is_consistent(self):
        names = [s.name for s in SERVICES]
        self.assertEqual(len(names), len(set(names)), "duplicate service name")
        for s in SERVICES:
            for value in (s.ga_date, s.eol_date, s.preview_date, s.deprecated_date, s.checked_on):
                if value:
                    date.fromisoformat(value)
            if s.status in ("Deprecated", "End of Life"):
                self.assertTrue(s.checked_on, f"{s.name}: check against Microsoft and set checked_on")

    def test_no_active_service_is_past_its_date(self):
        for s in create_app().test_client().get("/api/services").get_json():
            if s["status"] != "End of Life" and s["daysUntilEol"] is not None:
                self.assertGreaterEqual(s["daysUntilEol"], 0, s["name"])


if __name__ == "__main__":
    unittest.main()
