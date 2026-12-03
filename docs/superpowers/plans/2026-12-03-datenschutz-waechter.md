# Datenschutz-Wächter Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ein offline laufender Wächter in Watson ersetzt persönliche Daten vor jedem Senden an ein KI-Gehirn durch Platzhalter und setzt sie in der Antwort wieder ein.

**Architecture:** Neues Modul `waechter.py` (Regeln + bekannte Namen + lokales ONNX-NER-Modell nach dem Muster von `bedeutung.py`). Eingebaut an der einzigen Haupttür `brain_message()` und an den Nebentüren (Websuche, YouTube, Internet-Werkzeuge). Sitzung = Chat, Zuordnungen lokal als JSON pro Chat. Anzeige über die vorhandene `tools`-Liste (`🛡`-Einträge) in `app.html`/`handy.html`; Dokument-Vorschau mit Bestätigung.

**Tech Stack:** Python 3 (Watson-.venv), onnxruntime + tokenizers + huggingface_hub (schon vorhanden), pytest (nur zum Entwickeln), pywebview-Oberfläche (HTML/JS).

**Spec:** `C:\Users\jimme\Code\watson\docs\superpowers\specs\2026-12-03-datenschutz-waechter-design.md`

## Global Constraints

- Arbeitsordner: `C:\Users\jimme\AppData\Local\Programs\Watson` (im Folgenden `W\`). Der Klon `C:\Users\jimme\Code\watson` wird NICHT verändert (nur Spec/Plan liegen dort).
- Kein Git im Programmordner; statt „Commit“: Sicherung vor Beginn (Task 0) und am Ende Dateiliste der Änderungen (Task 9).
- Kein PyTorch, keine neuen schweren Abhängigkeiten. Neues Laufzeit-Paket nur `python-docx` (wird schon benutzt, fehlt in `requirements.txt`). pytest nur in die .venv, NICHT in `requirements.txt`.
- Python: `W\.venv\Scripts\python.exe`. Tests: `W\.venv\Scripts\python.exe -m pytest W\tests -q`.
- Platzhalter-Format: `[PERSON_1]`, `[EMAIL_1]`, `[TELEFON_1]`, `[IBAN_1]`, `[KARTE_1]`, `[ADRESSE_1]`, `[DATUM_1]`, `[ID_1]`, `[KENNZEICHEN_1]`, `[IP_1]`, `[FIRMA_1]` (nur für „immer schützen“-Liste).
- Städte, Länder, Firmennamen allein werden NICHT ersetzt; Orte nur als Teil einer Anschrift.
- Ziel-Erkennungsraten (Testsammlung): ≥ 95 % Regel-Daten, ≥ 85 % Namen. Geschwindigkeit ≤ ~1 s für 2.000 Zeichen.
- Wächter standardmäßig AN (`"waechter": true` in `DEFAULT_CONFIG`).
- Absturz des Wächters ⇒ nicht senden (Anti-Ziel „stilles Durchlassen“). Fehlendes Modell ⇒ Regeln laufen, Hinweis „🛡️ eingeschränkt – Erkennungs-Modell fehlt“.
- Nie echte Werte in Logs, Fehlerbuch, `tokens_zaehlen`, Wartungs-Fehlerberichte.
- Oberfläche: nie „100 % sicher“ behaupten.
- Handy-Modus von Jim: nichts darf sichtbar auf dem Laptop erscheinen. Watson zum Testen nur mit `--minimiert` starten.

## Review Focus

1. **Bilder (Bildschirmfoto/„Foto“-Knopf, `look_at_screen`)** können nicht gefiltert werden → bei aktivem Wächter vorher Hinweis + Bestätigung, sonst nicht senden. Test in Task 5.
2. **Platzhalter, die die KI leicht verändert** (`[Person_1]`, `[PERSON 1]`, `PERSON_1`) → trotzdem zurücksetzen. Test in Task 2.
3. **Werkzeug-Argumente als JSON-String** mit Platzhaltern (`tool_calls[].function.arguments`) → echte Werte, gültiges JSON (Anführungszeichen/Umlaute escapen). Test in Task 4.
4. **Nachrichten mit `content` als Liste** (Text-Teile + Bilder) und `content: None` → kein Absturz, Text-Teile gefiltert. Test in Task 4.
5. **Name als Teil eines anderen Wortes** („Mann“ in „Mannheim“, „Rose“ in „Rosenheim“) → nur ganze Wörter ersetzen. Test in Task 2.

---

### Task 0: Sicherung und Werkzeuge

**Files:** keine Code-Dateien.

- [ ] **Step 1: Sicherung** – `W\` ohne `.venv` und `__pycache__` kopieren nach `C:\Users\jimme\OneDrive\Watson-Sicherungen\vor-waechter-2026-12-03\`. Prüfen: Dateianzahl Quelle = Ziel.
- [ ] **Step 2: pytest installieren** – `W\uv.exe pip install --python W\.venv\Scripts\python.exe pytest`. Prüfen: `python -m pytest --version` läuft.
- [ ] **Step 3: python-docx prüfen** – `python -c "import docx"`; fehlt es: `uv pip install python-docx` und Zeile `python-docx==<installierte Version>` in `W\requirements.txt` ergänzen.
- [ ] **Step 4:** Ordner `W\tests\` mit `conftest.py`, das `W\` auf `sys.path` legt.

### Task 1: Regel-Erkennung

**Files:**
- Create: `W\waechter_regeln.py`
- Test: `W\tests\test_waechter_regeln.py`

**Interfaces:**
- Produces: `finde_regeln(text: str) -> list[Fund]` mit `Fund = namedtuple("Fund", "start ende art wert")`, `art` ∈ {`EMAIL`,`TELEFON`,`IBAN`,`KARTE`,`ADRESSE`,`DATUM`,`ID`,`KENNZEICHEN`,`IP`}. Sortiert nach `start`, ohne Überlappung (längster gewinnt).
- Produces: `finde_heikel(text: str) -> list[str]` – gefundene Kategorien aus {„Gesundheit“, „Religion“, „Gewerkschaft“, „Sexualität“, „Strafsachen“, „Herkunft“, „Politik“}.

- [ ] **Step 1: Tests schreiben**

```python
from waechter_regeln import finde_regeln, finde_heikel
def arten(t): return [(f.art, f.wert) for f in finde_regeln(t)]
def test_email(): assert arten("Mail an jan.mueller@firma.de bitte") == [("EMAIL", "jan.mueller@firma.de")]
def test_telefon(): assert ("TELEFON", "0171 2345678") in arten("Tel. 0171 2345678") and ("TELEFON", "+49 30 1234567") in arten("ruf +49 30 1234567 an")
def test_iban(): assert arten("IBAN DE89 3704 0044 0532 0130 00.") == [("IBAN", "DE89 3704 0044 0532 0130 00")]
def test_karte_nur_mit_pruefziffer(): assert arten("4111 1111 1111 1111") == [("KARTE", "4111 1111 1111 1111")] and arten("4111 1111 1111 1112") == []
def test_adresse(): assert ("ADRESSE", "Hauptstraße 12, 10115 Berlin") in arten("wohnt Hauptstraße 12, 10115 Berlin.")
def test_stadt_allein_nicht(): assert arten("Das Wetter in Berlin ist schön.") == []
def test_geburtsdatum(): assert ("DATUM", "03.04.1985") in arten("geb. 03.04.1985")
def test_normales_datum_nicht(): assert arten("Termin am 05.12.2026") == []
def test_steuer_id(): assert ("ID", "12 345 678 903") in arten("Steuer-ID 12 345 678 903")
def test_kennzeichen(): assert ("KENNZEICHEN", "B-AB 1234") in arten("Auto B-AB 1234")
def test_ip(): assert arten("Server 192.168.1.20") == [("IP", "192.168.1.20")]
def test_heikel(): assert "Gesundheit" in finde_heikel("Er hat Diabetes und war krankgeschrieben.")
```

- [ ] **Step 2:** `pytest tests\test_waechter_regeln.py -q` → FAIL (Modul fehlt).
- [ ] **Step 3: Implementieren** – reine Regex-Regeln; Karte mit Luhn-Prüfung; IBAN mit Mod-97-Prüfung; DATUM nur mit Signalwort davor (`geb.`, `geboren`, `Geburtsdatum`, `*`); ID mit Signalwort (`Steuer-ID`, `SV-Nr`, `Sozialversicherungsnummer`, `Ausweis`, `Pass`, `Personalnummer`); Adresse = Straße (Endung -straße/-str./-weg/-platz/-allee/-gasse/-ring/-damm o. eigenes Wort + „Straße“) + Hausnummer, optional + PLZ (5 Ziffern) + Ort. Heikel = Wortliste (Wortstämme, klein geschrieben).
- [ ] **Step 4:** Tests → PASS.

### Task 2: Platzhalter, Sitzung, Zurücksetzen

**Files:**
- Create: `W\waechter.py`
- Test: `W\tests\test_waechter_kern.py`

**Interfaces:**
- Consumes: `finde_regeln`, `finde_heikel`, `Fund` (Task 1).
- Produces:
  - `class Sitzung(name: str)` – `.zuordnung: dict[str, str]` (Platzhalter → Wert), `laden()`/`speichern()` als JSON in `pfade.DATEN / "waechter" / f"{name}.json"`; Name `"chat_<id>"` oder `"hintergrund"`.
  - `schuetze_text(text: str, sitzung: Sitzung, namen: list[str] = ()) -> tuple[str, list[tuple[str,str]]]` – gefilterter Text + Liste (Wert, Platzhalter) der neu/erneut benutzten Ersetzungen.
  - `zuruecksetzen(text: str, sitzung: Sitzung) -> str`.
  - `setze_namensquelle(fn: Callable[[], list[str]])`, `setze_listen(immer_frei: list[str], immer_schuetzen: list[str])`.

- [ ] **Step 1: Tests schreiben**

```python
import waechter as w
def s(): return w.Sitzung("test", speichern=False)
def test_gleicher_wert_gleicher_platzhalter():
    x = s(); a, _ = w.schuetze_text("Mail jan@x.de", x); b, _ = w.schuetze_text("nochmal jan@x.de", x)
    assert a == "Mail [EMAIL_1]" and b == "nochmal [EMAIL_1]"
def test_bekannte_namen(): t, f = w.schuetze_text("Gestern rief Jan Müller an.", s(), namen=["Jan Müller"]); assert t == "Gestern rief [PERSON_1] an."
def test_nachname_variante():
    x = s(); w.schuetze_text("Jan Müller", x, namen=["Jan Müller"]); t, _ = w.schuetze_text("Herr Müller kommt", x, namen=["Jan Müller"])
    assert t == "Herr [PERSON_1] kommt"
def test_ganze_woerter(): t, _ = w.schuetze_text("Fahrt nach Mannheim mit Mann", s(), namen=["Mann"]); assert "Mannheim" in t
def test_rundreise():
    x = s(); orig = "Jan Müller, jan@x.de, Tel. 0171 2345678"; t, _ = w.schuetze_text(orig, x, namen=["Jan Müller"])
    assert w.zuruecksetzen(t, x) == orig
def test_veraenderte_platzhalter():
    x = s(); w.schuetze_text("jan@x.de", x)
    for v in ["[EMAIL_1]", "[Email_1]", "[EMAIL 1]", "EMAIL_1", "[ EMAIL_1 ]"]: assert w.zuruecksetzen(f"an {v}.", x) == "an jan@x.de."
def test_immer_frei_und_schuetzen():
    w.setze_listen(immer_frei=["Jan Müller"], immer_schuetzen=["Firma Beispiel GmbH"])
    t, _ = w.schuetze_text("Jan Müller von Firma Beispiel GmbH", s(), namen=["Jan Müller"])
    w.setze_listen([], [])
    assert t == "Jan Müller von [FIRMA_1]"
def test_speichern_und_laden(tmp_path, monkeypatch):
    monkeypatch.setattr(w, "ORDNER", tmp_path); x = w.Sitzung("chat_7"); w.schuetze_text("jan@x.de", x); x.speichern()
    assert w.Sitzung("chat_7").zuordnung == {"[EMAIL_1]": "jan@x.de"}
```

- [ ] **Step 2:** Tests → FAIL.
- [ ] **Step 3: Implementieren.** Reihenfolge der Erkennung: immer-schützen-Liste → Regeln → bekannte Namen → Modell (Task 3, hier noch nicht) ; überlappende Treffer: längster gewinnt; immer-frei-Werte werden übersprungen. Nachname-Variante: steht `Vorname Nachname` schon in der Sitzung, wird der einzelne Nachname (≥ 3 Buchstaben, ganzes Wort) auf denselben Platzhalter abgebildet. Zurücksetzen per Regex `\[?\s*(PERSON|EMAIL|…)[ _](\d+)\s*\]?` ohne Groß-/Kleinschreibung; nur Platzhalter, die in der Sitzung existieren. `ORDNER = pfade.DATEN / "waechter"`.
- [ ] **Step 4:** Tests → PASS.

### Task 3: Lokales Erkennungs-Modell

**Files:**
- Create: `W\waechter_modell.py`
- Modify: `W\waechter.py` (Modell als 4. Quelle in `schuetze_text`)
- Test: `W\tests\test_waechter_modell.py`, `W\tests\waechter_beispiele\*.txt` + `W\tests\test_waechter_messung.py`

**Interfaces:**
- Produces: `laden() -> bool`, `bereit() -> bool`, `fehler() -> str | None`, `finde_personen(text: str) -> list[tuple[int, int, str]]` (start, ende, wert) – nur Personen (PER); ORG/LOC werden verworfen.
- Muster genau wie `bedeutung.py`: `hf_hub_download(..., local_files_only=True)` zuerst, sonst einmalig laden; `onnxruntime` CPU, `intra_op_num_threads=2`; Lock; Fehler merken statt werfen.

- [ ] **Step 1: Beispielsammlung** – 40 erfundene deutsche Texte (Briefe, Mails, Protokolle, Arztbrief-ähnlich, Kundenanfrage, Lebenslauf-Ausschnitt, Chat-Nachricht, englischer Text 5×). In jeder Datei Soll-Treffer als `{{PERSON:Jan Müller}}`-Markierung; der Test entfernt die Markierung und vergleicht.
- [ ] **Step 2: Tests schreiben**

```python
import waechter_modell as m
def test_findet_unbekannten_namen():
    assert m.laden(), m.fehler()
    assert [x[2] for x in m.finde_personen("Sehr geehrte Frau Kowalczyk, danke für Ihre Nachricht.")] == ["Kowalczyk"] or \
           any("Kowalczyk" in x[2] for x in m.finde_personen("Sehr geehrte Frau Kowalczyk, danke für Ihre Nachricht."))
def test_stadt_ist_keine_person(): assert m.finde_personen("Ich fahre nach Hamburg.") == []
def test_schnell():
    import time; t = time.time(); m.finde_personen("Max Mustermann schrieb. " * 80); assert time.time() - t < 1.5
```
`test_waechter_messung.py`: Namen-Trefferquote über alle Beispiele ≥ 0.85, Regel-Trefferquote ≥ 0.95; druckt Gefunden/Übersehen/Zu-viel.

- [ ] **Step 3:** Tests → FAIL.
- [ ] **Step 4: Implementieren** mit `Xenova/bert-base-multilingual-cased-ner-hrl`, Dateien `onnx/model_quantized.onnx`, `tokenizer.json`, `config.json` (Labels aus `id2label`). Token-Klassifikation → B-/I-PER zu Wortspannen zusammenfügen (Offsets aus `tokenizers`), Texte > 400 Tokens in überlappenden Stücken. Danach `schuetze_text` nutzt `finde_personen` als 4. Quelle.
- [ ] **Step 5:** Tests + Messung laufen lassen. Erreicht das Modell < 85 % Namen oder > 1,5 s: zum Vergleich `onnx-community/gliner_multi_pii-v1` (ONNX, Labels „person“) hinter derselben Schnittstelle messen und das bessere behalten. Ergebnis (Quoten, Zeit, Modell) als Kommentar oben in `waechter_modell.py` notieren.

### Task 4: Nachrichten schützen und Einbau an der Haupttür

**Files:**
- Modify: `W\waechter.py` (Nachrichten-Ebene + aktuelle Sitzung)
- Modify: `W\watson_studio.py` – `DEFAULT_CONFIG` (Z. 75 ff.), `brain_message` (Z. 329 ff.), `Api.chat` (Z. 1669 ff., Sitzung setzen; `tools`-Liste ergänzen), Systemtext-Hinweis in `build_system` (Z. 178)
- Test: `W\tests\test_waechter_nachrichten.py`

**Interfaces:**
- Produces:
  - `sitzung_setzen(name: str)` / `aktuelle_sitzung() -> Sitzung` (thread-lokal; Standard `"hintergrund"`).
  - `schuetze_nachrichten(messages: list[dict]) -> tuple[list[dict], Bericht]` – Kopie; filtert `content` (str oder Liste mit `{"type":"text"}`-Teilen), lässt `None` stehen; wirft `BildGesperrt`, wenn ein `image_url`-Teil enthalten ist und `erlaube_bilder()` nicht gesetzt ist.
  - `zuruecksetzen_nachricht(msg: dict) -> dict` – `content` und jedes `tool_calls[i]["function"]["arguments"]` (JSON-String: parsen, Werte rekursiv zurücksetzen, wieder `json.dumps(..., ensure_ascii=False)`).
  - `Bericht` mit `.ersetzungen: list[tuple[str,str]]`, `.heikel: list[str]`, `.eingeschraenkt: bool`; `bericht_text() -> list[str]` liefert die `🛡`-Zeilen für die Oberfläche und leert den gesammelten Bericht des Threads.
  - `aktiv(cfg) -> bool` (`cfg.get("waechter", True)`).
  - `erlaube_bilder()` Kontextmanager für einen einzelnen, bestätigten Bild-Aufruf.

- [ ] **Step 1: Tests schreiben**

```python
import json, waechter as w
def test_liste_und_none():
    msgs = [{"role":"system","content":"Nutzer: jan@x.de"},{"role":"assistant","content":None},
            {"role":"user","content":[{"type":"text","text":"an jan@x.de"}]}]
    out, b = w.schuetze_nachrichten(msgs)
    assert out[0]["content"] == "Nutzer: [EMAIL_1]" and out[1]["content"] is None and out[2]["content"][0]["text"] == "an [EMAIL_1]"
    assert msgs[0]["content"] == "Nutzer: jan@x.de"   # Original unverändert
def test_tool_argumente_zurueck():
    w.sitzung_setzen("t"); w.schuetze_nachrichten([{"role":"user","content":"jan@x.de"}])
    m = {"content":"ok","tool_calls":[{"function":{"name":"mail","arguments":json.dumps({"an":"[EMAIL_1]","text":"Grüße \"[EMAIL_1]\""})}}]}
    a = json.loads(w.zuruecksetzen_nachricht(m)["tool_calls"][0]["function"]["arguments"])
    assert a == {"an":"jan@x.de","text":"Grüße \"jan@x.de\""}
def test_bild_gesperrt():
    import pytest
    with pytest.raises(w.BildGesperrt): w.schuetze_nachrichten([{"role":"user","content":[{"type":"image_url","image_url":{"url":"data:..."}}]}])
    with w.erlaube_bilder(): w.schuetze_nachrichten([{"role":"user","content":[{"type":"image_url","image_url":{"url":"data:..."}}]}])
def test_bericht_text():
    w.sitzung_setzen("t2"); w.schuetze_nachrichten([{"role":"user","content":"a@b.de, c@d.de"}])
    z = w.bericht_text(); assert z[0].startswith("🛡") and "2" in z[0]
```

- [ ] **Step 2:** Tests → FAIL. **Step 3:** In `waechter.py` implementieren. **Step 4:** Tests → PASS.
- [ ] **Step 5: Einbau in `brain_message`** (ganz am Anfang, vor der ChatGPT-Weiche): wenn `waechter.aktiv(load_config())`: `messages, _ = waechter.schuetze_nachrichten(messages)`; jede andere Ausnahme des Wächters → `RuntimeError("🛡️ Der Datenschutz-Wächter konnte die Nachricht nicht prüfen – sie wurde NICHT gesendet. …")`. Vor jedem `return msg, …`: `msg = waechter.zuruecksetzen_nachricht(msg)`. `tokens_zaehlen` unverändert (bekommt nur Längen).
- [ ] **Step 6: `DEFAULT_CONFIG`** um `"waechter": True, "waechter_frei": [], "waechter_schuetzen": []` ergänzen; beim Start `waechter.setze_listen(...)` und `waechter.setze_namensquelle(...)` (Namen aus Notizblock/Wissensbuch über `MEM` + `charakter.nutzer`), Modell im Hintergrund-Thread laden wie `bedeutung`.
- [ ] **Step 7: `Api.chat`**: nach Bestimmen von `chat_id` `waechter.sitzung_setzen(f"chat_{chat_id}")`; am Ende `tools + waechter.bericht_text()` an `_fertig` geben; Sitzung speichern. Gleiches im Hintergrund-Auftrags-Pfad (`_hintergrund_ausfuehren`) mit derselben Chat-Sitzung.
- [ ] **Step 8: `build_system`**: Satz anhängen, wenn Wächter an: „Platzhalter wie [PERSON_1] oder [EMAIL_1] stehen für geschützte persönliche Daten. Übernimm sie unverändert und frage nicht nach den echten Werten.“
- [ ] **Step 9:** Alle Tests → PASS; `python -c "import watson_studio"` ohne Fehler (nur Import-Prüfung, öffnet kein Fenster – vorher prüfen, dass das Fenster erst unter `if __name__ == "__main__"` entsteht; sonst nur `python -m py_compile`).

### Task 5: Bilder, Nebentüren, Fehlerberichte

**Files:**
- Modify: `W\watson_studio.py` (`look_at_screen` Z. ~830, Foto-Zweig in `Api.chat`)
- Modify: `W\suche.py` (`suchen`, Z. 45), `W\youtube.py`, `W\mcp_hub.py` bzw. Werkzeug-Ausführung in `watson_studio.py` (wo MCP-/n8n-Werkzeuge mit Internet aufgerufen werden), `W\fehlerbuch.py`, `W\wartung.py` (Fehlertext vor dem Senden)
- Modify: `W\waechter.py` (`INTERNET_WERKZEUGE: set[str]`, `pruefe_suchbegriff(text) -> tuple[str, bool]`)
- Test: `W\tests\test_waechter_nebentueren.py`

- [ ] **Step 1: Tests**

```python
import waechter as w
def test_suchbegriff_ohne_person(): t, geaendert = w.pruefe_suchbegriff("Telefonnummer von Jan Müller", namen=["Jan Müller"]); assert "Jan Müller" not in t and geaendert
def test_suchbegriff_neutral(): assert w.pruefe_suchbegriff("Wetter Berlin morgen") == ("Wetter Berlin morgen", False)
def test_internet_werkzeuge(): assert {"web_suche", "youtube", "fetch"} <= w.INTERNET_WERKZEUGE
```
(Werkzeugnamen beim Bauen an die echten Namen in `watson_studio.py`/`mcp-vorlage.json` anpassen.)

- [ ] **Step 2–4:** FAIL → implementieren → PASS. Suchbegriffe mit persönlichen Daten: Daten entfernen (nicht Platzhalter einsetzen), Suche läuft, `🛡 Suchbegriff ohne persönliche Daten gesucht` in den Bericht.
- [ ] **Step 5: Bilder** – Foto-Knopf/`look_at_screen` bei aktivem Wächter: Rückgabe an die Oberfläche `{"bestaetigen_bild": True, ...}` statt Senden; erst ein zweiter Aufruf mit `bild_ok: True` läuft in `with waechter.erlaube_bilder():`. Text-Bildschirmlesen (`read_screen`) geht normal durch den Text-Filter.
- [ ] **Step 6: Fehlerberichte** – Texte, die `fehlerbuch`/`wartung` an Gehirne geben, laufen ohnehin durch `brain_message`; zusätzlich vor dem Speichern in Logs `waechter.schuetze_text(..., Sitzung("hintergrund"))` nur für Fehlerbuch-Einträge, die Nutzertext enthalten.

### Task 6: Anzeige im Gespräch (Laptop + Handy)

**Files:**
- Modify: `W\app.html` (`toolNote`, Z. 2045), `W\handy.html` (entsprechende Stelle), `W\i18n.js`, `W\i18n_en.json`

- [ ] **Step 1:** `toolNote`: Einträge, die mit `🛡` beginnen, in eigenen `<details class="schritte">` mit `<summary>` = erste `🛡`-Zeile (z. B. „🛡️ 3 persönliche Daten geschützt“) und Liste der Ersetzungen „Jan Müller → [PERSON_1]“; Zeilen mit `⚠` aus dem Wächter (heikel/eingeschränkt) wie bisherige Warnungen immer sichtbar. Nicht in die Werkzeug-Zählung.
- [ ] **Step 2:** Gleiches in `handy.html`.
- [ ] **Step 3:** Prüfung ohne Fenster: in einem Node-Skript `toolNote`-Logik nicht nötig – stattdessen Task 8 (echter Durchlauf über die API) prüft, dass `tools` die `🛡`-Zeilen enthält; HTML-Änderung per Sichtprüfung des Codes.

### Task 7: Dokument-Vorschau mit Bestätigung + Einstellungen

**Files:**
- Modify: `W\watson_studio.py` – neue `Api`-Methoden; `W\app.html` (`dateienEinlesen`, Z. 2783; Einstellungs-Seite); `W\handy.py` (Datei-Upload Z. ~938) + `W\handy.html`
- Test: `W\tests\test_waechter_vorschau.py`

**Interfaces:**
- Produces: `Api.waechter_vorschau(text: str, chat_id: int | None) -> {"text": str, "ersetzungen": [[wert, platzhalter]], "heikel": [str]}`; `Api.waechter_listen(frei: list[str] | None, schuetzen: list[str] | None) -> {"frei": [...], "schuetzen": [...]}` (speichert in Config); `Api.waechter_setzen(an: bool) -> {"an": bool}`.

- [ ] **Step 1: Test** (Funktion ohne Fenster aufrufbar, Logik in `waechter.vorschau(text, sitzung)`):

```python
import waechter as w
def test_vorschau():
    r = w.vorschau("Hallo Jan Müller, Diagnose Diabetes.", w.Sitzung("v", speichern=False), namen=["Jan Müller"])
    assert r["text"] == "Hallo [PERSON_1], Diagnose Diabetes." and r["ersetzungen"] == [["Jan Müller", "[PERSON_1]"]] and "Gesundheit" in r["heikel"]
```
- [ ] **Step 2–4:** FAIL → implementieren → PASS.
- [ ] **Step 5: `app.html`** – nach dem Einlesen und vor `aktivDokument = …`: bei aktivem Wächter Dialog mit gefiltertem Text (Platzhalter farbig), Heikel-Hinweis, Feld „Auch schützen: …“ / „Freigeben: …“ (ruft `waechter_listen` und dann erneut `waechter_vorschau`), Knöpfe **„Senden“** / „Abbrechen“. Nur „Senden“ setzt `aktivDokument`.
- [ ] **Step 6: Handy** – Upload-Antwort von `handy.py` enthält `vorschau`; `handy.html` zeigt sie mit „Senden“/„Abbrechen“.
- [ ] **Step 7: Einstellungen** – Schalter „🛡️ Datenschutz-Wächter“ (Ausschalten nur nach Bestätigungsdialog mit Warnung), zwei Listenfelder. Texte in `i18n`. Formulierung nie „100 % sicher“.

### Task 8: Startschalter, Nachttest, Ehrlichkeit, Gesamtprüfung

**Files:**
- Modify: `W\watson_studio.py` (Z. 3280 `create_window`), `W\selbsttest.py`, `W\README`-Texte → im Klon erst beim Hochladen; hier nur `W\einrichtung.py` Datenschutz-Hinweis

- [ ] **Step 1: `--minimiert`** – `minimized="--minimiert" in sys.argv`, `maximized=not …`; Kommentar zur bewussten Entscheidung bleibt.
- [ ] **Step 2: Nachttest** – in `selbsttest.py` Prüfung „Datenschutz-Wächter“: `schuetze_text("Mail an test@example.de", Sitzung("selbsttest", speichern=False))` enthält `[EMAIL_1]`, Rundreise stimmt, `waechter_modell.bereit()`; Fehlschlag wird wie andere Prüfungen gemeldet.
- [ ] **Step 3: Datenschutz-Hinweis** in `einrichtung.py` ergänzen (was der Wächter tut, nicht perfekt, keine Rechtsgarantie).
- [ ] **Step 4: Gesamtprüfung** – alle Tests grün; Messung notiert. Watson (falls er läuft) beenden, mit `pythonw.exe watson_studio.py --minimiert` starten (Fenster darf nicht sichtbar werden; Jim im Handy-Modus vorher fragen), über die lokale API (`handy.py`-Server bzw. `Api.chat` über Python) eine Testnachricht „Schreib eine kurze Mail an Jan Müller, jan@x.de“ senden; prüfen: Antwort enthält „jan@x.de“, `tools` enthält `🛡`-Zeile, Anfrage-Log/`tokens` ohne echte Werte.

### Task 9: Abschluss

- [ ] **Step 1:** Liste aller geänderten/neuen Dateien im Programmordner (Vergleich mit Sicherung) in `C:\Users\jimme\Code\watson\docs\superpowers\plans\2026-12-03-datenschutz-waechter-AENDERUNGEN.md` schreiben – Grundlage für das spätere Hochladen.
- [ ] **Step 2:** Spec-Abdeckung prüfen (Abschnitte 5.1–5.8, 6, 7) und Ergebnis an Jim melden, inklusive Trefferquoten und was nicht erreicht wurde.
