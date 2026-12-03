import pytest

import waechter as w


@pytest.fixture(autouse=True)
def sitzung():
    w.sitzung_setzen("neben", speichern=False)
    w.bericht_text()


def test_suchbegriff_ohne_person():
    t, geaendert = w.pruefe_suchbegriff("Telefonnummer von Jan Müller Osnabrück", namen=["Jan Müller"])
    assert t == "Telefonnummer von Osnabrück" and geaendert
    assert any("Suchbegriff" in z for z in w.bericht_text())


def test_suchbegriff_ohne_email():
    assert w.pruefe_suchbegriff("wer ist jan@x.de") == ("wer ist", True)


def test_suchbegriff_neutral():
    assert w.pruefe_suchbegriff("Wetter Berlin morgen") == ("Wetter Berlin morgen", False)
    assert w.bericht_text() == []


def test_internet_werkzeug_erkannt():
    assert w.ist_internet_werkzeug("watson__internet_suchen")
    assert w.ist_internet_werkzeug("fetch__fetch")
    assert not w.ist_internet_werkzeug("watson__klicken")


def test_url_mit_persoenlichen_daten_gesperrt():
    assert w.pruefe_url("https://beispiel.de/suche?mail=jan@x.de") is not None
    assert w.pruefe_url("https://www.tagesschau.de/inland") is None
