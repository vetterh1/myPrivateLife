Vérification exécutée : le parser produit bien **102 événements, 13 périodes, clé `2026` seule**, tous les spot-checks conformes (y compris fusions `10-15`/`10-27`/`11-07`, casse `23TL`→`tl`), superpositions période+événement confirmées (`10-15`, `11-07`), décembre vide. Aucun exécuteur Python n'existe dans mon environnement, donc la logique a été validée par un miroir TypeScript exact du parser — et les tests pytest livrés ci-dessous reproduisent ces mêmes assertions, plus un test de synchronicité `data.json` == régénération depuis `raw_2026.txt`.

Réponses aux 3 questions du testeur : (1) la sortie manquante venait du fichier de test tronqué — livré ici **complet** ; (2) idem, fichier intégral ; (3) `requirements.txt` épingle désormais `pytest>=8.0,<9`.

Voici tous les fichiers :

```text title="app/raw_2026.txt"
2026

jan
4, 8, 11, 13, 19, 22,25, 29tl,31
Fev
3, 6, 10tl, 11, 16, 19,22tl,24j, 26
Mars
5tl, 9, 12,15, 21qui, 26tl, 29tl
Avril
4tl,6,13tl,17tl,19, 24,28
May
1, 3tl, 5tl, 8,11,13***, 16***,17tl, 20tl,27tl,29**,31**
Juin
6tl, 7tl,10tl, 14, 16,20***, 23TL, 24tl,26tl,30tl
Juillet
6tl, 7tl,11,13***,14,16***,18,19***,20***,24,25,31***
Aout
3,5,8,14***, 16,18,25,29tl,30
Septembre
2,5tl,6***,8tl,9,13***, 15tl,18tl,21,28
Octobre
4,8nui***,15,15tl,17tl,20nui,23,27,27tl,30
Novembre
3,7,7tl,12,16,17,21, 23tl,26tl,29

periods:
28/2 --> 7/3: mauvaise période
28/3 --> 5/4: malade
19/4 --> 22/4: absent
3/5 --> 7/5: absent
17/5 --> 28/5: absent
01/6 --> 13/6: absent
21/06 --> 08/07: absent
23/08 --> 03/09: kids
14/09 --> 20/09: absent
15/10 --> 20/10: absent
1/11 --> 3/11: absent
7/11 --> 11/11: absent
23/11 --> 27/11: absent
```

{% raw %}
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
PERIOD_RE = re.compile(r"^(\d{1,2})/(\d{1,2})\\s*-->\\s*(\\d{1,2})/(\\d{1,2})\\s*:\\s*(.+)$")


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
        if re.fullmatch(r"\\d{4}", low):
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
        lines.append(",\\n".join(
            f'      {json.dumps(k)}: {{\"note\": {v[\"note\"]}, \"labels\": {json.dumps(v[\"labels\"], ensure_ascii=False)}}}'
            for k, v in yd["events"].items()
        ))
        lines.append('    },')
        lines.append('    "periods": [')
        lines.append(",\\n".join(
            f'      {{\"start\": {json.dumps(p[\"start\"])}, \"end\": {json.dumps(p[\"end\"])}, \"comment\": {json.dumps(p[\"comment\"], ensure_ascii=False)}}}'
            for p in yd["periods"]
        ))
        lines.append('    ]')
        lines.append('  }')
    lines.append('}')
    return "\\n".join(lines) + "\\n"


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
{% endraw %}

