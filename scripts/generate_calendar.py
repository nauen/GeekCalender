#!/usr/bin/env python3
"""Validate curated JSON and generate a deterministic RFC 5545 feed."""
import argparse
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    "scifi": "🖖", "fantasy": "🧙", "raumfahrt": "🚀",
    "informatik": "💻", "elektronik": "🔌", "wissenschaft": "🔬",
    "gaming": "🎮", "technik": "⚙️", "geschichte": "📜",
}
TYPES = {"geburtstag", "todestag", "meilenstein", "veroeffentlichung",
         "fiktiv", "aktionstag", "termin"}
FIELDS = {"id", "date", "category", "type", "title", "description",
          "sources", "recurring", "updated", "sequence"}

def escape(value):
    return (value.replace("\\", "\\\\").replace("\r\n", "\n")
            .replace("\r", "\n").replace("\n", "\\n")
            .replace(";", "\\;").replace(",", "\\,"))

def fold(line):
    parts = []
    part = ""
    size = 0
    for char in line:
        width = len(char.encode("utf-8"))
        if size + width > 75:
            parts.append(part)
            part, size = " ", 1
        part += char
        size += width
    parts.append(part)
    return "\r\n".join(parts)

def event_date(event):
    raw = event["date"]
    if re.fullmatch(r"\d{2}-\d{2}", raw):
        if not event["recurring"]:
            raise ValueError("Month/day requires recurring=true")
        return date.fromisoformat("2000-" + raw)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        raise ValueError("Use YYYY-MM-DD or MM-DD")
    return date.fromisoformat(raw)

def start_date(event):
    original = event_date(event)
    if not event["recurring"]:
        return original
    year = 2000 if event["type"] == "fiktiv" else max(2000, original.year)
    while True:
        try:
            return original.replace(year=year)
        except ValueError:
            year += 1

def validate(event):
    if not isinstance(event, dict) or set(event) != FIELDS:
        raise ValueError("Invalid event fields")
    if not isinstance(event["id"], str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", event["id"]):
        raise ValueError("Invalid id")
    if event["category"] not in CATEGORIES or event["type"] not in TYPES:
        raise ValueError("Unknown category/type")
    if type(event["recurring"]) is not bool:
        raise ValueError("recurring must be boolean")
    if type(event["sequence"]) is not int or event["sequence"] < 0:
        raise ValueError("Invalid sequence")
    for key in ("title", "description"):
        value = event[key]
        if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 and c not in "\r\n\t" for c in value):
            raise ValueError("Invalid " + key)
    if not isinstance(event["sources"], list) or not event["sources"]:
        raise ValueError("Sources required")
    for url in event["sources"]:
        if not isinstance(url, str) or any(c.isspace() or ord(c) < 32 for c in url):
            raise ValueError("Invalid source URL")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Source must be a public HTTPS URL")
    datetime.strptime(event["updated"], "%Y-%m-%dT%H:%M:%SZ")
    start_date(event)
    return event

def load_events(folder):
    events = []
    ids = set()
    for path in sorted(folder.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError(f"{path}: expected an array")
        for event in data:
            validate(event)
            if event["id"] in ids:
                raise ValueError("Duplicate id: " + event["id"])
            ids.add(event["id"])
            events.append(event)
    if not events:
        raise ValueError("No events")
    return sorted(events, key=lambda e: (event_date(e).month, event_date(e).day, e["id"]))

def generate(events):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//GeekCalender//DE",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:GeekCalender"]
    for event in events:
        validate(event)
        start = start_date(event)
        stamp = datetime.strptime(event["updated"], "%Y-%m-%dT%H:%M:%SZ").strftime("%Y%m%dT%H%M%SZ")
        original = event["date"]
        title = CATEGORIES[event["category"]] + " " + event["title"]
        if event["type"] == "fiktiv":
            title += " [Fiktion]"
        if len(original) == 10:
            title += " (" + original[:4] + ")"
        description = event["description"] + "\n\nOriginaldatum: " + original
        if event["type"] == "fiktiv":
            description += "\nFiktives Ereignis."
        description += "\n\nQuellen:\n" + "\n".join(event["sources"])
        lines += ["BEGIN:VEVENT", "UID:" + event["id"] + "@nauen.github.io",
                  "DTSTAMP:" + stamp, "LAST-MODIFIED:" + stamp,
                  "SEQUENCE:" + str(event["sequence"]),
                  "DTSTART;VALUE=DATE:" + start.strftime("%Y%m%d"),
                  "DTEND;VALUE=DATE:" + (start + timedelta(days=1)).strftime("%Y%m%d")]
        if event["recurring"]:
            lines.append("RRULE:FREQ=YEARLY")
        lines += ["SUMMARY:" + escape(title), "DESCRIPTION:" + escape(description),
                  "CATEGORIES:" + escape(event["category"]) + "," + escape(event["type"]),
                  "TRANSP:TRANSPARENT", "STATUS:CONFIRMED", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return ("\r\n".join(map(fold, lines)) + "\r\n").encode("utf-8")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "public" / "calendar.ics")
    args = parser.parse_args()
    events = load_events(args.data)
    content = generate(events)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(content)
    print(f"{len(events)} events -> {args.output}")

if __name__ == "__main__":
    main()
