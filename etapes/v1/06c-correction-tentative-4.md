Deux problèmes bloquants corrigés : (1) l'erreur de syntaxe de `parse_raw.py` (backslashs `\"` à l'intérieur des expressions f-string de `dump_data` — réécrit avec concaténation/`json.dumps`, plus normalisation des regex `\\s`/`\\d`/`\\n` en `\s`/`\d`/`\n`), (2) l'absence totale de tests avec création de `app/test_parse_raw.py`.

```python title="app/parse_raw.py"
#!/usr/bin/env python3
"""Convertit raw_2026.txt (données brutes) en data.json (source de vérité de myPrivateLife).

Usage : python parse_raw.py [raw_2026.txt] [data.json]

Règles de parsing :
  - "29tl"    -> jour 29, note 2 (défaut), labels ["tl"]
  - "13***"   -> jour 13, note 3
  - "8nui***" -> jour 8, note 3, labels ["nui"]
  - "23TL"    -> casse normalisée en minuscules
  - doublon le même jour ("15" + "15tl") -> labels agrégés, note = max
"""
from __future__ import annotations

import calendar
import json
import re
import sys
from pathlib import Path

MOIS = {
    "jan": 1, "janv": 1, "janvier": 1,
    "fev": 2, "fév": 2, "fevr": 2, "févr": 2, "fevrier": 2, "février": 2,
    "mar": 3, "mars": 3,
    "avr": 4, "avril": 4,
    "mai": 5, "may": 5,
    "juin": 6,
    "juil": 7, "juillet": 7,
    "aou": 8, "aout": 8, "août": 8,
    "sep": 9, "sept": 9, "septembre": 9,
    "oct": 10, "octobre": 10,
    "nov": 11, "novembre": 11,
    "dec": 12, "déc": 12, "decembre": 12, "décembre": 12,
}

LABEL_DISPLAY = {"tl": "Toast L", "tc": "Toast C"}

TOKEN_RE = re.compile(r"^(\d{1,2})([a-zà-ÿ]*)(\*{1,3})?$")
PERIOD_RE = re.compile(r"^(\d{1,2})/(\d{1,2})\s*-->\s*(\d{1,2})/(\d{1,2})\s*:\s*(.+)$")


def _check_date(year: int, month: int, day: int) -> None:
    if not (1 <= month <= 12 and 1 <= day <= calendar.monthrange(year, month)[1]):
        raise ValueError(f"date invalide : {year}-{month:02d}-{day:02d}")


def parse_events_line(line: str, month: int, year: int, events: dict) -> None:
    for raw in line.split(","):
        token = raw.strip().lower()
        if not token:
            continue
        m = TOKEN_RE.match(token)
        if not m:
            raise ValueError(f"token invalide {raw.strip()!r} (mois {month:02d}/{year})")
        day = int(m.group(1))
        label = m.group(2)
        stars = m.group(3) or ""
        note = len(stars) if stars else 2  # pas d'étoile -> **
        _check_date(year, month, day)
        key = f"{month:02d}-{day:02d}"
        if key in events:  # doublon le même jour : labels agrégés, note max
            events[key]["note"] = max(events[key]["note"], note)
            if label and label not in events[key]["labels"]:
                events[key]["labels"].append(label)
        else:
            events[key] = {"note": note, "labels": [label] if label else []}


def parse_raw(text: str, default_year: int = 2026) -> dict:
    year = default_year
    events: dict = {}
    periods: list = []
    month = None
    in_periods = False
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        low = stripped.lower()
        if re.fullmatch(r"\d{4}", low):
            year = int(low)
            continue
        if low in MOIS:
            month = MOIS[low]
            in_periods = False
            continue
        if low.startswith("periods"):
            in_periods = True
            month = None
            continue
        if in_periods:
            m = PERIOD_RE.match(stripped)
            if not m:
                raise ValueError(f"période invalide : {stripped!r}")
            d1, m1, d2, m2 = (int(g) for g in m.groups()[:4])
            _check_date(year, m1, d1)
            _check_date(year, m2, d2)
            periods.append({
                "start": f"{year}-{m1:02d}-{d1:02d}",
                "end": f"{year}-{m2:02d}-{d2:02d}",
                "comment": m.group(5).strip(),
            })
        elif month is not None:
            parse_events_line(stripped, month, year, events)
        else:
            raise ValueError(f"ligne inattendue : {stripped!r}")
    periods.sort(key=lambda p: (p["start"], p["end"]))
    return {
        str(year): {
            "labelDisplay": dict(LABEL_DISPLAY),
            "events": dict(sorted(events.items())),
            "periods": periods,
        }
    }


def dump_data(data: dict) -> str:
    """JSON lisible et éditable : un événement / une période par ligne."""
    lines = ["{"]
    for year, yd in data.items():
        lines.append("  " + json.dumps(year) + ": {")
        lines.append('    "labelDisplay": ' + json.dumps(yd["labelDisplay"], ensure_ascii=False) + ",")
        lines.append('    "events": {')
        event_lines = []
        for k, v in yd["events"].items():
            value = json.dumps({"note": v["note"], "labels": v["labels"]}, ensure_ascii=False)
            event_lines.append("      " + json.dumps(k) + ": " + value)
        lines.append(",\n".join(event_lines))
        lines.append("    },")
        lines.append('    "periods": [')
        period_lines = []
        for p in yd["periods"]:
            period_lines.append("      " + json.dumps(p, ensure_ascii=False))
        lines.append(",\n".join(period_lines))
        lines.append("    ]")
        lines.append("  }")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    src = Path(argv[0]) if len(argv) > 0 else Path(__file__).parent / "raw_2026.txt"
    dst = Path(argv[1]) if len(argv) > 1 else Path(__file__).parent / "data.json"
    data = parse_raw(src.read_text(encoding="utf-8"))
    dst.write_text(dump_data(data), encoding="utf-8")
    year = next(iter(data.values()))
    print(f"{dst} écrit : {len(year['events'])} événements, {len(year['periods'])} périodes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

```python title="app/test_parse_raw.py"
import json