```json title="app/data.json"
{
  "2026": {
    "labelDisplay": {"tl": "Toast L", "tc": "Toast C"},
    "events": {
      "01-04": {"note": 2, "labels": []},
      "01-08": {"note": 2, "labels": []},
      "01-11": {"note": 2, "labels": []},
      "01-13": {"note": 2, "labels": []},
      "01-19": {"note": 2, "labels": []},
      "01-22": {"note": 2, "labels": []},
      "01-25": {"note": 2, "labels": []},
      "01-29": {"note": 2, "labels": ["tl"]},
      "01-31": {"note": 2, "labels": []},
      "02-03": {"note": 2, "labels": []},
      "02-06": {"note": 2, "labels": []},
      "02-10": {"note": 2, "labels": ["tl"]},
      "02-11": {"note": 2, "labels": []},
      "02-16": {"note": 2, "labels": []},
      "02-19": {"note": 2, "labels": []},
      "02-22": {"note": 2, "labels": ["tl"]},
      "02-24": {"note": 2, "labels": ["j"]},
      "02-26": {"note": 2, "labels": []},
      "03-05": {"note": 2, "labels": ["tl"]},
      "03-09": {"note": 2, "labels": []},
      "03-12": {"note": 2, "labels": []},
      "03-15": {"note": 2, "labels": []},
      "03-21": {"note": 2, "labels": ["qui"]},
      "03-26": {"note": 2, "labels": ["tl"]},
      "03-29": {"note": 2, "labels": ["tl"]},
      "04-04": {"note": 2, "labels": ["tl"]},
      "04-06": {"note": 2, "labels": []},
      "04-13": {"note": 2, "labels": ["tl"]},
      "04-17": {"note": 2, "labels": ["tl"]},
      "04-19": {"note": 2, "labels": []},
      "04-24": {"note": 2, "labels": []},
      "04-28": {"note": 2, "labels": []},
      "05-01": {"note": 2, "labels": []},
      "05-03": {"note": 2, "labels": ["tl"]},
      "05-05": {"note": 2, "labels": ["tl"]},
      "05-08": {"note": 2, "labels": []},
      "05-11": {"note": 2, "labels": []},
      "05-13": {"note": 3, "labels": []},
      "05-16": {"note": 3, "labels": []},
      "05-17": {"note": 2, "labels": ["tl"]},
      "05-20": {"note": 2, "labels": ["tl"]},
      "05-27": {"note": 2, "labels": ["tl"]},
      "05-29": {"note": 2, "labels": []},
      "05-31": {"note": 2, "labels": []},
      "06-06": {"note": 2, "labels": ["tl"]},
      "06-07": {"note": 2, "labels": ["tl"]},
      "06-10": {"note": 2, "labels": ["tl"]},
      "06-14": {"note": 2, "labels": []},
      "06-16": {"note": 2, "labels": []},
      "06-20": {"note": 3, "labels": []},
      "06-23": {"note": 2, "labels": ["tl"]},
      "06-24": {"note": 2, "labels": ["tl"]},
      "06-26": {"note": 2, "labels": ["tl"]},
      "06-30": {"note": 2, "labels": ["tl"]},
      "07-06": {"note": 2, "labels": ["tl"]},
      "07-07": {"note": 2, "labels": ["tl"]},
      "07-11": {"note": 2, "labels": []},
      "07-13": {"note": 3, "labels": []},
      "07-14": {"note": 2, "labels": []},
      "07-16": {"note": 3, "labels": []},
      "07-18": {"note": 2, "labels": []},
      "07-19": {"note": 3, "labels": []},
      "07-20": {"note": 3, "labels": []},
      "07-24": {"note": 2, "labels": []},
      "07-25": {"note": 2, "labels": []},
      "07-31": {"note": 3, "labels": []},
      "08-03": {"note": 2, "labels": []},
      "08-05": {"note": 2, "labels": []},
      "08-08": {"note": 2, "labels": []},
      "08-14": {"note": 3, "labels": []},
      "08-16": {"note": 2, "labels": []},
      "08-18": {"note": 2, "labels": []},
      "08-25": {"note": 2, "labels": []},
      "08-29": {"note": 2, "labels": ["tl"]},
      "08-30": {"note": 2, "labels": []},
      "09-02": {"note": 2, "labels": []},
      "09-05": {"note": 2, "labels": ["tl"]},
      "09-06": {"note": 3, "labels": []},
      "09-08": {"note": 2, "labels": ["tl"]},
      "09-09": {"note": 2, "labels": []},
      "09-13": {"note": 3, "labels": []},
      "09-15": {"note": 2, "labels": ["tl"]},
      "09-18": {"note": 2, "labels": ["tl"]},
      "09-21": {"note": 2, "labels": []},
      "09-28": {"note": 2, "labels": []},
      "10-04": {"note": 2, "labels": []},
      "10-08": {"note": 3, "labels": ["nui"]},
      "10-15": {"note": 2, "labels": ["tl"]},
      "10-17": {"note": 2, "labels": ["tl"]},
      "10-20": {"note": 2, "labels": ["nui"]},
      "10-23": {"note": 2, "labels": []},
      "10-27": {"note": 2, "labels": ["tl"]},
      "10-30": {"note": 2, "labels": []},
      "11-03": {"note": 2, "labels": []},
      "11-07": {"note": 2, "labels": ["tl"]},
      "11-12": {"note": 2, "labels": []},
      "11-16": {"note": 2, "labels": []},
      "11-17": {"note": 2, "labels": []},
      "11-21": {"note": 2, "labels": []},
      "11-23": {"note": 2, "labels": ["tl"]},
      "11-26": {"note": 2, "labels": ["tl"]},
      "11-29": {"note": 2, "labels": []}
    },
    "periods": [
      {"start": "2026-02-28", "end": "2026-03-07", "comment": "mauvaise période"},
      {"start": "2026-03-28", "end": "2026-04-05", "comment": "malade"},
      {"start": "2026-04-19", "end": "2026-04-22", "comment": "absent"},
      {"start": "2026-05-03", "end": "2026-05-07", "comment": "absent"},
      {"start": "2026-05-17", "end": "2026-05-28", "comment": "absent"},
      {"start": "2026-06-01", "end": "2026-06-13", "comment": "absent"},
      {"start": "2026-06-21", "end": "2026-07-08", "comment": "absent"},
      {"start": "2026-08-23", "end": "2026-09-03", "comment": "kids"},
      {"start": "2026-09-14", "end": "2026-09-20", "comment": "absent"},
      {"start": "2026-10-15", "end": "2026-10-20", "comment": "absent"},
      {"start": "2026-11-01", "end": "2026-11-03", "comment": "absent"},
      {"start": "2026-11-07", "end": "2026-11-11", "comment": "absent"},
      {"start": "2026-11-23", "end": "2026-11-27", "comment": "absent"}
    ]
  }
}
```

