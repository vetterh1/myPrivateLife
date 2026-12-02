"""Tests pytest myPrivateLife (stdlib + pytest uniquement).

Lancer :  pip install -r app/requirements.txt && python -m pytest app/test_myprivatelife.py -q
"""
import calendar
import functools
import http.server
import json
import os
import re
import sys
import threading
import urllib.request
from datetime import date

import pytest

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # racine de app/ (tests/ est un sous-dossier)
sys.path.insert(0, APP)

import parse_raw  # noqa: E402


def load_json(name):
    with open(os.path.join(APP, name), encoding="utf-8") as f:
        return json.load(f)


DATA = load_json("data.json")
CONFIG = load_json("config.json")
EVENTS = DATA["2026"]["events"]
PERIODS = DATA["2026"]["periods"]


# ---------- data.json : structure ----------

def test_config_structure():
    assert CONFIG["site"]["title"] == "myPrivateLife"
    assert CONFIG["site"]["defaultYear"] == 2026
    assert "tl" in CONFIG["site"]["labelDisplay"]
    assert CONFIG["deploy"]["provider"] in ("github-pages", "netlify", "vercel", "cloudflare-pages")


def test_events_structure():
    assert set(DATA.keys()) == {"2026"}
    for key, ev in EVENTS.items():
        assert re.fullmatch(r"\d{2}-\d{2}", key), key
        month, day = map(int, key.split("-"))
        date(2026, month, day)  # lève si date invalide
        assert ev["note"] in (1, 2, 3)
        assert isinstance(ev["labels"], list)
        for lb in ev["labels"]:
            assert isinstance(lb, str) and lb == lb.lower()  # casse normalisée


def test_periods_structure():
    assert len(PERIODS) == 13
    for p in PERIODS:
        assert re.fullmatch(r"2026-\d{2}-\d{2}", p["start"])
        assert re.fullmatch(r"2026-\d{2}-\d{2}", p["end"])
        s = date.fromisoformat(p["start"])
        e = date.fromisoformat(p["end"])
        assert s <= e
        assert p["comment"].strip()


def test_counts():
    assert len(EVENTS) == 102  # doublons 15/15tl, 27/27tl, 7/7tl fusionnés
    assert len(PERIODS) == 13


def test_december_empty():
    assert not any(k.startswith("12-") for k in EVENTS)


# ---------- règles de parsing ----------

def test_parser_rebuilds_data_identically():
    with open(os.path.join(APP, "raw_2026.txt"), encoding="utf-8") as f:
        rebuilt = parse_raw.parse_raw(f.read())
    assert rebuilt == DATA  # data.json == sortie du parseur sur les données brutes


def test_default_note_is_2():
    assert EVENTS["01-04"] == {"note": 2, "labels": []}


def test_star_notes():
    assert EVENTS["05-13"]["note"] == 3 and EVENTS["05-13"]["labels"] == []
    assert EVENTS["05-29"]["note"] == 2  # 29** explicite
    assert EVENTS["07-31"]["note"] == 3


def test_labels():
    assert EVENTS["01-29"]["labels"] == ["tl"]
    assert EVENTS["02-24"]["labels"] == ["j"]
    assert EVENTS["03-21"]["labels"] == ["qui"]
    assert EVENTS["10-08"] == {"note": 3, "labels": ["nui"]}
    assert EVENTS["10-20"]["labels"] == ["nui"]


def test_case_normalized():
    assert EVENTS["06-23"]["labels"] == ["tl"]  # brut : 23TL


def test_same_day_duplicates_merged():
    assert EVENTS["10-15"] == {"note": 2, "labels": ["tl"]}  # 15 + 15tl
    assert EVENTS["10-27"] == {"note": 2, "labels": ["tl"]}  # 27 + 27tl
    assert EVENTS["11-07"] == {"note": 2, "labels": ["tl"]}  # 7 + 7tl


def test_periods_values():
    assert PERIODS[0] == {
        "start": "2026-02-28", "end": "2026-03-07", "comment": "mauvaise période"
    }
    assert PERIODS[1]["comment"] == "malade"
    assert PERIODS[7] == {"start": "2026-08-23", "end": "2026-09-03", "comment": "kids"}


# ---------- superpositions période + événement ----------

def _period_days():
    days = set()
    for p in PERIODS:
        s, e = date.fromisoformat(p["start"]), date.fromisoformat(p["end"])
        d = s
        while d <= e:
            days.add(d.isoformat()[5:])  # MM-DD
            d = date.fromordinal(d.toordinal() + 1)
    return days


def test_superpositions_exist_and_are_consistent():
    pdays = _period_days()
    for mmdd in ("10-15", "10-20", "11-07", "05-17", "05-27"):
        assert mmdd in pdays
        assert mmdd in EVENTS  # ces jours ont bien les 2 couches


# ---------- fichiers statiques ----------

def test_html_structure_and_references():
    html = open(os.path.join(APP, "index.html"), encoding="utf-8").read()
    for token in ('href="styles.css"', 'src="js/main.js"', 'type="module"',
                  'id="skeleton"', 'id="state-error"', 'id="state-empty"', 'id="year-view"',
                  'id="tooltip"', 'aria-label="Légende"', 'id="year-tabs"', 'id="counters"',
                  'data-theme-value="light"', 'data-theme-value="system"', 'data-theme-value="dark"'):
        assert token in html, token


def test_js_fetches_json_and_handles_states():
    js_dir = os.path.join(APP, "js")
    js = "\n".join(open(os.path.join(js_dir, f), encoding="utf-8").read()
                   for f in sorted(os.listdir(js_dir)) if f.endswith(".js"))
    assert "loadJson('config.json')" in js
    assert "loadJson('data.json')" in js
    assert "annee" in js  # support ?annee=
    assert "localStorage" in js  # persistance thème
    assert "aria-label" in js


def test_css_themes_and_layers():
    css = open(os.path.join(APP, "styles.css"), encoding="utf-8").read()
    assert '[data-theme="dark"]' in css
    assert "prefers-reduced-motion" in css
    # v2 (delta 1 du brief) : la pastille .dot.note-2 est remplacée par une icône SVG
    # inline (.cell .icon) ; la classe .dot n'existe donc plus dans le CSS.
    assert ".cell.in-period" in css and ".cell .icon" in css
    # v2 (delta 2) : les 3 densités pilotent les variables de grille
    for d in ("ultra", "compact", "medium"):
        assert f'main[data-density="{d}"]' in css, d


def test_calendar_2026():
    # 2026 n'est pas bissextile : février = 28 jours (grille sans cellule vide)
    assert not calendar.isleap(2026)
    assert calendar.monthrange(2026, 2)[1] == 28


# ---------- recette : le site se sert en statique ----------

def test_static_server_serves_app():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=APP)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        for path in ("/", "/index.html", "/styles.css", "/js/main.js", "/data.json", "/config.json"):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
                assert r.status == 200, path
                assert len(r.read()) > 0, path
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/data.json", timeout=5) as r:
            assert set(json.loads(r.read().decode("utf-8")).keys()) == {"2026"}
    finally:
        srv.shutdown()
        srv.server_close()
