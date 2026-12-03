"""
Datenschutz-Wächter für Watson (seit 03.12.2026).

Bevor Watson etwas an ein KI-Gehirn im Internet schickt, ersetzt der Wächter persönliche Daten durch Platzhalter
(„Jan Müller“ -> [PERSON_1], „jan@firma.de“ -> [EMAIL_1]). Die Zuordnung bleibt NUR auf diesem Laptop.
Kommt die Antwort zurück, setzt er die echten Werte wieder ein – auch in Werkzeug-Aufträgen.

Erkennung, alles offline:
  1. Liste „immer schützen“ (Einstellungen)
  2. feste Regeln (waechter_regeln.py): E-Mail, Telefon, IBAN, Anschrift …
  3. Namen, die Watson schon kennt (Gedächtnis, eigener Name)
  4. kleines lokales Erkennungs-Modell für unbekannte Namen (waechter_modell.py)
Der Wächter ist nicht perfekt. Er senkt das Risiko stark, ist aber keine Rechtsgarantie.
"""
import json
import re
import threading

import pfade
import waechter_regeln
from waechter_regeln import Fund, ohne_ueberlappung

ORDNER = pfade.DATEN / "waechter"
ARTEN = ("PERSON", "EMAIL", "TELEFON", "IBAN", "KARTE", "ADRESSE", "DATUM", "ID", "KENNZEICHEN", "IP", "FIRMA")
_W = r"0-9A-Za-zÄÖÜäöüß_"
_PLATZ = re.compile(
    rf"\[\s*({'|'.join(ARTEN)})[ _](\d+)\s*\]|(?<![{_W}\[])({'|'.join(ARTEN)})_(\d+)(?![{_W}])", re.I)

_listen = {"frei": [], "schuetzen": []}
_namensquelle = [None]
_assistent = ["Watson"]          # der Name des Assistenten selbst ist kein schützenswerter Personenname


def setze_assistent(name):
    _assistent[0] = (name or "Watson").strip() or "Watson"


def setze_listen(immer_frei=(), immer_schuetzen=()):
    _listen["frei"] = [x.strip() for x in (immer_frei or []) if x and x.strip()]
    _listen["schuetzen"] = [x.strip() for x in (immer_schuetzen or []) if x and x.strip()]


def setze_namensquelle(fn):
    """fn() -> Liste bekannter Personennamen (z. B. aus Watsons Gedächtnis). None = keine."""
    _namensquelle[0] = fn


def _bekannte_namen():
    fn = _namensquelle[0]
    if not fn:
        return []
    try:
        return [n for n in (fn() or []) if n and len(n.strip()) >= 3]
    except Exception:
        return []


class Sitzung:
    """Zuordnung Platzhalter <-> echter Wert für ein Gespräch. Liegt nur lokal in DATEN/waechter/<name>.json."""

    def __init__(self, name, speichern=True):
        self.name = re.sub(r"[^\w-]", "_", str(name))
        self._dauerhaft = speichern
        self.zuordnung = {}
        self._lock = threading.Lock()
        if speichern:
            try:
                self.zuordnung = json.loads((ORDNER / f"{self.name}.json").read_text(encoding="utf-8"))
            except Exception:
                self.zuordnung = {}

    def speichern(self):
        if not self._dauerhaft:
            return
        with self._lock:
            ORDNER.mkdir(parents=True, exist_ok=True)
            (ORDNER / f"{self.name}.json").write_text(json.dumps(self.zuordnung, ensure_ascii=False, indent=1),
                                                     encoding="utf-8")

    def platzhalter(self, art, wert):
        """Gleicher Wert -> immer derselbe Platzhalter. Neuer Wert -> nächste freie Nummer seiner Art."""
        with self._lock:
            for p, w in self.zuordnung.items():
                if w == wert and p.startswith(f"[{art}_"):
                    return p
            n = 1 + sum(1 for p in self.zuordnung if p.startswith(f"[{art}_"))
            p = f"[{art}_{n}]"
            self.zuordnung[p] = wert
            return p

    def personen(self):
        return [(p, w) for p, w in self.zuordnung.items() if p.startswith("[PERSON_")]


def _wort_treffer(text, wert, art):
    muster = rf"(?<![{_W}]){re.escape(wert)}(?![{_W}])"
    return [Fund(m.start(), m.end(), art, m.group()) for m in re.finditer(muster, text)]


def _modell_personen(text):
    try:
        import waechter_modell
        if not waechter_modell.bereit():
            return []
        return [Fund(a, e, "PERSON", w) for a, e, w in waechter_modell.finde_personen(text)]
    except Exception:
        return []