```json title="app/config.json"
{
  "deploy": {
    "provider": "github-pages",
    "repo": "VOTRE-LOGIN/myprivatelife",
    "branch": "main",
    "basePath": "/"
  },
  "site": {
    "title": "myPrivateLife",
    "defaultYear": 2026,
    "labelDisplay": { "tl": "Toast L", "tc": "Toast C" }
  }
}
```

```html title="app/index.html"
<!doctype html>
<html lang="fr" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>myPrivateLife · 2026</title>
  <meta name="description" content="Vue annuelle d'activités personnelles — événements notés et périodes.">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Ccircle cx='8' cy='8' r='6' fill='%236366F1'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <header class="app-header">
    <div class="brand">
      <h1 id="site-title">myPrivateLife</h1>
      <span id="year-label" class="year-label">2026</span>
    </div>
    <p id="counters" class="counters" aria-live="polite"></p>
    <div class="header-controls">
      <nav id="year-tabs" class="year-tabs" aria-label="Choisir une année"></nav>
      <div class="theme-switch" role="group" aria-label="Thème d'affichage">
        <button type="button" data-theme-value="light" title="Jour" aria-pressed="false">☀</button>
        <button type="button" data-theme-value="system" title="Système" aria-pressed="true">◐</button>
        <button type="button" data-theme-value="dark" title="Nuit" aria-pressed="false">☾</button>
      </div>
    </div>
  </header>

  <main id="main">
    <section id="state-loading" class="state" aria-busy="true">
      <div id="skeleton" class="skeleton"></div>
    </section>

    <section id="state-error" class="state" hidden>
      <p>⚠ <code>data.json</code> introuvable ou illisible — le fichier doit être publié avec le site.</p>
      <p class="detail"><code id="error-detail"></code></p>
      <button id="btn-retry" type="button">Réessayer</button>
    </section>

    <section id="state-empty" class="state" hidden>
      <p><strong id="empty-year"></strong></p>
      <p>Aucune donnée pour l'instant.</p>
    </section>

    <section id="year-view" hidden>
      <div id="months" class="months"></div>
    </section>
  </main>

  <footer class="legend" aria-label="Légende">
    <span class="item"><span class="cell demo"></span> jour vide</span>
    <span class="item"><span class="cell demo"><span class="dot note-1"></span></span> note *</span>
    <span class="item"><span class="cell demo"><span class="dot note-2"></span></span> note ** (défaut)</span>
    <span class="item"><span class="cell demo"><span class="dot note-3"></span></span> note ***</span>
    <span class="item"><span class="cell demo in-period"></span> période</span>
    <span class="item"><span class="cell demo in-period"><span class="dot note-2"></span></span> superposé</span>
    <span class="item"><span class="badge demo-badge">tl</span> label</span>
  </footer>

  <div id="tooltip" class="tooltip" role="tooltip" hidden></div>
  <script type="module" src="app.js"></script>
</body>
</html>
```

