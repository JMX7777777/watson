"""
Datenschutz-Wächter, Stufe 1: feste Regeln (ohne KI, ohne Internet).

Findet persönliche Daten, die man an ihrer Form erkennt: E-Mail, Telefon, IBAN, Kreditkarte (mit Prüfziffer),
Anschrift, Geburtsdatum, Ausweis-/Steuer-/Versicherungsnummern, KFZ-Kennzeichen, IP-Adressen.
Städte, Firmen oder normale Termine allein sind KEINE persönlichen Daten und bleiben stehen.

`finde_heikel` sucht zusätzlich nach Wörtern aus den „besonderen Kategorien“ der DSGVO (Gesundheit, Religion …).
Daraus wird kein Platzhalter, nur ein Hinweis an den Nutzer.
"""
import re
from collections import namedtuple

Fund = namedtuple("Fund", "start ende art wert")

_B = r"A-Za-zÄÖÜäöüß"          # Buchstaben inkl. Umlaute

EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b")
KARTE = re.compile(r"(?<![\d])(?:\d[ -]?){12,18}\d(?![\d])")
TELEFON = re.compile(r"(?<![\w+])(?:\+\d{1,3}|0)(?:[ /-]?\(?\d+\)?){1,6}(?![\d])")
STRASSE_ENDUNG = r"(?:straße|strasse|str\.|weg|platz|allee|gasse|ring|damm|ufer|chaussee|steig|pfad|markt|hof)"
ADRESSE = re.compile(
    rf"(?:\b(?:Am|An der|An den|Im|In der|In den|Auf der|Auf dem|Zum|Zur|Unter den)\s)?"
    rf"(?:\b[A-ZÄÖÜ][{_B}-]*{STRASSE_ENDUNG}"                                            # Hauptstraße, Lindenweg
    rf"|\b[A-ZÄÖÜ][{_B}-]*\s(?:Straße|Strasse|Str\.|Weg|Platz|Allee|Ring|Damm|Gasse|Ufer))"  # Berliner Straße
    rf"\s+\d{{1,4}}\s?[a-zA-Z]?\b"
    rf"(?:,?\s+\d{{5}}\s+[A-ZÄÖÜ][{_B}-]+)?"
)
DATUM = re.compile(r"(?:\bgeb\.|\bgeboren(?:\s+am)?|\bGeburtsdatum:?|\bGeburtstag:?|\bGeb\.-?Datum:?|\*)\s*"
                   r"(\d{1,2}\.\s?\d{1,2}\.\s?\d{2,4})", re.I)
ID = re.compile(r"\b(?:Steuer-?ID|Steuer-?Identifikationsnummer|Steuer-?Nr\.?|Steuernummer|SV-?Nr\.?|SV-?Nummer|"
                r"Sozialversicherungs-?nummer|Rentenversicherungs-?nummer|Versicherten-?nummer|"
                r"Personalausweis(?:-?nummer)?|Ausweis(?:-?nummer|-Nr\.?)?|Reisepass(?:-?nummer)?|Pass(?:-?nummer|-Nr\.?)|"
                r"Personal-?nummer|Kunden-?nummer|Mitglieds-?nummer|Patienten-?nummer)"
                r"(?:\s*(?:ist|lautet|Nr\.?))?\s*:?\s*([A-Z0-9](?:[ /-]?[A-Z0-9]){5,19})", re.I)
KENNZEICHEN = re.compile(r"\b[A-ZÄÖÜ]{1,3}[- ][A-Z]{1,2} ?\d{1,4}[EH]?\b")
IP = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")


def _luhn(ziffern):
    s, doppelt = 0, False
    for c in reversed(ziffern):
        d = int(c)
        if doppelt:
            d = d * 2 - 9 if d > 4 else d * 2
        s, doppelt = s + d, not doppelt
    return s % 10 == 0


def _iban_ok(wert):
    w = wert.replace(" ", "")
    if not 15 <= len(w) <= 34:
        return False
    w = w[4:] + w[:4]
    return int("".join(str(int(c, 36)) for c in w)) % 97 == 1


