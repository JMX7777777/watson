# Datenschutz-Wächter für Watson – Bauplan

Stand: 2026-12-03 · Besitzer: Jim · Geschrieben von James (Claude)

## 1. Worum es geht und warum

Watson denkt mit KI-Gehirnen im Internet (OpenRouter, optional ChatGPT-Plan). Alles, was Jim schreibt,
anhängt oder was Watson aus dem Gedächtnis mitschickt, verlässt heute ungefiltert den Laptop.
Jim will Watson auch **am Arbeitsplatz** nutzen, z. B. um Word-Dateien besser formulieren zu lassen, und dabei
**keinen DSGVO-Fehler machen können**.

Der Wächter ist ein neuer Baustein, der **komplett offline auf dem Laptop** läuft:

1. **Vor dem Senden** findet er persönliche Daten und ersetzt sie durch Platzhalter
   (`Jan Müller` → `[PERSON_1]`, `jan@firma.de` → `[EMAIL_1]`).
2. Die Zuordnung Platzhalter ↔ echter Wert bleibt **nur lokal**.
3. **Nach der Antwort** setzt er die echten Werte wieder ein, bevor Jim sie sieht oder ein Werkzeug sie benutzt.

## 2. Ziele, Nicht-Ziele, Anti-Ziele

**Ziele**
- Jede Anfrage an ein KI-Gehirn läuft durch den Wächter – Gespräch, Team, Nachtarbeit, Wartung, ChatGPT-Plan.
- Die Nebentüren (Websuche, YouTube, MCP-/n8n-Werkzeuge) werden ebenfalls geprüft (siehe 5.6).
- Jim sieht bei jeder Antwort, ob und was geschützt wurde („🛡️ 3 persönliche Daten geschützt“, aufklappbar).
- Bei angehängten Dokumenten sieht Jim **vor** dem Senden den gefilterten Text und bestätigt mit „Senden“.
- Läuft auf Jims Laptop (Windows 11 ARM, Snapdragon X Plus, 24 GB) in ~1 s pro normaler Nachricht.

**Nicht-Ziele (diese Version)**
- Word-Dateien im gleichen Layout zurückschreiben → eigener zweiter Bauplan, baut auf diesem Wächter auf.
- Rechtliche Garantie „DSGVO-konform“. Der Wächter senkt das Risiko stark; er ersetzt keine Rechtsberatung,
  keinen Auftragsverarbeitungsvertrag mit dem KI-Anbieter und keine Prüfung durch den Arbeitgeber.
- Sichere Erkennung von „besonderen Kategorien“ (Gesundheit, Religion, Gewerkschaft …) ohne Namen darin.
  Nur ein **Hinweis** (5.4), kein Versprechen.

**Anti-Ziele (wäre ein Fehlschlag, auch wenn es technisch läuft)**
- **Stilles Durchlassen:** Wenn der Wächter nicht arbeiten kann, darf Watson nicht unbemerkt ungefiltert senden.
- **Falsches Sicherheitsgefühl:** Die Oberfläche darf nie „100 % sicher“ behaupten.
- **Kaputte Antworten:** Platzhalter, die nicht zurückübersetzt werden, oder Werkzeuge, die mit `[EMAIL_1]`
  statt der echten Adresse arbeiten.
- **Watson wird unbenutzbar langsam** oder schreibt den Laptop mit Downloads/Abhängigkeiten zu.
- Echte persönliche Daten landen in Logs, Fehlerberichten oder Token-Statistiken, die irgendwohin gesendet werden.

## 3. Rahmenbedingungen (aus dem Code, Stand v1.5.2)

- **Haupttür:** `brain_message()` in `studio/watson_studio.py:329`. Alle KI-Anfragen laufen hier durch
  (Aufrufer: Zeilen 319, 691, 734, 846, 1413), auch der ChatGPT-Plan (`chatgpt_plan.nachricht`, Weiche am Anfang).
  `brain_message` liefert die **fertig zusammengesetzte** Antwort (Streaming wird intern gesammelt) → das
  Zurücksetzen der Platzhalter muss keine halben Stücke behandeln.
