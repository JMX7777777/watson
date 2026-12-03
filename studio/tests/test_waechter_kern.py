import waechter as w


def s():
    return w.Sitzung("test", speichern=False)


def test_gleicher_wert_gleicher_platzhalter():
    x = s()
    a, _ = w.schuetze_text("Mail jan@x.de", x)
    b, _ = w.schuetze_text("nochmal jan@x.de", x)
    assert a == "Mail [EMAIL_1]" and b == "nochmal [EMAIL_1]"


def test_zwei_werte_zwei_nummern():
    t, f = w.schuetze_text("a@b.de und c@d.de", s())
    assert t == "[EMAIL_1] und [EMAIL_2]"
    assert f == [("a@b.de", "[EMAIL_1]"), ("c@d.de", "[EMAIL_2]")]


def test_bekannte_namen():
    t, _ = w.schuetze_text("Gestern rief Jan Müller an.", s(), namen=["Jan Müller"])
    assert t == "Gestern rief [PERSON_1] an."


def test_nachname_variante():
    x = s()
    w.schuetze_text("Jan Müller", x, namen=["Jan Müller"])
    t, _ = w.schuetze_text("Herr Müller kommt", x, namen=["Jan Müller"])
    assert t == "Herr [PERSON_1] kommt"


def test_ganze_woerter():
    t, _ = w.schuetze_text("Fahrt nach Mannheim mit Mann", s(), namen=["Mann"])
    assert "Mannheim" in t and t.endswith("[PERSON_1]")


def test_rundreise():
    x = s()
    orig = "Jan Müller, jan@x.de, Tel. 0171 2345678"
    t, _ = w.schuetze_text(orig, x, namen=["Jan Müller"])
    assert "jan@x.de" not in t and "Müller" not in t
    assert w.zuruecksetzen(t, x) == orig


def test_veraenderte_platzhalter():
    x = s()
    w.schuetze_text("jan@x.de", x)
    for v in ["[EMAIL_1]", "[Email_1]", "[EMAIL 1]", "EMAIL_1", "[ EMAIL_1 ]"]:
        assert w.zuruecksetzen(f"an {v}.", x) == "an jan@x.de."


def test_unbekannter_platzhalter_bleibt():
    assert w.zuruecksetzen("[PERSON_9] kommt", s()) == "[PERSON_9] kommt"


def test_immer_frei_und_schuetzen():
    w.setze_listen(immer_frei=["Jan Müller"], immer_schuetzen=["Firma Beispiel GmbH"])
    try:
        t, _ = w.schuetze_text("Jan Müller von Firma Beispiel GmbH", s(), namen=["Jan Müller"])
    finally:
        w.setze_listen([], [])
    assert t == "Jan Müller von [FIRMA_1]"


def test_namensquelle():
    w.setze_namensquelle(lambda: ["Erika Musterfrau"])
    try:
        t, _ = w.schuetze_text("Erika Musterfrau ruft an", s())
    finally:
        w.setze_namensquelle(None)
    assert t == "[PERSON_1] ruft an"


def test_speichern_und_laden(tmp_path, monkeypatch):
    monkeypatch.setattr(w, "ORDNER", tmp_path)
    x = w.Sitzung("chat_7")
    w.schuetze_text("jan@x.de", x)
    x.speichern()
    assert w.Sitzung("chat_7").zuordnung == {"[EMAIL_1]": "jan@x.de"}


def test_assistent_name_bleibt():
    w.setze_namensquelle(lambda: ["Watson", "Erika Musterfrau"])
    try:
        t, _ = w.schuetze_text("Watson hilft Erika Musterfrau", s())
    finally:
        w.setze_namensquelle(None)
    assert t == "Watson hilft [PERSON_1]"


def test_eigener_assistent_name():
    w.setze_assistent("Jarvis")
    try:
        w.setze_namensquelle(lambda: ["Jarvis"])
        t, _ = w.schuetze_text("Jarvis sagt hallo", s())
    finally:
        w.setze_namensquelle(None)
        w.setze_assistent("Watson")
    assert t == "Jarvis sagt hallo"
