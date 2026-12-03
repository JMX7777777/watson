"""Misst, wie gut der Wächter die markierten Daten in den 40 erfundenen Beispieltexten findet."""
import re
from pathlib import Path

import waechter as w
import waechter_modell

ORDNER = Path(__file__).parent / "waechter_beispiele"
MARKE = re.compile(r"\{\{(\w+):(.*?)\}\}", re.S)


def beispiel(datei):
    roh, text, soll, pos = datei.read_text(encoding="utf-8"), [], [], 0
    for m in MARKE.finditer(roh):
        text.append(roh[pos:m.start()])
        start = sum(map(len, text))
        text.append(m.group(2))
        soll.append((start, start + len(m.group(2)), m.group(1)))
        pos = m.end()
    text.append(roh[pos:])
    return "".join(text), soll


def messen():
    waechter_modell.laden()
    zahl = {"PERSON": [0, 0], "REGEL": [0, 0]}
    zu_viel, uebersehen = [], []
    for datei in sorted(ORDNER.glob("*.txt")):
        text, soll = beispiel(datei)
        funde = w.finde(text, w.Sitzung("messung", speichern=False))
        for a, e, art in soll:
            gruppe = "PERSON" if art == "PERSON" else "REGEL"
            zahl[gruppe][1] += 1
            if any(f.start < e and a < f.ende for f in funde):
                zahl[gruppe][0] += 1
            else:
                uebersehen.append(f"{datei.name}: {art} {text[a:e]!r}")
        for f in funde:
            if not any(f.start < e and a < f.ende for a, e, _ in soll):
                zu_viel.append(f"{datei.name}: {f.art} {f.wert!r}")
    return zahl, uebersehen, zu_viel


def test_trefferquoten():
    zahl, uebersehen, zu_viel = messen()
    quote = {k: v[0] / v[1] for k, v in zahl.items()}
    print("\nQuoten:", {k: f"{v[0]}/{v[1]} = {quote[k]:.0%}" for k, v in zahl.items()})
    print("Übersehen:", *uebersehen, sep="\n  ")
    print("Zu viel:", *zu_viel, sep="\n  ")
    assert quote["REGEL"] >= 0.95
    assert quote["PERSON"] >= 0.85