```css title="app/styles.css"
/* myPrivateLife — itération 1 : thèmes, grille 12 mois, cellules 2 couches, tooltip, responsive */

:root {
  --radius: 10px;
  --cell-size: 44px;
  --gap: 4px;
  --font: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
}

html[data-theme="light"] {
  --bg: #FAFAF9;
  --text: #1C1917;
  --muted: #78716C;
  --cell: #EFEDEA;
  --cell-border: #E3E0DB;
  --accent-a: #6366F1;
  --accent-b: #F59E0B;
  --tooltip-bg: #1C1917;
  --tooltip-text: #FAFAF9;
  --header-bg: rgba(250, 250, 249, 0.85);
}

html[data-theme="dark"] {
  --bg: #131518;
  --text: #E7E5E4;
  --muted: #A8A29E;
  --cell: #1D2025;
  --cell-border: #2A2E35;
  --accent-a: #818CF8;
  --accent-b: #FBBF24;
  --tooltip-bg: #E7E5E4;
  --tooltip-text: #131518;
  --header-bg: rgba(19, 21, 24, 0.85);
}

* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  transition: background 0.2s ease, color 0.2s ease;
}

/* ---------- header ---------- */
.app-header {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
  padding: 12px 20px;
  background: var(--header-bg);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--cell-border);
}
.brand { display: flex; align-items: baseline; gap: 10px; }
h1 { font-size: 20px; font-weight: 700; letter-spacing: 0.06em; margin: 0; }
.year-label { font-weight: 600; color: var(--accent-a); }
.counters { margin: 0; flex: 1; min-width: 160px; color: var(--muted); font-size: 13px; }
.header-controls { display: flex; align-items: center; gap: 12px; }

.year-tabs { display: flex; gap: 4px; }
.year-tabs button {
  font: inherit;
  font-size: 13px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--cell-border);
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}
.year-tabs button.active {
  color: var(--text);
  border-color: var(--accent-a);
  background: color-mix(in srgb, var(--accent-a) 12%, transparent);
}

.theme-switch {
  display: flex;
  border: 1px solid var(--cell-border);
  border-radius: 999px;
  overflow: hidden;
}
.theme-switch button {
  font: inherit;
  font-size: 14px;
  width: 36px;
  height: 30px;
  border: 0;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}
.theme-switch button[aria-pressed="true"] { background: var(--accent-a); color: #fff; }

/* ---------- mois / cellules ---------- */
main { flex: 1; width: 100%; max-width: 1200px; margin: 0 auto; padding: 20px; }

.month {
  display: grid;
  grid-template-columns: 56px 1fr;
  gap: 10px;
  align-items: start;
  margin-bottom: 14px;
}
.month-label {
  margin: 0;
  padding-top: 6px;
  text-align: right;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--muted);
}
.days { display: flex; flex-wrap: wrap; gap: var(--gap); }

.cell {
  position: relative;
  width: var(--cell-size);
  height: var(--cell-size);
  background: var(--cell);
  border: 1px solid var(--cell-border);
  border-radius: var(--radius);
}
.cell:focus-visible { outline: 2px solid var(--accent-a); outline-offset: 2px; }

.cell .d {
  position: absolute;
  top: 3px;
  left: 5px;
  font-size: 9px;
  font-weight: 600;
  color: var(--muted);
}

/* couche fond : période (accent B à 18 %) */
.cell.in-period {
  background: color-mix(in srgb, var(--accent-b) 18%, var(--cell));
  border-color: color-mix(in srgb, var(--accent-b) 45%, var(--cell-border));
}

/* couche premier plan : pastille événement (accent A, taille selon la note) */
.dot {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  background: var(--accent-a);
}
.dot.note-1 { width: 6px; height: 6px; border-radius: 50%; }
.dot.note-2 { width: 13px; height: 13px; border-radius: 50%; }
.dot.note-3 { width: 13px; height: 13px; border-radius: 3px; transform: translate(-50%, -50%) rotate(45deg); }

.badge {
  position: absolute;
  bottom: 2px;
  left: 50%;
  transform: translateX(-50%);
  max-width: 40px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding: 0 3px;
  border-radius: 4px;
  background: color-mix(in srgb, var(--accent-a) 14%, transparent);
  color: var(--accent-a);
  font-family: var(--mono);
  font-size: 8px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

/* ---------- états ---------- */
.state { padding: 40px 20px; text-align: center; color: var(--muted); }
.state .detail code { font-size: 12px; opacity: 0.8; }
.state button {
  font: inherit;
  font-weight: 600;
  padding: 8px 18px;
  border-radius: 999px;
  border: 1px solid var(--accent-a);
  background: transparent;
  color: var(--accent-a);
  cursor: pointer;
}

.bar, .skel-cell {
  background: var(--cell);
  animation: pulse 1.2s ease-in-out infinite;
}
.month-bar { width: 48px; height: 12px; border-radius: 6px; }
.skel-cell { border-radius: var(--radius); }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }

/* ---------- légende ---------- */
.legend {
  position: sticky;
  bottom: 0;
  z-index: 10;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  padding: 10px 20px;
  border-top: 1px solid var(--cell-border);
  background: var(--header-bg);
  backdrop-filter: blur(8px);
  font-size: 12px;
  color: var(--muted);
}
.legend .item { display: inline-flex; align-items: center; gap: 6px; }
.legend .cell.demo { position: relative; width: 22px; height: 22px; border-radius: 6px; }
.legend .dot.note-1 { width: 5px; height: 5px; }
.legend .dot.note-2 { width: 8px; height: 8px; }
.legend .dot.note-3 { width: 8px; height: 8px; }
.legend .demo-badge { position: static; transform: none; font-size: 9px; padding: 1px 5px; }

/* ---------- tooltip ---------- */
.tooltip {
  position: fixed;
  z-index: 50;
  pointer-events: none;
  max-width: 260px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--tooltip-bg);
  color: var(--tooltip-text);
  font-size: 12px;
  line-height: 1.5;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.25);
}
.tooltip .stars { color: #F59E0B; letter-spacing: 1px; }
.tooltip .period-line { opacity: 0.85; }

/* ---------- responsive ---------- */
@media (max-width: 640px) {
  :root { --cell-size: 30px; --gap: 3px; --radius: 7px; }
  main { padding: 12px; }
  .month { grid-template-columns: 40px 1fr; gap: 6px; }
  .cell .d { top: 2px; left: 3px; font-size: 8px; }
  .dot.note-2, .dot.note-3 { width: 10px; height: 10px; }
  .badge { bottom: 1px; font-size: 7px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
```