- **Werkzeug-Aufrufe:** Die Antwort kann `tool_calls` enthalten (`watson_studio.py:1449`). Deren Argumente kommen
  mit Platzhaltern zurück und **müssen vor dem Ausführen** zurückübersetzt werden. Werkzeug-Ergebnisse gehen in die
  nächste Anfrage und werden dort wieder gefiltert.
- **Nebentüren:** `suche.suchen()` (Websuche), `youtube.py`, `mcp_suche.py`, `n8n_hub.py`, `wachstum.py`.
- **Lokales Modell-Muster existiert schon:** `studio/bedeutung.py` lädt ein ONNX-Modell einmalig über
  `huggingface_hub` und rechnet mit `onnxruntime` + `tokenizers` auf der CPU (2 Threads). Fehlt das Modell, läuft
  Watson weiter. Der Wächter folgt genau diesem Muster – **kein PyTorch**, keine schweren neuen Abhängigkeiten.
- Watson liest Word-Dateien in `dokument_lesen()` (`watson_studio.py:2926`) mit `python-docx` –
  das Paket steht aber **nicht** in `requirements.txt` (nebenbei prüfen/ergänzen).
- Oberfläche: `app.html` (Laptop) und `handy.html` (Handy) – beide brauchen die Schild-Anzeige.

### Wo gebaut wird (Jim, 2026-12-03)

- Gebaut wird **direkt im installierten Watson**: `C:\Users\jimme\AppData\Local\Programs\Watson`
  (entspricht `studio/` im Repo, Stand v1.5.2). Jim sammelt dort mehrere Neuerungen und lädt sie später
  gesammelt auf GitHub hoch.
