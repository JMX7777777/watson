import waechter as w


def test_vorschau():
    r = w.vorschau("Hallo Jan Müller, Diagnose Diabetes.", w.Sitzung("v", speichern=False), namen=["Jan Müller"])
    assert r["text"] == "Hallo [PERSON_1], Diagnose Diabetes."
    assert r["ersetzungen"] == [["Jan Müller", "[PERSON_1]"]]
    assert "Gesundheit" in r["heikel"]


def test_vorschau_nutzt_dieselbe_sitzung_wie_das_gespraech():
    x = w.Sitzung("v2", speichern=False)
    w.schuetze_text("jan@x.de", x)
    assert w.vorschau("Mail: jan@x.de, b@c.de", x)["text"] == "Mail: [EMAIL_1], [EMAIL_2]"
