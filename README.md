# GeekCalender

Ein fortlaufend erweiterbarer Wissenskalender für Science-Fiction, Fantasy, Technik, Informatik, Elektronik, Wissenschaft, Raumfahrt und Gaming.

Die Ereignisse werden als JSON gepflegt und als iCalendar-Feed veröffentlicht. Keine Google-Zugangsdaten, Datenbank oder API-Schlüssel erforderlich.

## Veröffentlichung

In Settings → Pages unter Build and deployment → Source einmalig GitHub Actions auswählen. Anschließend unter Actions den Workflow Publish calendar manuell starten, falls er nicht automatisch läuft.

Vorgesehene Feed-URL: https://nauen.github.io/GeekCalender/calendar.ics

In Google Kalender im Browser unter Weitere Kalender → Per URL abonnieren (nicht importieren). Der Feed ist öffentlich und Google entscheidet selbst, wann Änderungen abgerufen werden.

## Pflege

JSON-Dateien in `data/` bearbeiten. IDs dauerhaft beibehalten, Quellen hinterlegen und fiktive Ereignisse kennzeichnen. `python3 scripts/generate_calendar.py` validiert die Daten und erzeugt `public/calendar.ics`. `python3 -m unittest discover -s tests` führt die Tests aus.

Die automatische Veröffentlichung ist von der Recherche neuer Inhalte getrennt: Neue Daten werden durch Commits eingepflegt; eine automatische KI-Recherche ist noch nicht eingerichtet.
