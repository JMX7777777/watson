"""
Datenschutz-Wächter, Stufe 4: kleines lokales Erkennungs-Modell für Personennamen.

Modell: Xenova/bert-base-multilingual-cased-ner-hrl (ONNX, quantisiert, ~180 MB, 10 Sprachen inkl. Deutsch/Englisch).
Es markiert Personen (PER), Firmen (ORG), Orte (LOC) und Daten (DATE). Der Wächter nimmt NUR Personen –
Städte und Firmen allein sind keine persönlichen Daten.
Läuft wie bedeutung.py: einmal laden (Internet), danach offline mit onnxruntime auf der CPU (2 Threads).
Fehlt das Modell, arbeitet der Wächter mit Regeln und bekannten Namen weiter („eingeschränkt“).

Gemessen am 03.12.2026 (40 erfundene Beispieltexte, tests/waechter_beispiele, zusammen mit den Regeln):
Namen 46/48 = 96 %, Regel-Daten 25/25 = 100 %; ~0,7 s für 2.000 Zeichen (Snapdragon X Plus, 4 Threads).
Schon geprüfte Texte (z. B. der Systemtext, frühere Nachrichten) kommen aus einem Zwischenspeicher.
"""
import threading

import numpy as np

REPO = "Xenova/bert-base-multilingual-cased-ner-hrl"
DATEIEN = ("onnx/model_quantized.onnx", "tokenizer.json", "config.json")
FENSTER, UEBERLAPP = 254, 48            # Tokens pro Stück (ohne [CLS]/[SEP]) und Überlappung

_lock = threading.Lock()
_sess = _tok = _labels = _eingaben = None
_fehler = None
# Wörter, die das Modell manchmal für Namen hält (Grüße, Anreden) – nie eine Person
KEIN_NAME = {"hallo", "hi", "hey", "moin", "servus", "liebe", "lieber", "liebes", "danke", "grüße", "gruß", "hello",
             "dear", "guten", "tag", "morgen", "abend", "sehr", "geehrte", "geehrter", "herr", "frau", "dr", "prof",
             "familie", "team", "kollegen", "ciao", "tschüss", "bye", "thanks", "regards", "watson"}
_merk = {}                               # Zwischenspeicher: Text -> Treffer


def _pfad(name):
    from huggingface_hub import hf_hub_download
    try:
        return hf_hub_download(REPO, name, local_files_only=True)   # schon da -> kein Internet nötig
    except Exception:
        return hf_hub_download(REPO, name)                          # beim ersten Mal einmalig laden


def laden():
    """Lädt das Modell (beim ersten Mal ~180 MB aus dem Internet). True = bereit."""
    global _sess, _tok, _labels, _eingaben, _fehler
    with _lock:
        if _sess is not None:
            return True
        try:
            import json
            import onnxruntime as ort
            from tokenizers import Tokenizer
            modell, tokdatei, cfgdatei = (_pfad(d) for d in DATEIEN)
            tok = Tokenizer.from_file(tokdatei)
            tok.no_truncation()
            tok.no_padding()
            id2label = json.load(open(cfgdatei, encoding="utf-8"))["id2label"]
            so = ort.SessionOptions()
            so.intra_op_num_threads = 4          # gemessen: 2 Threads 1,4 s, 4 Threads 0,7 s für 2.000 Zeichen
            sess = ort.InferenceSession(modell, so, providers=["CPUExecutionProvider"])
            _labels = [id2label[str(i)] for i in range(len(id2label))]
            _eingaben = {i.name for i in sess.get_inputs()}
            _tok, _sess, _fehler = tok, sess, None
            return True
        except Exception as e:
            _fehler = str(e)
            return False


def bereit():
    return _sess is not None


def fehler():
    return _fehler


def _stueck_labels(ids):
    cls, sep = _tok.token_to_id("[CLS]"), _tok.token_to_id("[SEP]")
    x = np.array([[cls] + ids + [sep]], dtype=np.int64)
    feed = {"input_ids": x, "attention_mask": np.ones_like(x)}
    if "token_type_ids" in _eingaben:
        feed["token_type_ids"] = np.zeros_like(x)
    logits = _sess.run(None, feed)[0][0][1:-1]
    return [_labels[i] for i in logits.argmax(-1)]


def _wort_grenzen(text, a, e):
    """Treffer auf ganze Wörter erweitern (Modell markiert manchmal nur Wortteile)."""
    while a > 0 and (text[a - 1].isalnum() or text[a - 1] in "-'’"):
        a -= 1
    while e < len(text) and (text[e].isalnum() or text[e] in "-'’"):
        e += 1
    while e > a and text[e - 1] in "-'’.,":
        e -= 1
    return a, e


def finde_personen(text):
    """-> [(start, ende, wert)] aller erkannten Personennamen. Leere Liste, wenn das Modell nicht bereit ist."""
    if not text or not text.strip() or _sess is None:
        return []
    if text in _merk:
        return list(_merk[text])
    with _lock:
        enc = _tok.encode(text, add_special_tokens=False)
        ids, offs = enc.ids, enc.offsets
        labels = ["O"] * len(ids)
        start = 0
        while start < len(ids):
            stueck = _stueck_labels(ids[start:start + FENSTER])
            for i, lab in enumerate(stueck):
                # im Überlappungsbereich gewinnt eine Personen-Markierung
                if labels[start + i] == "O" or lab.endswith("PER"):
                    labels[start + i] = lab
            if start + FENSTER >= len(ids):
                break
            start += FENSTER - UEBERLAPP
    spannen = []
    for (a, e), lab in zip(offs, labels):
        if not lab.endswith("PER") or e <= a:
            continue
        if spannen and (a - spannen[-1][1] <= 1 and text[spannen[-1][1]:a].strip() == ""):
            spannen[-1][1] = e                       # direkt anschließend (Wortteil oder nächstes Namenswort)
        else:
            spannen.append([a, e])
    treffer = []
    for a, e in spannen:
        a, e = _wort_grenzen(text, a, e)
        wert = text[a:e]
        if len(wert) >= 2 and any(c.isupper() for c in wert) and wert.lower().strip(".") not in KEIN_NAME:
            if treffer and a < treffer[-1][1]:
                continue
            treffer.append((a, e, wert))
    if len(_merk) > 400:
        _merk.clear()
    _merk[text] = tuple(treffer)
    return treffer