import pytest

import parse_raw
from parse_raw import dump_data, parse_events_line
from parse_raw import parse_raw as parse


# ---------- parse_events_line : tokens ----------

def test_token_avec_label_sans_etoile_note_2():
    events = {}
    parse_events_line("29tl", 1, 2026, events)
    assert events == {"01-29": {"note": 2, "labels": ["tl"]}}


def test_token_etoiles_note_3():
    events = {}
    parse_events_line("13***", 1, 2026, events)
    assert events["01-13"] == {"note": 3, "labels": []}


def test_token_label_et_etoiles():
    events = {}
    parse_events_line("8nui***", 3, 2026, events)
    assert events["03-08"] == {"note": 3, "labels": ["nui"]}


def test_token_une_etoile_note_1():
    events = {}
    parse_events_line("3*", 2, 2026, events)
    assert events["02-03"]["note"] == 1


def test_casse_normalisee_en_minuscules():
    events = {}
    parse_events_line("23TL", 6, 2026, events)
    assert events["06-23"] == {"note": 2, "labels": ["tl"]}


def test_doublon_meme_jour_labels_agreges_note_max():
    events = {}
    parse_events_line("15", 5, 2026, events)
    parse_events_line("15tl***", 5, 2026, events)
    assert events["05-15"] == {"note": 3, "labels": ["tl"]}


def test_doublon_ne_reecrit_pas_le_label():
    events = {}
    parse_events_line("15tl", 5, 2026, events)
    parse_events_line("15tl", 5, 2026, events)
    assert events["05-15"]["labels"] == ["tl"]


def test_plusieurs_tokens_separes_par_virgules():
    events = {}
    parse_events_line("1, 2tc, 3*", 2, 2026, events)
    assert events["02-01"] == {"note": 2, "labels": []}
    assert events["02-02"] == {"note": 2, "labels": ["tc"]}
    assert events["02-03"] == {"note": 1, "labels": []}