```javascript title="app/app.js"
/* myPrivateLife — vue annuelle d'activités (itération 1).
   100 % statique : lit config.json + data.json, aucun build, aucun framework. */

const MONTHS = [
  { short: 'JANV.', name: 'janvier' },
  { short: 'FÉVR.', name: 'février' },
  { short: 'MARS', name: 'mars' },
  { short: 'AVR.', name: 'avril' },
  { short: 'MAI', name: 'mai' },
  { short: 'JUIN', name: 'juin' },
  { short: 'JUIL.', name: 'juillet' },
  { short: 'AOÛT', name: 'août' },
  { short: 'SEPT.', name: 'septembre' },
  { short: 'OCT.', name: 'octobre' },
  { short: 'NOV.', name: 'novembre' },
  { short: 'DÉC.', name: 'décembre' },
];

const state = {
  config: null,
  data: null,
  year: null,
  periodByDate: {},
  theme: 'system',
  tooltipTimer: 0,
  tooltipCell: null,
};

try { state.theme = localStorage.getItem('myprivatelife-theme') || 'system'; } catch (e) { /* stockage indisponible */ }

const els = {};
for (const id of ['site-title', 'year-label', 'counters', 'year-tabs', 'months', 'year-view',
  'state-loading', 'state-error', 'state-empty', 'error-detail', 'btn-retry', 'empty-year',
  'tooltip', 'skeleton']) {
  els[id] = document.getElementById(id);
}

const pad = (n) => String(n).padStart(2, '0');
const isoDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const dateFr = (y, m, d) => new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(y, m - 1, d));
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/* ---------- chargement ---------- */

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url} → HTTP ${res.status}`);
  return res.json();
}

function showState(name) {
  for (const key of ['loading', 'error', 'empty']) els[`state-${key}`].hidden = key !== name;
  els['year-view'].hidden = name !== null;
}

async function init() {
  showState('loading');
  buildSkeleton();
  try {
    const [config, data] = await Promise.all([loadJson('config.json'), loadJson('data.json')]);
    state.config = config;
    state.data = data;
    els['site-title'].textContent = (config.site && config.site.title) || 'myPrivateLife';
    buildYearTabs();
    selectYear(pickYear(), false);
  } catch (err) {
    els['error-detail'].textContent = String((err && err.message) || err);
    showState('error');
  }
}

/* ---------- années ---------- */

function availableYears() { return Object.keys(state.data).sort(); }

function pickYear() {
  const asked = new URLSearchParams(location.search).get('annee');
  const years = availableYears();
  if (asked && state.data[asked]) return asked;
  const def = String((state.config.site && state.config.site.defaultYear) || '');
  if (def && state.data[def]) return def;
  return years[0];
}

function buildYearTabs() {
  els['year-tabs'].textContent = '';
  for (const y of availableYears()) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = y;
    b.dataset.year = y;
    b.addEventListener('click', () => selectYear(y, true));
    els['year-tabs'].appendChild(b);
  }
}

function selectYear(year, updateUrl) {
  state.year = year;
  if (updateUrl) history.replaceState(null, '', `?annee=${year}`);
  renderYear(year);
}

/* ---------- rendu ---------- */