def _alle(text):
    for m in EMAIL.finditer(text):
        yield Fund(m.start(), m.end(), "EMAIL", m.group())
    for m in IBAN.finditer(text):
        if _iban_ok(m.group()):
            yield Fund(m.start(), m.end(), "IBAN", m.group())
    for m in KARTE.finditer(text):
        z = re.sub(r"\D", "", m.group())
        if 13 <= len(z) <= 19 and _luhn(z):
            yield Fund(m.start(), m.end(), "KARTE", m.group())
    for m in TELEFON.finditer(text):
        z = re.sub(r"\D", "", m.group())
        if 7 <= len(z) <= 15:
            yield Fund(m.start(), m.end(), "TELEFON", m.group().rstrip(" /-"))
    for m in ADRESSE.finditer(text):
        yield Fund(m.start(), m.end(), "ADRESSE", m.group())
    for m in DATUM.finditer(text):
        yield Fund(m.start(1), m.end(1), "DATUM", m.group(1))
    for m in ID.finditer(text):
        if re.search(r"\d", m.group(1)):
            yield Fund(m.start(1), m.end(1), "ID", m.group(1).strip())
    for m in KENNZEICHEN.finditer(text):
        yield Fund(m.start(), m.end(), "KENNZEICHEN", m.group())
    for m in IP.finditer(text):
        yield Fund(m.start(), m.end(), "IP", m.group())


def ohne_ueberlappung(funde):
    """Überlappen sich Treffer, gewinnt der längste. Ergebnis nach Position sortiert."""
    gewaehlt = []
    for f in sorted(funde, key=lambda f: (-(f.ende - f.start), f.start)):
        if all(f.ende <= g.start or f.start >= g.ende for g in gewaehlt):
            gewaehlt.append(f)
    return sorted(gewaehlt, key=lambda f: f.start)


def finde_regeln(text):
    """Alle Regel-Treffer im Text (Fund-Liste, sortiert, ohne Überlappung)."""
    if not text:
        return []
    funde = []
    for f in _alle(text):
        # Wert ohne Leerzeichen am Rand, Position passend dazu
        roh = text[f.start:f.ende]
        links = len(roh) - len(roh.lstrip())
        wert = roh.strip().rstrip(" /-")
        funde.append(Fund(f.start + links, f.start + links + len(wert), f.art, wert))
    return ohne_ueberlappung(funde)


HEIKEL = {
    "Gesundheit": ("diabetes", "krebs", "tumor", "depression", "diagnose", "krank", "therapie", "psych",
                   "medikament", "behinderung", "schwanger", "hiv", "aids", "burnout", "demenz", "epilepsie",
                   "sucht", "alkoholiker", "arztbrief", "befund", "hörgerät", "rollstuhl", "reha", "klinik"),
    "Religion": ("religion", "muslim", "jüdisch", "konfession", "kirchenaustritt", "atheist", "katholisch",
                 "evangelisch", "glaubensgemeinschaft"),
    "Gewerkschaft": ("gewerkschaft", "verdi", "ig metall"),
    "Sexualität": ("homosexuell", "schwul", "lesbisch", "bisexuell", "transgender", "sexuelle orientierung"),
    "Strafsachen": ("vorstraf", "straftat", "verurteilt", "haftstrafe", "bewährungsstrafe", "ermittlungsverfahren",
                    "führungszeugnis"),
    "Herkunft": ("ethnisch", "hautfarbe", "migrationshintergrund"),
    "Politik": ("parteimitglied", "parteizugehörigkeit", "politische einstellung", "politische meinung"),
    "Biometrie/Genetik": ("fingerabdruck", "genetisch", "erbkrankheit", "biometrisch"),
}


def finde_heikel(text):
    """Kategorien besonders geschützter Daten, auf die der Text hindeutet (nur Hinweis, keine Garantie)."""
    klein = (text or "").lower()
    return [kat for kat, woerter in HEIKEL.items()
            if any(re.search(r"(?<![a-zäöüß])" + re.escape(w), klein) for w in woerter)]