def finde(text, sitzung, namen=()):
    """Alle Fundstellen (ohne Überlappung) – ohne etwas zu ersetzen."""
    funde = []
    for wert in _listen["schuetzen"]:
        funde += _wort_treffer(text, wert, "FIRMA")
    funde += waechter_regeln.finde_regeln(text)
    alle_namen = list(namen or []) + _bekannte_namen()
    # Nachnamen bekannter / schon geschützter Personen zeigen auf denselben Platzhalter („Herr Müller“)
    for n in set(alle_namen + [w for _, w in sitzung.personen()]):
        funde += _wort_treffer(text, n, "PERSON")
        teile = n.split()
        if len(teile) >= 2 and len(teile[-1]) >= 3:
            funde += [Fund(f.start, f.ende, "PERSON:" + n, f.wert) for f in _wort_treffer(text, teile[-1], "PERSON")]
    funde += _modell_personen(text)
    frei = set(_listen["frei"]) | {_assistent[0], "Watson"}
    return [f for f in ohne_ueberlappung(funde) if f.wert not in frei]


def schuetze_text(text, sitzung, namen=()):
    """-> (Text mit Platzhaltern, [(echter Wert, Platzhalter), …] in Reihenfolge des Auftretens)."""
    if not text:
        return text, []
    teile, ersetzt, pos = [], [], 0
    for f in finde(text, sitzung, namen):
        if f.art.startswith("PERSON:"):              # Nachname -> Platzhalter des ganzen Namens
            p = sitzung.platzhalter("PERSON", f.art.split(":", 1)[1])
        else:
            p = sitzung.platzhalter(f.art, f.wert)
        teile += [text[pos:f.start], p]
        pos = f.ende
        if (f.wert, p) not in ersetzt:
            ersetzt.append((f.wert, p))
    teile.append(text[pos:])
    return "".join(teile), ersetzt


def zuruecksetzen(text, sitzung):
    """Platzhalter -> echte Werte. Auch leicht veränderte Schreibweisen ([Email_1], [EMAIL 1], EMAIL_1)."""
    if not text or not sitzung.zuordnung:
        return text

    def ersetze(m):
        art, nr = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        return sitzung.zuordnung.get(f"[{art.upper()}_{int(nr)}]", m.group())
    return _PLATZ.sub(ersetze, text)


# ---------------------------------------------------------------------------------------------------------------
# Nachrichten-Ebene: so benutzt Watson den Wächter an seiner Tür nach draußen (brain_message)
# ---------------------------------------------------------------------------------------------------------------
import contextlib
import copy

_ort = threading.local()          # pro Thread: aktuelle Sitzung, gesammelter Bericht, Bild-Erlaubnis


class BildGesperrt(Exception):
    """Ein Bild kann der Wächter nicht prüfen – es wird nur nach ausdrücklicher Bestätigung gesendet."""


def aktiv(cfg):
    return bool((cfg or {}).get("waechter", True))


def sitzung_setzen(name, speichern=True):
    _ort.sitzung = Sitzung(name, speichern=speichern)
    return _ort.sitzung


def aktuelle_sitzung():
    if getattr(_ort, "sitzung", None) is None:
        _ort.sitzung = Sitzung("hintergrund")
    return _ort.sitzung


@contextlib.contextmanager
def erlaube_bilder():
    _ort.bilder = True
    try:
        yield
    finally:
        _ort.bilder = False


def _bericht():
    if getattr(_ort, "bericht", None) is None:
        _ort.bericht = {"ersetzt": [], "heikel": [], "eingeschraenkt": False}
    return _ort.bericht


def _modell_bereit():
    try:
        import waechter_modell
        return waechter_modell.bereit() or waechter_modell.laden()
    except Exception:
        return False


def _schuetze_wert(wert, sitzung, b):
    """Schützt Text oder (bei Werkzeug-Argumenten) alle Texte in einer JSON-Struktur."""
    if isinstance(wert, str):
        t, ersetzt = schuetze_text(wert, sitzung)
        for e in ersetzt:
            if e not in b["ersetzt"]:
                b["ersetzt"].append(e)
        return t
    if isinstance(wert, list):
        return [_schuetze_wert(x, sitzung, b) for x in wert]
    if isinstance(wert, dict):
        return {k: _schuetze_wert(v, sitzung, b) for k, v in wert.items()}
    return wert


def _json_text(argumente, fn):
    """Werkzeug-Argumente (JSON-Text) mit fn auf allen Texten bearbeiten; kaputtes JSON als Ganzes."""
    try:
        return json.dumps(fn(json.loads(argumente)), ensure_ascii=False)
    except Exception:
        return fn(argumente)


def schuetze_nachrichten(messages):
    """-> (geschützte Kopie der Nachrichten, Bericht). Das Original bleibt unverändert.
    Wirft BildGesperrt, wenn ein Bild dabei ist und es nicht ausdrücklich erlaubt wurde."""
    sitzung, b = aktuelle_sitzung(), _bericht()
    if not _modell_bereit():
        b["eingeschraenkt"] = True
    out = copy.deepcopy(messages)
    for m in out:
        inhalt = m.get("content")
        if isinstance(inhalt, str):
            if m.get("role") == "user":
                b["heikel"] += [k for k in waechter_regeln.finde_heikel(inhalt) if k not in b["heikel"]]
            m["content"] = _schuetze_wert(inhalt, sitzung, b)
        elif isinstance(inhalt, list):
            for teil in inhalt:
                if teil.get("type") in ("image_url", "input_image", "image") and not getattr(_ort, "bilder", False):
                    raise BildGesperrt("Bilder kann der Datenschutz-Wächter nicht prüfen.")
                if isinstance(teil.get("text"), str):
                    if m.get("role") == "user":
                        b["heikel"] += [k for k in waechter_regeln.finde_heikel(teil["text"]) if k not in b["heikel"]]
                    teil["text"] = _schuetze_wert(teil["text"], sitzung, b)
        for tc in m.get("tool_calls") or []:
            f = tc.get("function") or {}
            if isinstance(f.get("arguments"), str):
                f["arguments"] = _json_text(f["arguments"], lambda x: _schuetze_wert(x, sitzung, b))
    sitzung.speichern()
    return out, b


