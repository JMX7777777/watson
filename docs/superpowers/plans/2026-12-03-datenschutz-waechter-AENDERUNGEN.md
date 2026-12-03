# Datenschutz-Wächter – Änderungen im installierten Watson (für das spätere Hochladen)

Gebaut am 2026-12-03 in `C:\Users\jimme\AppData\Local\Programs\Watson` (= `studio/` im Repo).
Sicherung des Stands vorher: `C:\Users\jimme\OneDrive\Watson-Sicherungen\vor-waechter-2026-12-03\`.

## Neue Dateien → nach `studio/` kopieren
- `waechter.py` – Platzhalter, Sitzungen, Nachrichten schützen/zurücksetzen, Nebentüren, Vorschau
- `waechter_regeln.py` – feste Regeln (E-Mail, Telefon, IBAN, Karte, Anschrift, Geburtsdatum, IDs, Kennzeichen, IP) + Hinweis auf besondere Kategorien
- `waechter_modell.py` – lokales Namens-Modell (Xenova/bert-base-multilingual-cased-ner-hrl, ONNX, ~180 MB)
- `tests/` – 59 Tests + 40 erfundene Beispieltexte (`tests/waechter_beispiele/`)

## Geänderte Dateien → nach `studio/` kopieren
- `watson_studio.py` – Wächter an `brain_message` (Haupttür), Einstellungen, Websuche/Fetch/Bildschirmfoto, Vorschau-API, `--minimiert`
- `app.html` – 🛡️-Anzeige unter Antworten, Dokument-Vorschau mit „Senden“, Foto-Bestätigung, Einstellungs-Karte
- `handy.html`, `handy.py` – 🛡️-Anzeige und Dokument-Vorschau mit „So senden“ am Handy
- `selbsttest.py` – nächtliche Prüfung „Datenschutz-Wächter“
- `requirements.txt` – `python-docx==1.2.0` ergänzt (fehlte; Word-Dateien lesen ging vorher nicht)

## Beim Hochladen zusätzlich im Repo erledigen
- `README.md` / `README.de.md`: Absatz „Datenschutz-Wächter“ (was er tut, Messwerte, nicht perfekt, keine Rechtsgarantie)
- `installer/setup.ps1`: Datenschutz-Seite um einen Satz zum Wächter ergänzen
- `i18n_en.json` / `i18n.js`: englische Texte für die neuen Anzeigen (zurzeit nur Deutsch)
- Nicht hochladen: `.pytest_cache/`, `__pycache__/`
- Entwickler-Pakete `pytest`, `pyflakes` sind nur in der .venv, nicht in `requirements.txt` (gewollt)

## Messwerte
- Namen 46/48 = 96 %, Regel-Daten 25/25 = 100 % (40 Beispieltexte)
- ~0,7 s für 2.000 Zeichen (4 Threads), bereits geprüfte Texte aus dem Zwischenspeicher
- Echter Probelauf mit Gratis-Gehirn (nvidia/nemotron…:free): Name, E-Mail, Telefon gingen nicht raus; Antwort kam mit echten Werten zurück