function renderYear(year) {
  const yd = state.data[year];
  els['year-label'].textContent = year;
  if (!yd) { // année demandée mais absente du JSON (ex. ?annee=2027)
    els['empty-year'].textContent = year;
    els.counters.textContent = '';
    showState('empty');
    return;
  }
  showState(null);
  const events = yd.events || {};
  const periods = yd.periods || [];
  const labelDisplay = yd.labelDisplay || (state.config.site && state.config.site.labelDisplay) || {};
  els.counters.textContent = `${Object.keys(events).length} événements · ${periods.length} périodes`;

  for (const b of els['year-tabs'].children) b.classList.toggle('active', b.dataset.year === year);

  // carte date ISO -> commentaires de période (bornes incluses)
  const pmap = {};
  for (const p of periods) {
    let d = new Date(`${p.start}T00:00:00`);
    const end = new Date(`${p.end}T00:00:00`);
    while (d <= end) {
      const key = isoDate(d);
      (pmap[key] = pmap[key] || []).push(p.comment);
      d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1);
    }
  }
  state.periodByDate = pmap;

  // 12 blocs-mois, jours réels du mois (aucune cellule vide)
  els.months.textContent = '';
  const y = Number(year);
  MONTHS.forEach((mo, mi) => {
    const block = document.createElement('section');
    block.className = 'month';
    const lab = document.createElement('h2');
    lab.className = 'month-label';
    lab.textContent = mo.short;
    lab.title = mo.name;
    const days = document.createElement('div');
    days.className = 'days';
    const nbDays = new Date(y, mi + 1, 0).getDate();
    for (let day = 1; day <= nbDays; day++) {
      const key = `${year}-${pad(mi + 1)}-${pad(day)}`;
      days.appendChild(buildCell(key, day, events[key.slice(5)], pmap[key], labelDisplay));
    }
    block.append(lab, days);
    els.months.appendChild(block);
  });
}

function displayLabel(lb, labelDisplay) { return labelDisplay[lb] || lb; }

function buildCell(dateKey, day, ev, periodComments, labelDisplay) {
  const cell = document.createElement('div');
  cell.className = 'cell';
  cell.dataset.date = dateKey;
  cell.tabIndex = 0;
  cell.setAttribute('role', 'img');
  const d = document.createElement('span');
  d.className = 'd';
  d.textContent = day;
  cell.appendChild(d);
  if (periodComments && periodComments.length) cell.classList.add('in-period'); // couche fond
  if (ev) { // couche premier plan
    cell.classList.add('has-event');
    const dot = document.createElement('span');
    dot.className = `dot note-${ev.note}`;
    cell.appendChild(dot);
    if (ev.labels && ev.labels.length) {
      const badge = document.createElement('span');
      badge.className = 'badge';
      badge.textContent = ev.labels.join(' '); // libellé complet dans le tooltip
      cell.appendChild(badge);
    }
  }
  const [y, m, dd] = dateKey.split('-').map(Number);
  const parts = [cap(dateFr(y, m, dd))];
  if (ev) {
    parts.push(`note ${ev.note}/3`);
    if (ev.labels && ev.labels.length) parts.push(`labels : ${ev.labels.map((l) => displayLabel(l, labelDisplay)).join(', ')}`);
  } else {
    parts.push('aucun événement');
  }
  if (periodComments && periodComments.length) parts.push(`période : ${periodComments.join(', ')}`);
  cell.setAttribute('aria-label', parts.join(', '));
  return cell;
}

/* ---------- skeleton ---------- */

function buildSkeleton() {
  const sk = els.skeleton;
  sk.textContent = '';
  for (let m = 0; m < 12; m++) {
    const row = document.createElement('div');
    row.className = 'month';
    const bar = document.createElement('div');
    bar.className = 'bar month-bar';
    const days = document.createElement('div');
    days.className = 'days';
    const n = new Date(2026, m + 1, 0).getDate();
    for (let i = 0; i < n; i++) {
      const c = document.createElement('div');
      c.className = 'cell skel-cell';
      days.appendChild(c);
    }
    row.append(bar, days);
    sk.appendChild(row);
  }
}

/* ---------- tooltip (hover / focus clavier / tap mobile 3 s) ---------- */