def _zurueck_wert(wert, sitzung):
    if isinstance(wert, str):
        return zuruecksetzen(wert, sitzung)
    if isinstance(wert, list):
        return [_zurueck_wert(x, sitzung) for x in wert]
    if isinstance(wert, dict):
        return {k: _zurueck_wert(v, sitzung) for k, v in wert.items()}
    return wert


def zuruecksetzen_nachricht(msg):
    """Antwort eines Gehirns: Platzhalter im Text und in allen Werkzeug-Argumenten -> echte Werte."""
    sitzung = aktuelle_sitzung()
    if not isinstance(msg, dict):
        return msg
    msg = dict(msg)
    if isinstance(msg.get("content"), str):
        msg["content"] = zuruecksetzen(msg["content"], sitzung)
    neu = []
    for tc in msg.get("tool_calls") or []:
        tc = copy.deepcopy(tc)
        f = tc.get("function") or {}
        if isinstance(f.get("arguments"), str):
            f["arguments"] = _json_text(f["arguments"], lambda x: _zurueck_wert(x, sitzung))
        neu.append(tc)
    if msg.get("tool_calls"):
        msg["tool_calls"] = neu
    return msg


def bericht_text():
    """Zeilen für die Oberfläche (beginnen mit 🛡 bzw. ⚠) und Bericht leeren."""
    b, _ort.bericht = _bericht(), None
    zeilen = []
    if b["ersetzt"]:
        n = len(b["ersetzt"])
        zeilen.append(f"🛡️ {n} persönliche {'Angabe' if n == 1 else 'Angaben'} geschützt")
        zeilen += [f"🛡 {wert} → {platz}" for wert, platz in b["ersetzt"]]
    if b.get("suche"):
        zeilen.append("🛡 Suchbegriff ohne persönliche Daten ins Internet geschickt")
        if not b["ersetzt"]:
            zeilen.insert(0, "🛡️ Suche geschützt")
    if b["heikel"]:
        zeilen.append("⚠ 🛡️ Hinweis: Der Text enthält vielleicht besonders geschützte Daten ("
                      + ", ".join(b["heikel"]) + ") – bitte selbst prüfen.")
    if b["eingeschraenkt"]:
        zeilen.append("⚠ 🛡️ Wächter eingeschränkt – das Erkennungs-Modell für Namen fehlt. "
                      "E-Mail, Telefon, IBAN usw. werden trotzdem geschützt.")
    return zeilen


# ---------------------------------------------------------------------------------------------------------------
# Nebentüren: Werkzeuge, die selbst ins Internet gehen (Websuche, Seiten abrufen, YouTube)
# ---------------------------------------------------------------------------------------------------------------
INTERNET_WERKZEUGE = {"watson__internet_suchen", "watson__youtube_lesen"}


def ist_internet_werkzeug(name):
    return name in INTERNET_WERKZEUGE or str(name).endswith("__fetch")


def pruefe_suchbegriff(text, namen=()):
    """Suchbegriffe gehen an eine Suchmaschine: persönliche Daten werden ENTFERNT (ein Platzhalter nützt dort
    nichts). -> (bereinigter Suchbegriff, ob etwas entfernt wurde)."""
    if not text:
        return text, False
    funde = finde(text, aktuelle_sitzung(), namen)
    if not funde:
        return text, False
    teile, pos = [], 0
    for f in funde:
        teile.append(text[pos:f.start])
        pos = f.ende
    teile.append(text[pos:])
    sauber = re.sub(r"\s{2,}", " ", "".join(teile)).strip(" ,;:-")
    _bericht()["suche"] = True
    return sauber, True


def pruefe_url(url):
    """Enthält eine Internet-Adresse persönliche Daten (z. B. E-Mail im Link)? -> Fehlertext oder None."""
    if url and waechter_regeln.finde_regeln(url):
        return ("FEHLER: Der Datenschutz-Wächter hat diese Adresse nicht abgerufen – sie enthält persönliche Daten "
                "(z. B. E-Mail oder Telefonnummer). Bitte ohne diese Daten suchen.")
    return None


def vorschau(text, sitzung, namen=()):
    """Für Dokumente: so ginge der Text raus. -> {"text", "ersetzungen": [[Wert, Platzhalter]], "heikel": [...]}"""
    t, ersetzt = schuetze_text(text or "", sitzung, namen)
    return {"text": t, "ersetzungen": [[a, b] for a, b in ersetzt], "heikel": waechter_regeln.finde_heikel(text)}