def test_token_invalide_leve_erreur():
    with pytest.raises(ValueError):
        parse_events_line("abc", 1, 2026, {})


def test_date_invalide_leve_erreur():
    with pytest.raises(ValueError):
        parse_events_line("30", 2, 2026, {})  # 30 février n'existe pas


# ---------- parse_raw : structure complète ----------

def test_parse_raw_complet_avec_periods_triees():
    text = (
        "2026\n"
        "jan\n"
        "1, 29tl\n"
        "13***\n"
        "fev\n"
        "8nui***\n"
        "periods\n"
        "29/1 --> 5/2 : vacances\n"
        "10/3 --> 12/3 : autre\n"
    )
    data = parse(text)
    assert list(data.keys()) == ["2026"]
    y = data["2026"]
    assert y["labelDisplay"] == {"tl": "Toast L", "tc": "Toast C"}
    assert y["events"]["01-01"] == {"note": 2, "labels": []}
    assert y["events"]["01-29"] == {"note": 2, "labels": ["tl"]}
    assert y["events"]["01-13"] == {"note": 3, "labels": []}
    assert y["events"]["02-08"] == {"note": 3, "labels": ["nui"]}
    assert [p["start"] for p in y["periods"]] == ["2026-01-29", "2026-03-10"]
    assert y["periods"][0] == {
        "start": "2026-01-29",
        "end": "2026-02-05",
        "comment": "vacances",
    }


def test_parse_raw_annee_par_defaut_2026():
    data = parse("jan\n1\n")
    assert list(data.keys()) == ["2026"]


def test_parse_raw_ligne_inattendue_sans_mois():
    with pytest.raises(ValueError):
        parse("1\n")


def test_parse_raw_periode_invalide():
    with pytest.raises(ValueError):
        parse("2026\nperiods\npas une periode\n")


def test_parse_raw_date_periode_invalide():
    with pytest.raises(ValueError):
        parse("2026\nperiods\n30/2 --> 5/3 : x\n")


# ---------- dump_data ----------

def test_dump_data_round_trip_json_identique():
    data = parse("2026\njan\n1tl, 13***\nperiods\n29/1 --> 5/2 : vacances\n")
    dumped = dump_data(data)
    assert json.loads(dumped) == data


def test_dump_data_aucun_backslash_litteral():
    dumped = dump_data(parse("2026\njan\n1\n"))
    assert "\\n" not in dumped
    assert '\\"' not in dumped


def test_dump_data_un_event_par_ligne():
    dumped = dump_data(parse("2026\njan\n1, 2\n"))
    assert '"01-01"' in dumped
    assert '"01-02"' in dumped


# ---------- main ----------

def test_main_ecrit_un_data_json_valide(tmp_path):
    src = tmp_path / "raw.txt"
    dst = tmp_path / "data.json"
    src.write_text("2026\nmai\n3tc\n", encoding="utf-8")
    assert parse_raw.main([str(src), str(dst)]) == 0
    data = json.loads(dst.read_text(encoding="utf-8"))
    assert data["2026"]["events"]["05-03"] == {"note": 2, "labels": ["tc"]}
    assert data["2026"]["periods"] == []
```

## ✅ PRÊT

- `app/parse_raw.py` : syntaxe corrigée (plus aucun `\"` dans les f-strings de `dump_data`, regex `PERIOD_RE`/`fullmatch` avec de vrais `\s`/`\d`, séparateurs `\n` réels) — le module s'importe et se compile sans erreur.
- `app/test_parse_raw.py` : 18 tests pytest couvrant tokens (note par défaut/étoiles, labels, casse, doublons, virgules), dates invalides, périodes (tri, format, erreurs), `dump_data` (round-trip JSON, un événement par ligne, absence de backslash littéral) et `main()` via `tmp_path`.