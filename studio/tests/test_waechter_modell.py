import time

import pytest

import waechter_modell as m


@pytest.fixture(scope="module", autouse=True)
def modell():
    assert m.laden(), m.fehler()


def namen(text):
    return [x[2] for x in m.finde_personen(text)]


def test_findet_unbekannten_namen():
    assert any("Kowalczyk" in n for n in namen("Sehr geehrte Frau Kowalczyk, danke für Ihre Nachricht."))


def test_vor_und_nachname_ein_treffer():
    assert namen("Gestern hat Annegret Zwiebelhuber angerufen.") == ["Annegret Zwiebelhuber"]


def test_positionen_stimmen():
    t = "Bitte ruf Dieter Brandtner zurück."
    for a, e, w in m.finde_personen(t):
        assert t[a:e] == w


def test_stadt_ist_keine_person():
    assert namen("Ich fahre morgen nach Hamburg und dann nach München.") == []


def test_firma_ist_keine_person():
    assert namen("Siemens und die Deutsche Bahn haben neue Zahlen veröffentlicht.") == []


def test_langer_text():
    t = "Das ist ein langer Satz ohne Namen. " * 60 + "Am Ende grüßt Wilhelmine Oberkötter."
    assert any("Oberkötter" in n for n in namen(t))


def test_schnell():
    t = "Max Mustermann schrieb an Frau Schulz wegen des Termins. " * 35   # ~2000 Zeichen
    start = time.time()
    m.finde_personen(t)
    assert time.time() - start < 1.5


def test_gruss_ist_keine_person():
    assert namen("Hallo Jan Müller, Diagnose Diabetes.") == ["Jan Müller"]
    for gruss in ("Moin", "Hi", "Hey", "Servus", "Liebe", "Danke", "Hello", "Dear"):
        assert gruss not in namen(f"{gruss} Ole Hansen, bis morgen.")