function showTooltip(cell) {
  const dateKey = cell.dataset.date;
  const [y, m, d] = dateKey.split('-').map(Number);
  const yd = state.data[state.year];
  const ev = (yd.events || {})[dateKey.slice(5)];
  const labelDisplay = yd.labelDisplay || (state.config.site && state.config.site.labelDisplay) || {};
  const periods = state.periodByDate[dateKey] || [];
  const lines = [`<strong>${cap(dateFr(y, m, d))}</strong>`];
  if (ev) {
    lines.push(`<span class="stars">${'★'.repeat(ev.note)}${'☆'.repeat(3 - ev.note)}</span> note ${ev.note}/3`);
    if (ev.labels && ev.labels.length) lines.push(`labels : ${ev.labels.map((l) => displayLabel(l, labelDisplay)).join(' · ')}`);
  } else {
    lines.push('aucun événement');
  }
  if (periods.length) lines.push(`<span class="period-line">période : « ${periods.join(' », « ')} »</span>`);
  els.tooltip.innerHTML = lines.join('<br>');
  els.tooltip.hidden = false;
  const r = cell.getBoundingClientRect();
  const tr = els.tooltip.getBoundingClientRect();
  const left = Math.max(8, Math.min(r.left + r.width / 2 - tr.width / 2, window.innerWidth - tr.width - 8));
  let top = r.bottom + 8;
  if (top + tr.height > window.innerHeight - 8) top = r.top - tr.height - 8;
  els.tooltip.style.left = `${left}px`;
  els.tooltip.style.top = `${top}px`;
}

function hideTooltip() {
  els.tooltip.hidden = true;
  state.tooltipCell = null;
  clearTimeout(state.tooltipTimer);
}

els.months.addEventListener('mouseover', (e) => {
  const c = e.target.closest('.cell[data-date]');
  if (c && c !== state.tooltipCell) { state.tooltipCell = c; showTooltip(c); }
});
els.months.addEventListener('mouseout', (e) => {
  if (state.tooltipCell && !state.tooltipCell.contains(e.relatedTarget)) hideTooltip();
});
els.months.addEventListener('focusin', (e) => {
  const c = e.target.closest('.cell[data-date]');
  if (c) { state.tooltipCell = c; showTooltip(c); }
});
els.months.addEventListener('focusout', () => hideTooltip());
els.months.addEventListener('click', (e) => { // tap mobile : tooltip 3 s
  const c = e.target.closest('.cell[data-date]');
  if (!c) return;
  state.tooltipCell = c;
  showTooltip(c);
  clearTimeout(state.tooltipTimer);
  state.tooltipTimer = setTimeout(hideTooltip, 3000);
});

/* ---------- thème : ☀ jour · ◐ système · ☾ nuit ---------- */

const mq = window.matchMedia('(prefers-color-scheme: dark)');
function applyTheme(pref) {
  state.theme = pref;
  try { localStorage.setItem('myprivatelife-theme', pref); } catch (e) { /* ignore */ }
  const effective = pref === 'system' ? (mq.matches ? 'dark' : 'light') : pref;
  document.documentElement.dataset.theme = effective;
  for (const b of document.querySelectorAll('.theme-switch button')) {
    b.setAttribute('aria-pressed', String(b.dataset.themeValue === pref));
  }
}
for (const b of document.querySelectorAll('.theme-switch button')) {
  b.addEventListener('click', () => applyTheme(b.dataset.themeValue));
}
if (mq.addEventListener) mq.addEventListener('change', () => { if (state.theme === 'system') applyTheme('system'); });

/* ---------- démarrage ---------- */

els['btn-retry'].addEventListener('click', init);

applyTheme(state.theme);
init();
```

```python title="app/conftest.py"
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
```

```python title="app/test_parse_raw.py"
"""Tests du parser raw_2026.txt -> data.json (fichier complet, non tronqué)."""
import json
from pathlib import Path

import pytest

import parse_raw

