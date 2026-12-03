import json
import tempfile
import unittest
from pathlib import Path
from scripts.generate_calendar import ROOT, escape, fold, generate, load_events, start_date

class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.events = load_events(ROOT / "data")

    def test_feed(self):
        data = generate(self.events)
        self.assertTrue(data.startswith(b"BEGIN:VCALENDAR\r\n"))
        self.assertTrue(data.endswith(b"END:VCALENDAR\r\n"))
        self.assertEqual(data.count(b"BEGIN:VEVENT"), len(self.events))
        self.assertTrue(all(len(line) <= 75 for line in data.split(b"\r\n")))
        data.decode("utf-8")

    def test_deterministic(self):
        self.assertEqual(generate(self.events), generate(self.events))

    def test_fiction(self):
        event = next(e for e in self.events if e["id"] == "star-trek-first-contact")
        self.assertEqual(start_date(event).isoformat(), "2000-04-05")

    def test_escaping(self):
        self.assertEqual(escape("a,b;c\\d\nx"), r"a\,b\;c\\d\nx")
        value = "ä🚀" * 50
        self.assertEqual(fold(value).replace("\r\n ", ""), value)

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "duplicate.json"
            path.write_text(json.dumps([self.events[0], self.events[0]]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_events(Path(folder))

    def test_google_concrete_years(self):
        data = generate(self.events, years=range(2026, 2029))
        self.assertNotIn(b"RRULE:", data)
        self.assertIn(b"DTSTART;VALUE=DATE:20261204", data)
        self.assertIn(b"DTSTART;VALUE=DATE:20270101", data)
        self.assertIn(b"DTSTART;VALUE=DATE:20280229", data)
        self.assertNotIn(b"DTSTART;VALUE=DATE:20270229", data)
        uids = [line for line in data.splitlines() if line.startswith(b"UID:")]
        self.assertEqual(len(uids), len(set(uids)))
        self.assertTrue(all(len(line) <= 75 for line in data.split(b"\r\n")))

    def test_once_and_leap(self):
        event = dict(self.events[0], recurring=False, date="2027-01-01")
        self.assertNotIn(b"RRULE:", generate([event]))
        event = dict(event, recurring=True, date="2024-02-29")
        self.assertEqual(start_date(event).isoformat(), "2024-02-29")

if __name__ == "__main__":
    unittest.main()
