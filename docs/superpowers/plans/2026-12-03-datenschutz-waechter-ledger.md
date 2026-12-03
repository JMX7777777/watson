# SDD ledger — plan: C:\Users\jimme\Code\watson\docs\superpowers\plans\2026-12-03-datenschutz-waechter.md
Ruling: kein Git/Worktree, gebaut direkt in C:\Users\jimme\AppData\Local\Programs\Watson — Jims ausdrücklicher Wunsch; Sicherung statt Commits — kostet: keine Einzelschritt-Historie
Pre-flight: Task1->2 Fund/finde_regeln ok; Task2->3 Modell als 4. Quelle ok; Task2->4 Sitzung/schuetze_text ok; Task4->5/6/7 Bericht/bericht_text ok
Task 0: Sicherung 64 (64 Dateien)
Task 0: complete (Sicherung, pytest 9.2.0, python-docx 1.2.0 fehlte -> installiert + requirements.txt; Word-Lesen war vorher kaputt)
Task 1: complete (tests/test_waechter_regeln.py 14 passed)
Task 2: complete (tests/test_waechter_kern.py passed)
Task 3: Ruling: Modell Xenova/bert-base-multilingual-cased-ner-hrl genügt (96 % Namen, 100 % Regeln) -> GLiNER nicht gemessen — Plan-Schritt 5 nur bei <85 % — kostet: evtl. etwas schwächer als GLiNER
Task 3: Ruling: 4 statt 2 Threads (0,7 s statt 1,4 s) + Zwischenspeicher — Spec-Ziel ≤1 s — kostet: kurz mehr CPU-Last
Task 3: Ruling: Assistentenname (Watson/eigener Name) nie schützen, setze_assistent() — Modell hielt 'Watson' für Person — kostet: Person namens Watson wird nicht geschützt
Task 3: complete (Messung PERSON 46/48, REGEL 25/25)
Task 4: Ruling: Einbau-Tests (test_waechter_einbau.py) nach dem Einbau geschrieben — Wrapper-Umbau war mechanisch; Tests schlagen gegen alte Version fehl (kein _brain_message_roh) — kostet: schwächere TDD-Garantie
Task 4: Ruling: sitzung_setzen(name, speichern=True) zusätzlicher Parameter — Tests brauchen Sitzung ohne Datei
Task 4: Ruling: Gedächtnis-Namen nicht extra gesammelt, nur Nutzername; Modell+Sitzung decken Rest — kostet: vom Modell übersehene Namen in Notizen
Task 4: Ruling: Team-Threads (parallel) melden keinen 🛡-Bericht in die Oberfläche, schützen aber — kostet: Jim sieht beim Team-Knopf keine Schild-Zeile
Task 4: complete (tests 47 passed)
Task 5: Ruling: YouTube-Adresse nicht gefiltert (nur Video-Link), fetch nur gesperrt wenn URL Regel-Daten enthält — kostet: Namen in URLs gehen raus
Task 5: Ruling: Bildschirmfoto als KI-Werkzeug bei aktivem Wächter immer gesperrt; Foto-Knopf fragt per confirm() — Spec: Bilder nur nach Bestätigung
Task 5: Ruling: Fehlerbuch/Wartung keine Extra-Änderung — alles, was sie an Gehirne senden, läuft durch brain_message; lokale Logs bleiben lokal
Task 5: complete
Task 6: Ruling: Anzeige-Logik ohne automatischen Test (nur JS-Syntaxprüfung), kein Fenster im Handy-Modus — kostet: Darstellungsfehler erst beim Ansehen sichtbar
Task 6: complete (JS-Syntax app.html/handy.html ok)
Task 7: Ruling: Foto-Bestätigung mit Watsons eigenem Dialog (frage) statt confirm()
Task 7: Ruling: Modell hielt 'Hallo' für Person -> Liste KEIN_NAME (Grüße/Anreden) — Test test_gruss_ist_keine_person RED->GREEN — kostet: Person namens 'Morgen' o.ä. nicht erkannt
Task 7: Ruling: Handy: Dokument muss mit 'So senden' bestätigt werden; Upload-Antwort trägt vorschau — handy.py nutzt H['api'] statt watson_studio zu importieren (sonst zweite Watson-Kopie)
Task 7: complete (57 passed)
Task 8: Ruling: Datenschutz-Hinweis der Einrichtung steht in installer/setup.ps1 (nicht im installierten Programm) -> auf die Hochlade-Liste — kostet: Hinweis erst nach Hochladen
Task 8: Ruling: Gesamtprüfung ohne Watson-Neustart: echter Probelauf über brain_message in eigenem Prozess (kein Fenster); laufendes Watson (seit 02.12. 20:14) nutzt noch alten Code bis Neustart
Task 8: complete (59 passed, Probelauf ok)
Task 9: complete (AENDERUNGEN.md)
Final review: self-review (Subagent nicht gestartet – Jim hat keinen Agenten verlangt)
Final: minor (deferred): englische Übersetzungen der neuen Texte fehlen
Final: minor (deferred): Sitzung 'hintergrund' wächst ohne Aufräumen
Final: minor (deferred): Team-Knopf zeigt keine Schild-Zeile