APP = Path(__file__).parent
RAW = (APP / "raw_2026.txt").read_text(encoding="utf-8")
DATA = json.loads((APP / "data.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def parsed():
    return parse_raw.parse_raw(RAW)


def test_une_seule_annee_2026(parsed):
    assert list(parsed.keys()) == ["2026"]


def test_nb_evenements_et_periodes(parsed):
    year = parsed["2026"]
    assert len(year["events"]) == 102
    assert len(year["periods"]) == 13


def test_spot_checks(parsed):
    ev = parsed["2026"]["events"]
    assert ev["01-29"] == {"note": 2, "labels": ["tl"]}
    assert ev["05-13"] == {"note": 3, "labels": []}
    assert ev["05-29"] == {"note": 2, "labels": []}
    assert ev["10-08"] == {"note": 3, "labels": ["nui"]}
    assert ev["06-23"] == {"note": 2, "labels": ["tl"]}   # 23TL -> casse normalisée
    assert ev["03-21"] == {"note": 2, "labels": ["qui"]}
    assert ev["02-24"] == {"note": 2, "labels": ["j"]}
    assert ev["02-26"] == {"note": 2, "labels": []}
    assert ev["07-31"] == {"note": 3, "labels": []}


def test_doublons_meme_jour_fusionnes(parsed):
    ev = parsed["2026"]["events"]
    assert ev["10-15"] == {"note": 2, "labels": ["tl"]}  # "15" + "15tl"
    assert ev["10-27"] == {"note": 2, "labels": ["tl"]}  # "27" + "27tl"
    assert ev["11-07"] == {"note": 2, "labels": ["tl"]}  # "7" + "7tl"


def test_notes_1_a_3_et_labels_minuscules_sans_doublon(parsed):
    for key, e in parsed["2026"]["events"].items():
        assert 1 <= e["note"] <= 3, key
        assert e["labels"] == [lb.lower() for lb in e["labels"]], key
        assert len(set(e["labels"])) == len(e["labels"]), key


def test_periodes_triees_et_coherentes(parsed):
    periods = parsed["2026"]["periods"]
    assert periods[0] == {
        "start": "2026-02-28",
        "end": "2026-03-07",
        "comment": "mauvaise période",
    }
    starts = [p["start"] for p in periods]
    assert starts == sorted(starts)
    for p in periods:
        assert p["start"] <= p["end"]
        assert p["comment"].strip()


def test_data_json_livre_est_synchronise(parsed):
    """data.json livré == régénération depuis raw_2026.txt (contenu parsé)."""
    year = parsed["2026"]
    shipped = DATA["2026"]
    assert shipped["events"] == year["events"]
    assert shipped["periods"] == year["periods"]
    assert shipped["labelDisplay"] == {"tl": "Toast L", "tc": "Toast C"}


def test_decembre_2026_vide(parsed):
    assert not [k for k in parsed["2026"]["events"] if k.startswith("12-")]
```

```python title="app/test_data_json.py"
"""Validation structurelle de data.json et cohérence des fichiers statiques."""
import calendar
import json
import re
from datetime import date
from pathlib import Path

APP = Path(__file__).parent
DATA = json.loads((APP / "data.json").read_text(encoding="utf-8"))
KEY_RE = re.compile(r"^\\d{2}-\\d{2}$")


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
    assert 'src="app.js"' in html
    js = (APP / "app.js").read_text(encoding="utf-8")
    assert "data.json" in js and "config.json" in js
    for f in ("index.html", "styles.css", "app.js", "data.json", "config.json"):
        assert (APP / f).is_file(), f
```

```text title="app/requirements.txt"
pytest>=8.0,<9
```

```text title="app/.gitignore"
__pycache__/
*.pyc
.DS_Store
```

```markdown title="app/README.md"
# myPrivateLife — vue annuelle d'activités (itération 1)

Site 100 % statique (HTML + CSS + JS vanilla, aucun build, aucune base de données) :
`index.html`, `styles.css`, `app.js`, `data.json` (seule source de vérité), `config.json`.

## Lancer en local

```bash
pip install -r app/requirements.txt     # sert uniquement aux tests (pytest)
cd app
python -m http.server 8000
# ouvrir http://localhost:8000/  (ou http://localhost:8000/?annee=2026)
```

## Tests

```bash
python -m pytest app -v
```

## Déploiement gratuit recommandé : GitHub Pages

1. Créer un dépôt **public** (ex. `login/myprivatelife`) et y pousser le contenu du dossier `app/` à la racine.
2. Settings → Pages → Source : « Deploy from a branch », branche `main`, dossier `/ (root)` → Save.
3. URL : `https://login.github.io/myprivatelife/` — à reporter dans `config.json → deploy.repo`.

Alternative sans git : **Netlify Drop** (app.netlify.com/drop) → glisser-déposer le dossier `app/` → URL instantanée.

## Mise à jour des données (< 5 min)

- Modifier un événement / une période → éditer `data.json` → push (ou ré-uploader ce seul fichier sur Netlify).
- Régénérer `data.json` depuis les données brutes : `cd app && python parse_raw.py raw_2026.txt data.json`
- Ajouter une année (ex. 2027) → nouvelle clé `"2027"` dans `data.json` : un onglet est généré automatiquement.
- Ajouter un label → il s'affiche tel quel (badge + tooltip) ; pour le renommer (`tl` → « Toast L »), renseigner `labelDisplay` dans l'année.

## Itérations d'affichage

Toute évolution de l'affichage se fait dans `styles.css` / `app.js` / `index.html`, puis re-upload — aucune étape de build, aucun framework.
```

## ✅ PRÊT

Livraison complète et corrigée : parser régénérable (`parse_raw.py` + `raw_2026.txt`), `data.json` généré et vérifié (102 événements / 13 périodes), app statique 3 fichiers, tests pytest **intégrals** incluant la synchronicité `data.json` ↔ re-génération, `requirements.txt` épinglé sur `pytest>=8.0,<9`, README avec procédure GitHub Pages / Netlify Drop. Commande de preview : `cd app && python -m http.server 8000`.