from waechter_regeln import finde_regeln, finde_heikel


def arten(t):
    return [(f.art, f.wert) for f in finde_regeln(t)]


def test_email():
    assert arten("Mail an jan.mueller@firma.de bitte") == [("EMAIL", "jan.mueller@firma.de")]


def test_telefon():
    assert ("TELEFON", "0171 2345678") in arten("Tel. 0171 2345678")
    assert ("TELEFON", "+49 30 1234567") in arten("ruf +49 30 1234567 an")


def test_iban():
    assert arten("IBAN DE89 3704 0044 0532 0130 00.") == [("IBAN", "DE89 3704 0044 0532 0130 00")]


def test_karte_nur_mit_pruefziffer():
    assert arten("4111 1111 1111 1111") == [("KARTE", "4111 1111 1111 1111")]
    assert arten("4111 1111 1111 1112") == []


def test_adresse():
    assert ("ADRESSE", "Hauptstraße 12, 10115 Berlin") in arten("wohnt Hauptstraße 12, 10115 Berlin.")


def test_adresse_ohne_plz():
    assert ("ADRESSE", "Am Lindenweg 7a") in arten("Paket an Am Lindenweg 7a schicken")


def test_stadt_allein_nicht():
    assert arten("Das Wetter in Berlin ist schön.") == []


def test_geburtsdatum():
    assert ("DATUM", "03.04.1985") in arten("geb. 03.04.1985")


def test_normales_datum_nicht():
    assert arten("Termin am 05.12.2026") == []


def test_steuer_id():
    assert ("ID", "12 345 678 903") in arten("Steuer-ID 12 345 678 903")


def test_kennzeichen():
    assert ("KENNZEICHEN", "B-AB 1234") in arten("Auto B-AB 1234")


def test_ip():
    assert arten("Server 192.168.1.20") == [("IP", "192.168.1.20")]


def test_uhrzeit_und_zahlen_keine_telefonnummer():
    assert arten("Um 14:30 kosten 3 Stück 1.250 Euro, Version 1.5.2") == []


def test_heikel():
    assert "Gesundheit" in finde_heikel("Er hat Diabetes und war krankgeschrieben.")
    assert finde_heikel("Wir treffen uns morgen zum Kaffee.") == []
