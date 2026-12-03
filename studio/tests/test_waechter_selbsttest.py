import selbsttest


def test_waechter_im_nachttest():
    namen = [n for n, _ in selbsttest.TESTS]
    assert "Datenschutz-Wächter" in namen
    ok, text = dict(selbsttest.TESTS)["Datenschutz-Wächter"]()
    assert ok is True and "Namen" in text


def test_startschalter_minimiert():
    import watson_studio
    assert watson_studio.fenster_art(["watson_studio.py", "--minimiert"]) == {"maximized": False, "minimized": True}
    assert watson_studio.fenster_art(["watson_studio.py"]) == {"maximized": True, "minimized": False}
