"""Validation structurelle de data.json et cohérence des fichiers statiques."""
import calendar
import json
import re
from datetime import date
from pathlib import Path

APP = Path(__file__).resolve().parent.parent  # racine de app/ (tests/ est un sous-dossier)
DATA = json.loads((APP / "data.json").read_text(encoding="utf-8"))
KEY_RE = re.compile(r"^\d{2}-\d{2}$")


def test_structure_une_annee():
    assert set(DATA.keys()) == {"2026"}


def test_events_dates_reelles_et_notes_valides():
    for year, yd in DATA.items():
        y = int(year)
        for key, ev in yd["events"].items():
            assert KEY_RE.match(key), key
            m, d = (int(x) for x in key.split("-"))
            assert 1 <= m <= 12 and 1 <= d <= calendar.monthrange(y, m)[1], key
            assert isinstance(ev["note"], int) and 1 <= ev["note"] <= 3, key
            assert isinstance(ev["labels"], list), key


def test_periods_dates_valides_bornes_incluses():
    for year, yd in DATA.items():
        y = int(year)
        for p in yd["periods"]:
            s = date.fromisoformat(p["start"])
            e = date.fromisoformat(p["end"])
            assert s.year == y and e.year == y
            assert s <= e
            assert p["comment"].strip()


def test_superpositions_periode_et_evenement():
    yd = DATA["2026"]
    period_days = set()
    for p in yd["periods"]:
        d = date.fromisoformat(p["start"])
        e = date.fromisoformat(p["end"])
        while d <= e:
            period_days.add(d.strftime("%m-%d"))
            d = date.fromordinal(d.toordinal() + 1)
    # 15/10 et 07/11 : période + événement le même jour (2 couches natives)
    assert "10-15" in period_days and "10-15" in yd["events"]
    assert "11-07" in period_days and "11-07" in yd["events"]


def test_fichiers_statiques_coherents():
    html = (APP / "index.html").read_text(encoding="utf-8")
    assert 'href="styles.css"' in html
    assert 'src="js/main.js"' in html
    js = "\n".join(p.read_text(encoding="utf-8") for p in sorted((APP / "js").glob("*.js")))
    assert "data.json" in js and "config.json" in js
    for f in ("index.html", "styles.css", "js/main.js", "data.json", "config.json"):
        assert (APP / f).is_file(), f
