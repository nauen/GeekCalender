# GeekCalender

Ein fortlaufend erweiterbarer Wissenskalender für Science-Fiction, Fantasy, Technik, Informatik, Elektronik, Wissenschaft, Raumfahrt und Gaming.

## Kalender abonnieren

Primärer Dateifeed direkt aus dem Repository: https://raw.githubusercontent.com/nauen/GeekCalender/main/public/calendar.ics

Alternativ GitHub Pages: https://nauen.github.io/GeekCalender/calendar.ics

In Google Kalender im Browser unter Weitere Kalender → Per URL hinzufügen (nicht importieren). Beide Feeds sind öffentlich; Google bestimmt das Aktualisierungsintervall selbst. Keine Google-Zugangsdaten oder API-Schlüssel erforderlich.

## Pflege

JSON-Dateien in `data/` bearbeiten. IDs dauerhaft beibehalten, Quellen hinterlegen und fiktive Ereignisse kennzeichnen. `python3 scripts/generate_calendar.py` validiert die Daten und erzeugt `public/calendar.ics`. `python3 -m unittest discover -s tests` führt die Tests aus.

Der Workflow Publish calendar speichert die erzeugte ICS-Datei auf main, veröffentlicht sie zusätzlich über GitHub Pages und prüft den öffentlichen Pages-Abruf. Nur der Build-Job benötigt Schreibrechte für Repository-Inhalte. GitHub Pages muss unter Settings → Pages auf GitHub Actions konfiguriert sein.
