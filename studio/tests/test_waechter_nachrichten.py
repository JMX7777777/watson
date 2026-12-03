import json

import pytest

import waechter as w


@pytest.fixture(autouse=True)
def frische_sitzung():
    w.sitzung_setzen("t", speichern=False)
    w.bericht_text()          # alten Bericht leeren
    yield


def test_liste_und_none():
    msgs = [{"role": "system", "content": "Nutzer: jan@x.de"}, {"role": "assistant", "content": None},
            {"role": "user", "content": [{"type": "text", "text": "an jan@x.de"}]}]
    out, b = w.schuetze_nachrichten(msgs)
    assert out[0]["content"] == "Nutzer: [EMAIL_1]"
    assert out[1]["content"] is None
    assert out[2]["content"][0]["text"] == "an [EMAIL_1]"
    assert msgs[0]["content"] == "Nutzer: jan@x.de"   # Original unverändert


def test_tool_ergebnis_und_tool_call_argumente_gefiltert():
    msgs = [{"role": "assistant", "content": "", "tool_calls": [{"id": "1", "type": "function", "function": {
        "name": "mail", "arguments": json.dumps({"an": "jan@x.de"})}}]},
            {"role": "tool", "tool_call_id": "1", "content": "gesendet an jan@x.de"}]
    out, _ = w.schuetze_nachrichten(msgs)
    assert "jan@x.de" not in json.dumps(out)


def test_tool_argumente_zurueck():
    w.schuetze_nachrichten([{"role": "user", "content": "jan@x.de"}])
    m = {"content": "ok", "tool_calls": [{"function": {"name": "mail", "arguments": json.dumps(
        {"an": "[EMAIL_1]", "text": 'Grüße "[EMAIL_1]"', "liste": ["[EMAIL_1]"]})}}]}
    a = json.loads(w.zuruecksetzen_nachricht(m)["tool_calls"][0]["function"]["arguments"])
    assert a == {"an": "jan@x.de", "text": 'Grüße "jan@x.de"', "liste": ["jan@x.de"]}


def test_kaputte_tool_argumente_trotzdem_zurueck():
    w.schuetze_nachrichten([{"role": "user", "content": "jan@x.de"}])
    m = {"content": None, "tool_calls": [{"function": {"name": "x", "arguments": '{"an": "[EMAIL_1]"'}}]}
    assert w.zuruecksetzen_nachricht(m)["tool_calls"][0]["function"]["arguments"] == '{"an": "jan@x.de"'


def test_bild_gesperrt():
    bild = [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": "data:..."}}]}]
    with pytest.raises(w.BildGesperrt):
        w.schuetze_nachrichten(bild)
    with w.erlaube_bilder():
        w.schuetze_nachrichten(bild)


def test_bericht_text():
    w.schuetze_nachrichten([{"role": "user", "content": "a@b.de, c@d.de"}])
    z = w.bericht_text()
    assert z[0].startswith("🛡") and "2" in z[0]
    assert any("a@b.de → [EMAIL_1]" in x for x in z)
    assert w.bericht_text() == []          # geleert


def test_heikel_nur_aus_nutzertext():
    w.schuetze_nachrichten([{"role": "system", "content": "Maßstab: die Bibel, christlich, Religion"},
                            {"role": "user", "content": "Mein Kollege hat Diabetes."}])
    z = " ".join(w.bericht_text())
    assert "Gesundheit" in z and "Religion" not in z


def test_aktiv():
    assert w.aktiv({}) is True and w.aktiv({"waechter": False}) is False
