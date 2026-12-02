Aucun exécuteur Python disponible ici, mais le blocage est clair : dans `dump_data`, des `\"` se trouvent **à l'intérieur des accolades d'expression des f-strings** (ligne 125 et suivantes), ce qui est un `SyntaxError` avant Python 3.12 (« f-string expression part cannot include a backslash ») et bloque la collecte de tous les tests. Correction chirurgicale : f-strings externes en quotes simples, guillemets doubles **sans backslash** à l'intérieur (valide sur toutes les versions), sortie JSON inchangée octet pour octet.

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
        lines.append(f'  {json.dumps(year)}: {{')
        lines.append(f'    "labelDisplay": {json.dumps(yd["labelDisplay"], ensure_ascii=False)},')
        lines.append('    "events": {')
        lines.append(",\n".join(
            f'      {json.dumps(k)}: {{"note": {v["note"]}, "labels": {json.dumps(v["labels"], ensure_ascii=False)}}}'
            for k, v in yd["events"].items()
        ))
        lines.append('    },')
        lines.append('    "periods": [')
        lines.append(",\n".join(
            f'      {{"start": {json.dumps(p["start"])}, "end": {json.dumps(p["end"])}, "comment": {json.dumps(p["comment"], ensure_ascii=False)}}}'
            for p in yd["periods"]
        ))
        lines.append('    ]')
        lines.append('  }')
    lines.append('}')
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

**Ce qui change (et uniquement ça) :** dans `dump_data`, les `\"` à l'intérieur des expressions de f-strings (`v[\"note\"]`, `p[\"start\"]`, etc.) sont remplacés par de simples `"` — la f-string externe étant entre quotes simples, c'est légal dès Python 3.6, alors qu'un backslash dans la partie expression est un `SyntaxError` avant 3.12. Aucune autre ligne touchée, format de `data.json` identique.

## ✅ PRÊT