- **Vor der ersten Änderung** eine vollständige Sicherung des Programmordners (ohne `.venv`) anlegen,
  z. B. unter `C:\Users\jimme\OneDrive\Watson-Sicherungen\vor-waechter-2026-12-03\`.
- Der Klon `C:\Users\jimme\Code\watson` bleibt unverändert als Brücke zu GitHub: Beim späteren Hochladen werden
  die geänderten Dateien aus dem Programmordner nach `studio/` kopiert, dieser Bauplan liegt schon in `docs/`.
- Neue Python-Pakete werden in Watsons eigene `.venv` installiert **und** in `requirements.txt` eingetragen,
  damit der Installer sie später auch mitbringt.
- Vorsicht: Ein neues `Watson-Setup.exe` oder Watsons Selbstreparatur (`wartung.py`) könnte Dateien
  überschreiben. Während des Baus keine Neuinstallation; Selbstreparatur-Vorschläge zu den geänderten Dateien ablehnen.
- Zum Ausprobieren muss Watson neu gestartet werden. Dafür bekommt Watson einen **Startschalter `--minimiert`**
  (`create_window(..., minimized=True)` nur wenn der Schalter gesetzt ist). Normaler Start bleibt unverändert
  sichtbar (bewusste frühere Entscheidung, siehe Kommentar bei `create_window`). James startet zum Testen nur mit
  `--minimiert` und testet den Wächter über Watsons lokale Schnittstelle, nicht über das Fenster.

**Freigegeben von Jim am 2026-12-03.**

## 4. Gewählter Weg und die Alternativen

| Weg | Was | Abwägung |
|---|---|---|
| A – nur Regeln | Muster (E-Mail, Telefon, IBAN …) + Namen aus Watsons Gedächtnis | schnell, durchschaubar; übersieht unbekannte Namen |
| **B – Regeln + kleines lokales Erkennungs-Modell** | wie A, dazu ein ONNX-Modell für Namen/Orte/Firmen | **gewählt (Jim, 2026-12-03)**: fängt auch unbekannte Namen, ~1 s, passt zur vorhandenen Technik |
| C – Microsoft Presidio | fertiges Rahmenwerk mit spaCy | viele schwere Abhängigkeiten, auf Windows ARM unsicher, Deutsch schwächer als B |

Eine lokale *schreibende* KI (Ollama o. ä.) wurde verworfen: auf diesem Laptop zu langsam und zu schwach.

## 5. Wie es funktioniert

### 5.1 Neuer Baustein `studio/waechter.py`

- `schuetzen(messages, sitzung) -> (gefilterte_messages, fund_liste)`
- `zuruecksetzen(text_oder_msg, sitzung) -> mit echten Werten`
- `bereit()`, `laden()`, `status()` – wie bei `bedeutung.py`.
- Eine **Sitzung** = ein Chat. Gleicher Wert → immer gleicher Platzhalter im ganzen Chat
  (`Jan Müller` bleibt `[PERSON_1]`, auch in Nachricht 20). Die Zuordnung wird mit dem Chat lokal gespeichert,
  damit spätere Antworten zurückübersetzt werden können.
- Nachtarbeit/Wartung/Team ohne Chat bekommen eine eigene, kurzlebige Sitzung.

### 5.2 Erkennung (zwei Stufen, beide offline)

1. **Regeln** (immer an, braucht kein Modell): E-Mail, Telefon (DE + international), IBAN/BIC, Kreditkarte
   (mit Prüfziffer), Postanschrift (Straße + Hausnr., PLZ + Ort), Geburtsdatum/Datum neben „geb.“,
   Steuer-ID, Sozialversicherungsnummer, Personalausweis-/Passnummer, KFZ-Kennzeichen, IP-Adresse, URLs mit Namen.
2. **Bekannte Namen:** Namen von Personen, die Watson aus Notizblock/Wissensbuch/Gesprächen kennt,
   inkl. Jims eigenem Namen aus der Einrichtung.
3. **Lokales Modell** für Personennamen, die nicht in 1–2 stecken.

**Was nicht geschützt wird (James' Entscheidung, damit Watson nützlich bleibt):** Städte, Länder und Firmennamen
allein sind keine persönlichen Daten – „Wetter in Berlin“ oder „Was macht Siemens?“ bleiben unverändert.
Orte werden nur als Teil einer Anschrift (Regeln) geschützt. Das Modell darf Firmen/Orte erkennen, sie werden
aber nicht ersetzt. Ausnahme per Einstellung: eigene Liste „immer schützen“ (z. B. Name der eigenen Firma).

Bei Überschneidungen gewinnt der längste Treffer. Varianten desselben Namens („Herr Müller“, „Jan“, „J. Müller“)
sollen möglichst auf denselben Platzhalter zeigen – einfache Regel genügt (Nachname-Abgleich), Perfektion nicht nötig.

### 5.3 Das Modell

Wahl beim Bauen nach **Messung**, Kriterien:
- läuft mit `onnxruntime` + `tokenizers` ohne PyTorch, auf ARM-CPU;
- erkennt deutsche (und möglichst englische) Personennamen zuverlässig;
- Download ≤ ~600 MB, Antwortzeit ≤ ~1 s für 2.000 Zeichen.

Kandidaten: ein mehrsprachiges BERT-NER-Modell als ONNX (einfach, z. B. aus der Xenova-/onnx-community-Reihe)
oder GLiNER-PII als ONNX (stärker bei PII, aber eigene Vor-/Nachbearbeitung nötig). Der Bauer misst beide
an der Testsammlung (Abschnitt 7) und nimmt das bessere, das die Kriterien erfüllt.

### 5.4 Hinweis auf besonders heikle Inhalte

Eine Wortliste (Krankheiten, Diagnosen, Religion, Gewerkschaft, sexuelle Orientierung, Vorstrafen …) erzeugt
**keinen** Platzhalter, sondern einen sichtbaren Hinweis: „⚠️ Dieser Text enthält vielleicht Gesundheitsdaten –
bitte prüfen.“ Bei Dokumenten erscheint er in der Vorschau.

### 5.5 Einbau an der Haupttür

In `brain_message()` vor dem Bauen des `payload` (und vor der ChatGPT-Weiche): Nachrichten schützen.
Nach der Antwort: `content` und alle `tool_calls[].function.arguments` zurücksetzen. Der Systemtext (Charakter,
Maßstab, Gedächtnis-Auszüge) wird ebenfalls gefiltert – dort stehen Jims Daten.
Die Token-Zählung (`tokens_zaehlen`) bleibt, bekommt aber nur Zahlen, nie Text.

### 5.6 Nebentüren

- **Websuche/YouTube/MCP-Werkzeuge, die ins Internet gehen:** Suchbegriffe und Argumente werden geprüft.
  Enthalten sie persönliche Daten, wird die Suche **ohne** diese Daten ausgeführt, und Watson sagt das.
  (Folge: „Suche nach Jan Müller“ geht nicht ungefragt ins Netz – gewollt.)
- Werkzeuge, die **lokal** arbeiten (Dateien, Bildschirm, Hände), bekommen die echten Werte.
- Liste, welches Werkzeug „ins Internet“ zählt, steht in `waechter.py` und ist leicht erweiterbar.

### 5.7 Was Jim sieht

- Unter jeder Antwort, wenn etwas geschützt wurde: **„🛡️ 3 persönliche Daten geschützt“** – aufklappbar:
  Liste „Jan Müller → [PERSON_1]“ und der Text, wie er wirklich rausging. Auch auf dem Handy.
- **Dokumente:** Beim Anhängen zeigt Watson zuerst die gefilterte Fassung (Platzhalter farbig markiert).
  Jim kann Stellen zusätzlich markieren („das auch schützen“) oder freigeben („das ist kein Name“) und klickt
  **„Senden“**. Ohne Klick geht nichts raus.
- Einstellungen: Wächter an/aus (Standard **an**; Ausschalten nur mit deutlicher Warnung),
  Liste „immer freigeben“ und Liste „immer schützen“ (z. B. Name der eigenen Firma oder eines Kunden).

### 5.8 Wenn der Wächter nicht kann

- Modell fehlt/lädt nicht: Regeln + bekannte Namen laufen weiter, und unter jeder Antwort steht
  „🛡️ eingeschränkt – Erkennungs-Modell fehlt“. Der Herzschlag meldet es morgens.
- Der Wächter selbst stürzt ab: Anfrage wird **nicht** gesendet; Jim bekommt eine klare Meldung mit der Wahl
  „Trotzdem ungeschützt senden“ (Anti-Ziel „stilles Durchlassen“).
- Fehlerbuch, Logs und Fehlermeldungen an die Wartung enthalten nur Platzhalter, nie echte Werte.

## 6. Ehrlichkeit nach außen

README (de/en) und die Datenschutz-Seite der Einrichtung bekommen einen Absatz: was der Wächter tut, dass er
nicht perfekt ist, und dass Arbeitgeber/Datenschutzbeauftragte ihn nicht als Rechtsgarantie sehen dürfen.

## 7. Prüfen, ob es funktioniert

- **Testsammlung** `studio/tests/waechter_beispiele/`: ~40 erfundene deutsche Texte (Briefe, Mails, Berichte,
  Notizen) mit markierten Soll-Treffern. Gemessen werden: gefunden / übersehen / zu viel geschützt.
  Ziel für die erste Version: ≥ 95 % der Regel-Daten (E-Mail, Telefon, IBAN …) und ≥ 85 % der Namen gefunden.
- Rundreise-Test: schützen → zurücksetzen ergibt exakt den Ursprungstext.
- Werkzeug-Test: ein `tool_call` mit `[EMAIL_1]` kommt beim Werkzeug als echte Adresse an.
- **Nachttest** (`selbsttest.py`): ein Beispielsatz wird gefiltert; schlägt das fehl, meldet der Herzschlag es.
- Geschwindigkeit gemessen auf Jims Laptop und im Bauplan-Ergebnis notiert.

## 8. Dem Bauer überlassen

- Modellwahl nach 5.3 (Messung entscheidet).
- Genaue Platzhalter-Schreibweise, solange sie für KIs eindeutig ist und KIs sie beim Umschreiben beibehalten
  (kurz testen; ein Satz im Systemtext „Platzhalter wie [PERSON_1] unverändert lassen“).
- Speicherort/Format der Zuordnungen (lokal, beim Chat; gern verschlüsselt über `tresor.py`, wenn einfach).
- Aussehen der Schild-Anzeige im Stil von `app.html`/`handy.html`.
- Übersetzungen der neuen Texte in `i18n.js`/`i18n_en.json`.

## 9. Danach (eigener Bauplan)

Word-Datei umschreiben lassen **im gleichen Layout**: Absatz für Absatz durch den Wächter zur KI, Platzhalter
zurück, Text in dieselben Absätze/Tabellenzellen von `python-docx` zurückschreiben, als neue Datei speichern.
