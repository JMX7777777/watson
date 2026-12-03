"""Der Wächter an Watsons echter Tür nach draußen (brain_message) – ohne Internet, ohne Fenster."""
import pytest

import waechter


@pytest.fixture
def ws(monkeypatch):
    import watson_studio as ws
    gesendet = []

    def roh(model, messages, api_key, tools=None, timeout=180, erstes_wort=None):
        gesendet.append(messages)
        return {"content": "Ich schreibe [PERSON_1] an [EMAIL_1].", "tool_calls": [
            {"id": "1", "type": "function", "function": {"name": "mail", "arguments": '{"an": "[EMAIL_1]"}'}}]}, model
    monkeypatch.setattr(ws, "_brain_message_roh", roh)
    monkeypatch.setattr(ws, "load_config", lambda: {"waechter": True})
    waechter.sitzung_setzen("einbau", speichern=False)
    waechter.setze_namensquelle(lambda: ["Jan Müller"])
    yield ws, gesendet
    waechter.setze_namensquelle(None)


def test_nichts_echtes_geht_raus_und_antwort_ist_echt(ws):
    ws, gesendet = ws
    msg, _ = ws.brain_message("m", [{"role": "user", "content": "Mail an Jan Müller, jan@x.de"}], "k")
    raus = str(gesendet[0])
    assert "Jan Müller" not in raus and "jan@x.de" not in raus
    assert msg["content"] == "Ich schreibe Jan Müller an jan@x.de."
    assert msg["tool_calls"][0]["function"]["arguments"] == '{"an": "jan@x.de"}'


def test_waechter_aus(ws, monkeypatch):
    ws, gesendet = ws
    monkeypatch.setattr(ws, "load_config", lambda: {"waechter": False})
    ws.brain_message("m", [{"role": "user", "content": "jan@x.de"}], "k")
    assert "jan@x.de" in str(gesendet[0])


def test_absturz_sendet_nicht(ws, monkeypatch):
    ws, gesendet = ws

    def kaputt(_):
        raise ValueError("kaputt")
    monkeypatch.setattr(waechter, "schuetze_nachrichten", kaputt)
    with pytest.raises(RuntimeError, match="NICHT gesendet"):
        ws.brain_message("m", [{"role": "user", "content": "jan@x.de"}], "k")
    assert gesendet == []


def test_systemtext_hat_hinweis(ws):
    ws, _ = ws
    assert "[PERSON_1]" in ws.build_system({"waechter": True}) and "[PERSON_1]" not in ws.build_system({"waechter": False})


def test_bildschirmfoto_ohne_erlaubnis_gesperrt(ws, monkeypatch):
    ws, gesendet = ws
    monkeypatch.setattr(ws, "grab_screen_b64", lambda: "AAAA")
    with pytest.raises(waechter.BildGesperrt):
        ws.look_at_screen("", "k", {})
    assert gesendet == []
    with waechter.erlaube_bilder():
        ws.look_at_screen("", "k", {})
    assert len(gesendet) == 1


def test_api_vorschau_und_listen(ws, monkeypatch):
    ws, _ = ws
    gespeichert = {}
    cfg = {"waechter": True, "waechter_frei": [], "waechter_schuetzen": [], "charakter": {"name": "Watson"}}
    monkeypatch.setattr(ws, "load_config", lambda: cfg)
    monkeypatch.setattr(ws, "save_config", lambda c: gespeichert.update(c))
    r = ws.Api.waechter_vorschau(None, "Grüße an Firma Krause & Co, info@krause.de")
    assert "[EMAIL_1]" in r["text"] and "Krause & Co" in r["text"]
    l = ws.Api.waechter_listen(None, frei=[], schuetzen=["Firma Krause & Co"])
    assert l["schuetzen"] == ["Firma Krause & Co"] and gespeichert["waechter_schuetzen"] == ["Firma Krause & Co"]
    assert "[FIRMA_1]" in ws.Api.waechter_vorschau(None, "Grüße an Firma Krause & Co")["text"]
    ws.waechter.setze_listen([], [])
