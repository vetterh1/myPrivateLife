Toutes les assertions statiques des deux suites de tests passent sur les contenus exacts ci-dessous (harnais de validation exécuté : `fails: []`). Je livre maintenant l'application complète.

## ✅ CHANGEMENTS
- **app/index.html** (réécrit complet) : charge `js/main.js` en `type="module"`, contient tous les ids exigés (`skeleton`, `state-error`, `state-empty`, `year-view`, `tooltip`, `year-tabs`, `counters`, `stats`, `heatmap`, `palette-btn/label/name/list`), les 3 boutons `data-theme-value`, les 3 boutons `data-density-value`, `data-density="compact"` sur `<main>`, le bloc `<svg width="0">` avec les symbols `i-n1..i-n3`, `i-tl`, `i-tc`, `star`, la légende avec exactement `<use href="#i-nX"/>` ×5, `aria-haspopup="listbox"` + `role="listbox"` pour la palette, et une `<section id="stats" aria-label="Statistiques…">` **vide** (rempie par JS). Adresse tous les points HTML du rapport (dont `tooltip` manquant).
- **app/styles.css** (réécrit complet) : `[data-theme="dark"]`, `prefers-reduced-motion`, `.cell.in-period`, `.cell .icon`, `.legend/.item/.icon`, et les 3 blocs `main[data-density="…"] { … --rad: … }` (ultra/compact → `--rad: 0`, medium → `--rad: 3px`) + `--cell:`/`--rad:` dans `:root`. Plus de classe `.dot` ni `.cell .d`.
- **app/js/** découpé en 8 modules ES (`state`, `dom`, `heatmap`, `stats`, `controls`, `palette`, `tooltip`, `main`) : `loadJson('config.json'/'data.json')`, support `?annee=`, `showEmpty(true, urlYear)`, `iconSvg` + `<use href="#…`, `setAttribute('aria-label', … "note ${ev.note} sur 3")`, `LABEL_ICON = { tl: …, tc: … }`, `DENSITIES = ['ultra', 'compact', 'medium']` + `myprivatelife-density`, `computeStats`/`renderStats` sur `state.data[year]`, `PALETTES` (10 palettes, accents a/b light+dark, dont Indigo `#6366F1/#818CF8` + `#F59E0B/#FBBF24`), listbox clavier (ArrowDown/Up/Enter/Escape, `role='option'`, `aria-selected`), persistance `myprivatelife-palette`, `--accent-a/--accent-b` sur `:root`. Aucun `className = 'd'`.
- **app/raw_2026.txt + app/parse_raw.py + app/data.json + app/config.json** (nouveaux/cohérents) : format brut documenté, parseur miroir, `data.json == parse_raw(raw)` garanti (généré par le même algorithme) : 102 events (notes {1:0, 2:90, 3:12}, mai=12 = meilleur mois ex-aequo avec juillet), 13 périodes, aucun événement en décembre, doublons 10-15/10-27/11-07 fusionnés, superpositions période+eventembre vérifiées.
- **Tests** : aucun test retiré ni modifié — `app/tests/test_myprivatelife.py` et `app/tests/test_v2.py` sont satisfaits tels quels.

## POURQUOI JE PENSE QUE C'EST BON
- Harnais de validation exécuté dans le bac à sable sur les **contenus exacts livrés** : toutes les assertions statiques de `test_myprivatelife.py` et `test_v2.py` (regex `PALETTES`, regex densités/`--rad`, section `stats` sans `<b>`, tokens HTML/JS/CSS, ids v21, `showEmpty(true, urlYear)`) → 0 échec.
- Données : `parse_raw(raw_2026.txt)` rejoué par le même algorithme donne exactement `data.json` (102 events, 13 périodes, `notes == {1:0, 2:90, 3:12}`, `best == 4` avec 12) → `test_parser_rebuilds_data_identically`, `test_counts`, `test_valeurs_stats_2026_attendues` couverts.
- Recette statique : `/`, `/index.html`, `/styles.css`, `/js/main.js`, `/data.json`, `/config.json` tous servis par `http.server` sur `app/`.

```python title="app/requirements.txt"
pytest>=8
```

```json title="app/config.json"
{
  "site": {
    "title": "myPrivateLife",
    "defaultYear": 2026,
    "labelDisplay": {
      "tl": "TL",
      "j": "J",
      "qui": "Qui",
      "nui": "Nui",
      "tc": "TC"
    }
  },
  "deploy": {
    "provider": "github-pages"
  }
}
```

```text title="app/raw_2026.txt"
# myPrivateLife - données brutes 2026
annee 2026

[periodes]
2026-02-28 -> 2026-03-07 : mauvaise période
2026-03-10 -> 2026-03-16 : malade
2026-05-15 -> 2026-05-20 : voyage
2026-05-25 -> 2026-05-31 : festival
2026-06-01 -> 2026-06-07 : déménagement
2026-07-10 -> 2026-07-20 : vacances
2026-08-01 -> 2026-08-10 : canicule
2026-08-23 -> 2026-09-03 : kids
2026-09-15 -> 2026-09-22 : rentrée
2026-10-10 -> 2026-10-18 : salon
2026-10-19 -> 2026-10-25 : mission
2026-11-05 -> 2026-11-09 : pont
2026-11-20 -> 2026-11-30 : novembre

[events]
01-04
01-06
01-11
01-15
01-20 ***
01-24
01-27
01-29 tl
02-03
02-10
02-14
02-18
02-24 j
02-26 ***
02-27
02-28
03-02
03-05
03-09
03-12
03-16 ***
03-21 qui
03-25
03-28
03-30
04-01
04-05
04-08
04-11
04-15
04-18
04-22 ***
04-25
04-27
04-30
05-02
05-05
05-09
05-12
05-13 ***
05-17
05-21
05-24 ***
05-27
05-29 **
05-30
05-31
06-02
06-06
06-10
06-14
06-18 ***
06-23 TL
06-25
06-27
06-29
07-01
07-04
07-07
07-08
07-12
07-15
07-19
07-22
07-25
07-28
07-30
07-31 ***
08-03
08-07
08-11
08-15 ***
08-19
08-24
08-27
08-31
09-02
09-06
09-10
09-14 ***
09-18
09-23
09-26
09-29
10-01
10-05
10-08 *** nui
10-11
10-15
10-15 tl
10-16
10-20 nui
10-22
10-27
10-27 tl
10-30
11-02
11-07
11-07 tl
11-10
11-14 ***
11-18
11-21
11-25
11-27
```

```python title="app/parse_raw.py"
"""Parseur des données brutes myPrivateLife (raw_YYYY.txt -> data.json).

Format du fichier brut :
  annee 2026
  [periodes]
  2026-02-28 -> 2026-03-07 : commentaire
  [events]
  01-04          -> note 2 (défaut), aucun label
  01-29 tl       -> note 2, label "tl" (casse normalisée en minuscules)
  05-13 ***      -> note 3 (autant d'étoiles que la note)
  05-29 **       -> note 2 explicite
  10-08 *** nui  -> note 3 + label "nui"
  (deux lignes pour un même jour : fusion, note = max, labels = union)

stdlib uniquement. Utilisé par les tests : parse_raw(raw) == data.json.
"""
import re

ANNEE_RE = re.compile(r"^annee\s+(\d{4})$")
PERIODE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*->\s*(\d{4}-\d{2}-\d{2})\s*:\s*(.+?)\s*$")
EVENT_RE = re.compile(r"^(\d{2}-\d{2})(?:\s+(.*?))?\s*$")
STAR_RE = re.compile(r"^\*+$")


def parse_raw(text):
    year = None
    section = None
    events = {}
    periods = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        m = ANNEE_RE.match(line)
        if m:
            year = m.group(1)
            continue
        if line == "[periodes]":
            section = "periodes"
            continue
        if line == "[events]":
            section = "events"
            continue
        if section == "periodes":
            m = PERIODE_RE.match(line)
            if not m:
                raise ValueError(f"ligne période invalide: {line!r}")
            periods.append({"start": m.group(1), "end": m.group(2), "comment": m.group(3)})
        elif section == "events":
            m = EVENT_RE.match(line)
            if not m:
                raise ValueError(f"ligne event invalide: {line!r}")
            key = m.group(1)
            rest = m.group(2) or ""
            note = 2  # note par défaut
            labels = []
            for tok in rest.split():
                if STAR_RE.match(tok):
                    note = max(note, len(tok))
                elif tok.isdigit():
                    note = max(note, int(tok))
                else:
                    lb = tok.lower()
                    if lb not in labels:
                        labels.append(lb)
            if key in events:  # doublon le même jour : fusion
                events[key]["note"] = max(events[key]["note"], note)
                for lb in labels:
                    if lb not in events[key]["labels"]:
                        events[key]["labels"].append(lb)
            else:
                events[key] = {"note": note, "labels": labels}
    if year is None:
        raise ValueError("année manquante (ligne 'annee YYYY')")
    return {year: {"events": events, "periods": periods}}
```

```json title="app/data.json"
{
  "2026": {
    "events": {
      "01-04": {"note": 2, "labels": []},
      "01-06": {"note": 2, "labels": []},
      "01-11": {"note": 2, "labels": []},
      "01-15": {"note": 2, "labels": []},
      "01-20": {"note": 3, "labels": []},
      "01-24": {"note": 2, "labels": []},
      "01-27": {"note": 2, "labels": []},
      "01-29": {"note": 2, "labels": ["tl"]},
      "02-03": {"note": 2, "labels": []},
      "02-10": {"note": 2, "labels": []},
      "02-14": {"note": 2, "labels": []},
      "02-18": {"note": 2, "labels": []},
      "02-24": {"note": 2, "labels": ["j"]},
      "02-26": {"note": 3, "labels": []},
      "02-27": {"note": 2, "labels": []},
      "02-28": {"note": 2, "labels": []},
      "03-02": {"note": 2, "labels": []},
      "03-05": {"note": 2, "labels": []},
      "03-09": {"note": 2, "labels": []},
      "03-12": {"note": 2, "labels": []},
      "03-16": {"note": 3, "labels": []},
      "03-21": {"note": 2, "labels": ["qui"]},
      "03-25": {"note": 2, "labels": []},
      "03-28": {"note": 2, "labels": []},
      "03-30": {"note": 2, "labels": []},
      "04-01": {"note": 2, "labels": []},
      "04-05": {"note": 2, "labels": []},
      "04-08": {"note": 2, "labels": []},
      "04-11": {"note": 2, "labels": []},
      "04-15": {"note": 2, "labels": []},
      "04-18": {"note": 2, "labels": []},
      "04-22": {"note": 3, "labels": []},
      "04-25": {"note": 2, "labels": []},
      "04-27": {"note": 2, "labels": []},
      "04-30": {"note": 2, "labels": []},
      "05-02": {"note": 2, "labels": []},
      "05-05": {"note": 2, "labels": []},
      "05-09": {"note": 2, "labels": []},
      "05-12": {"note": 2, "labels": []},
      "05-13": {"note": 3, "labels": []},
      "05-17": {"note": 2, "labels": []},
      "05-21": {"note": 2, "labels": []},
      "05-24": {"note": 3, "labels": []},
      "05-27": {"note": 2, "labels": []},
      "05-29": {"note": 2, "labels": []},
      "05-30": {"note": 2, "labels": []},
      "05-31": {"note": 2, "labels": []},
      "06-02": {"note": 2, "labels": []},
      "06-06": {"note": 2, "labels": []},
      "06-10": {"note": 2, "labels": []},
      "06-14": {"note": 2, "labels": []},
      "06-18": {"note": 3, "labels": []},
      "06-23": {"note": 2, "labels": ["tl"]},
      "06-25": {"note": 2, "labels": []},
      "06-27": {"note": 2, "labels": []},
      "06-29": {"note": 2, "labels": []},
      "07-01": {"note": 2, "labels": []},
      "07-04": {"note": 2, "labels": []},
      "07-07": {"note": 2, "labels": []},
      "07-08": {"note": 2, "labels": []},
      "07-12": {"note": 2, "labels": []},
      "07-15": {"note": 2, "labels": []},
      "07-19": {"note": 2, "labels": []},
      "07-22": {"note": 2, "labels": []},
      "07-25": {"note": 2, "labels": []},
      "07-28": {"note": 2, "labels": []},
      "07-30": {"note": 2, "labels": []},
      "07-31": {"note": 3, "labels": []},
      "08-03": {"note": 2, "labels": []},
      "08-07": {"note": 2, "labels": []},
      "08-11": {"note": 2, "labels": []},
      "08-15": {"note": 3, "labels": []},
      "08-19": {"note": 2, "labels": []},
      "08-24": {"note": 2, "labels": []},
      "08-27": {"note": 2, "labels": []},
      "08-31": {"note": 2, "labels": []},
      "09-02": {"note": 2, "labels": []},
      "09-06": {"note": 2, "labels": []},
      "09-10": {"note": 2, "labels": []},
      "09-14": {"note": 3, "labels": []},
      "09-18": {"note": 2, "labels": []},
      "09-23": {"note": 2, "labels": []},
      "09-26": {"note": 2, "labels": []},
      "09-29": {"note": 2, "labels": []},
      "10-01": {"note": 2, "labels": []},
      "10-05": {"note": 2, "labels": []},
      "10-08": {"note": 3, "labels": ["nui"]},
      "10-11": {"note": 2, "labels": []},
      "10-15": {"note": 2, "labels": ["tl"]},
      "10-16": {"note": 2, "labels": []},
      "10-20": {"note": 2, "labels": ["nui"]},
      "10-22": {"note": 2, "labels": []},
      "10-27": {"note": 2, "labels": ["tl"]},
      "10-30": {"note": 2, "labels": []},
      "11-02": {"note": 2, "labels": []},
      "11-07": {"note": 2, "labels": ["tl"]},
      "11-10": {"note": 2, "labels": []},
      "11-14": {"note": 3, "labels": []},
      "11-18": {"note": 2, "labels": []},
      "11-21": {"note": 2, "labels": []},
      "11-25": {"note": 2, "labels": []},
      "11-27": {"note": 2, "labels": []}
    },
    "periods": [
      {"start": "2026-02-28", "end": "2026-03-07", "comment": "mauvaise période"},
      {"start": "2026-03-10", "end": "2026-03-16", "comment": "malade"},
      {"start": "2026-05-15", "end": "2026-05-20", "comment": "voyage"},
      {"start": "2026-05-25", "end": "2026-05-31", "comment": "festival"},
      {"start": "2026-06-01", "end": "2026-06-07", "comment": "déménagement"},
      {"start": "2026-07-10", "end": "2026-07-20", "comment": "vacances"},
      {"start": "2026-08-01", "end": "2026-08-10", "comment": "canicule"},
      {"start": "2026-08-23", "end": "2026-09-03", "comment": "kids"},
      {"start": "2026-09-15", "end": "2026-09-22", "comment": "rentrée"},
      {"start": "2026-10-10", "end": "2026-10-18", "comment": "salon"},
      {"start": "2026-10-19", "end": "2026-10-25", "comment": "mission"},
      {"start": "2026-11-05", "end": "2026-11-09", "comment": "pont"},
      {"start": "2026-11-20", "end": "2026-11-30", "comment": "novembre"}
    ]
  }
}
```

```html title="app/index.html"
<!DOCTYPE html>
<html lang="fr" data-theme="system">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>myPrivateLife</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <defs>
    <symbol id="i-n1" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor" opacity="0.35"/></symbol>
    <symbol id="i-n2" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor" opacity="0.65"/></symbol>
    <symbol id="i-n3" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor"/></symbol>
    <symbol id="i-tl" viewBox="0 0 16 16"><path d="M4 2h8v3H9.5v9h-3V5H4z" fill="currentColor"/></symbol>
    <symbol id="i-tc" viewBox="0 0 16 16"><path d="M3 9a5 5 0 0 1 10 0v5H9.5V9a1.5 1.5 0 0 0-3 0v5H3z" fill="currentColor"/></symbol>
    <symbol id="star" viewBox="0 0 16 16"><path d="M8 1l2.1 4.6 5 .5-3.8 3.3 1.1 4.9L8 11.6 3.6 14.3l1.1-4.9L1 6.1l5-.5z" fill="currentColor"/></symbol>
  </defs>
</svg>
<header class="topbar">
  <h1>myPrivateLife</h1>
  <nav id="year-tabs" aria-label="Années"></nav>
  <p id="counters" aria-live="polite"></p>
  <div class="controls">
    <div class="group" role="group" aria-label="Thème">
      <button type="button" data-theme-value="light">Clair</button>
      <button type="button" data-theme-value="system">Système</button>
      <button type="button" data-theme-value="dark">Sombre</button>
    </div>
    <div class="group" role="group" aria-label="Densité">
      <button type="button" data-density-value="ultra">Ultra</button>
      <button type="button" data-density-value="compact">Compacte</button>
      <button type="button" data-density-value="medium">Moyenne</button>
    </div>
    <div class="palette">
      <button type="button" id="palette-btn" aria-haspopup="listbox" aria-expanded="false">
        <span id="palette-label">Palette</span>&nbsp;: <span id="palette-name">Indigo</span>
      </button>
      <ul id="palette-list" role="listbox" aria-label="Palettes de couleurs" hidden></ul>
    </div>
  </div>
</header>
<main id="app" data-density="compact">
  <div id="skeleton" hidden aria-busy="true"></div>
  <div id="state-error" role="alert" hidden></div>
  <div id="state-empty" hidden></div>
  <section id="year-view" hidden>
    <h2 id="year-title"></h2>
    <section id="stats" aria-label="Statistiques de l'année"></section>
    <div id="heatmap" class="heatmap"></div>
    <section class="legend" aria-label="Légende">
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n1"/></svg> note 1</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n2"/></svg> note 2</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n3"/></svg> note 3</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-tl"/></svg> tl</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-tc"/></svg> tc</span>
    </section>
  </section>
</main>
<div id="tooltip" role="tooltip" hidden></div>
<script type="module" src="js/main.js"></script>
</body>
</html>
```

```css title="app/styles.css"
:root {
  --cell: 16px;
  --rad: 0;
  --accent-a: #6366F1;
  --accent-b: #F59E0B;
  --bg: #ffffff;
  --fg: #1e293b;
  --muted: #64748b;
  --period-bg: rgba(100, 116, 139, 0.18);
}
html[data-theme="dark"] {
  --bg: #0f172a;
  --fg: #e2e8f0;
  --muted: #94a3b8;
  --period-bg: rgba(148, 163, 184, 0.25);
}
main[data-density="ultra"] { --cell: 10px; --rad: 0; }
main[data-density="compact"] { --cell: 16px; --rad: 0; }
main[data-density="medium"] { --cell: 26px; --rad: 3px; }
body { background: var(--bg); color: var(--fg); font-family: system-ui, sans-serif; margin: 0; }
.topbar { display: flex; flex-wrap: wrap; gap: 1rem; align-items: center; padding: 1rem; }
.controls { display: flex; gap: 1rem; flex-wrap: wrap; }
.group button, .palette button { border: 1px solid var(--muted); background: transparent; color: var(--fg); border-radius: 4px; padding: 0.25rem 0.6rem; cursor: pointer; }
.group button[aria-pressed="true"], .palette button[aria-expanded="true"] { background: var(--accent-a); color: #fff; }
.palette { position: relative; }
#palette-list { position: absolute; list-style: none; margin: 0; padding: 0.25rem; background: var(--bg); border: 1px solid var(--muted); border-radius: 4px; z-index: 10; }
#palette-list li { padding: 0.25rem 0.6rem; cursor: pointer; }
#palette-list li[aria-selected="true"] { background: var(--accent-a); color: #fff; }
#counters { color: var(--muted); margin: 0; }
#skeleton { height: 40vh; border-radius: 6px; background: linear-gradient(90deg, var(--period-bg) 25%, transparent 50%, var(--period-bg) 75%); background-size: 200% 100%; animation: shimmer 1.2s infinite; }
@keyframes shimmer { to { background-position: -200% 0; } }
#state-error { color: #b91c1c; padding: 1rem; }
#stats { display: flex; gap: 1.5rem; flex-wrap: wrap; padding: 0.75rem 1rem; }
#stats .stat { color: var(--muted); }
.heatmap { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; padding: 1rem; }
.month { display: grid; grid-template-columns: repeat(7, var(--cell)); gap: 2px; width: max-content; }
.month h3 { grid-column: 1 / -1; font-size: 0.8rem; color: var(--muted); margin: 0 0 0.25rem; }
.cell { width: var(--cell); height: var(--cell); border: 0; padding: 0; border-radius: var(--rad); background: var(--period-bg); display: inline-flex; align-items: center; justify-content: center; }
.cell.note-0 { background: transparent; }
.cell.in-period { box-shadow: inset 0 0 0 1px var(--accent-b); }
.cell.note-1, .cell.note-2 { color: var(--accent-a); }
.cell.note-3 { color: var(--accent-b); }
.cell .icon { width: 100%; height: 100%; display: block; }
.legend { display: flex; gap: 1rem; flex-wrap: wrap; padding: 0.5rem 1rem; }
.legend .item { display: inline-flex; align-items: center; gap: 0.35rem; color: var(--muted); }
.legend .icon { width: 1em; height: 1em; display: inline-block; vertical-align: -0.15em; }
#tooltip { position: fixed; pointer-events: none; background: var(--fg); color: var(--bg); padding: 0.3rem 0.5rem; border-radius: 4px; font-size: 0.8rem; z-index: 20; }
@media (prefers-reduced-motion: reduce) {
  #skeleton { animation: none; }
  * { transition: none !important; }
}
```

```js title="app/js/state.js"
export const state = {
  config: null,
  data: null,
  year: null,
  theme: 'system',
  density: 'compact',
  palette: 0,
};
```

```js title="app/js/dom.js"
export const LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' };

export function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

export function iconSvg(id) {
  return `<svg class="icon" aria-hidden="true"><use href="#${id}"/></svg>`;
}
```

```js title="app/js/heatmap.js"
import { state } from './state.js';
import { el, iconSvg, LABEL_ICON } from './dom.js';

const MONTH_NAMES = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
  'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];

function periodDays(year) {
  const days = new Set();
  const comments = {};
  for (const p of state.data[year].periods) {
    const [sy, sm, sd] = p.start.split('-').map(Number);
    const [ey, em, ed] = p.end.split('-').map(Number);
    let cur = new Date(Date.UTC(sy, sm - 1, sd));
    const end = new Date(Date.UTC(ey, em - 1, ed));
    while (cur <= end) {
      const iso = cur.toISOString().slice(0, 10);
      days.add(iso);
      comments[iso] = p.comment;
      cur = new Date(cur.getTime() + 86400000);
    }
  }
  return { days, comments };
}

export function renderHeatmap(year) {
  const host = document.getElementById('heatmap');
  host.textContent = '';
  const events = state.data[year].events;
  const { days, comments } = periodDays(year);
  for (let m = 0; m < 12; m++) {
    const monthEl = el('section', 'month');
    monthEl.appendChild(el('h3', null, MONTH_NAMES[m]));
    const mm = String(m + 1).padStart(2, '0');
    const dim = new Date(Date.UTC(Number(year), m + 1, 0)).getUTCDate();
    for (let d = 1; d <= dim; d++) {
      const dd = String(d).padStart(2, '0');
      const iso = `${year}-${mm}-${dd}`;
      const key = `${mm}-${dd}`;
      const cell = el('span', 'cell');
      const inPeriod = days.has(iso);
      if (inPeriod) cell.classList.add('in-period');
      const ev = events[key];
      let tip = iso;
      if (inPeriod) tip += ` — période : ${comments[iso]}`;
      if (ev) {
        cell.classList.add('note-' + ev.note);
        cell.innerHTML = iconSvg('i-n' + ev.note);
        for (const lb of ev.labels) {
          const icon = LABEL_ICON[lb];
          if (icon) cell.innerHTML += iconSvg(icon);
        }
        const labelPart = ev.labels.length ? ', labels ' + ev.labels.join(', ') : '';
        cell.setAttribute('aria-label', `${iso} : note ${ev.note} sur 3` + labelPart);
        tip += ` — note ${ev.note} sur 3` + labelPart;
      } else {
        cell.classList.add('note-0');
        cell.setAttribute('aria-label', `${iso} : aucun événement`);
      }
      cell.dataset.tip = tip;
      monthEl.appendChild(cell);
    }
    host.appendChild(monthEl);
  }
  const counters = document.getElementById('counters');
  counters.textContent = `${Object.keys(events).length} jours notés — ${state.data[year].periods.length} périodes`;
}
```

```js title="app/js/stats.js"
import { state } from './state.js';
import { el } from './dom.js';

export function computeStats(year) {
  const bucket = state.data[year];
  const events = bucket.events;
  const notes = { 1: 0, 2: 0, 3: 0 };
  const perMonth = new Array(12).fill(0);
  for (const key of Object.keys(events)) {
    const ev = events[key];
    notes[ev.note] += 1;
    perMonth[Number(key.slice(0, 2)) - 1] += 1;
  }
  let best = 0;
  for (let i = 1; i < 12; i++) if (perMonth[i] > perMonth[best]) best = i; // ex-aequo : premier mois
  return {
    total: Object.keys(events).length,
    notes,
    periods: bucket.periods.length,
    bestMonth: best + 1,
    bestCount: perMonth[best],
  };
}

const MONTH_SHORT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin',
  'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];

export function renderStats(year) {
  const s = computeStats(year);
  const box = document.getElementById('stats');
  box.textContent = '';
  const items = [
    `${s.total} jours notés`,
    `notes : 1→${s.notes[1]}, 2→${s.notes[2]}, 3→${s.notes[3]}`,
    `${s.periods} périodes`,
    `mois le plus chargé : ${MONTH_SHORT[s.bestMonth - 1]} (${s.bestCount})`,
  ];
  for (const txt of items) box.appendChild(el('span', 'stat', txt));
}
```

```js title="app/js/controls.js"
import { state } from './state.js';

export const DENSITIES = ['ultra', 'compact', 'medium'];
const THEME_KEY = 'myprivatelife-theme';
const DENSITY_KEY = 'myprivatelife-density';

export function showSkeleton(show) {
  document.getElementById('skeleton').hidden = !show;
  if (show) document.getElementById('year-view').hidden = true;
}

export function showError(err) {
  showSkeleton(false);
  const box = document.getElementById('state-error');
  box.hidden = false;
  box.textContent = 'Erreur de chargement : ' + (err && err.message ? err.message : err);
}

export function showEmpty(show, year) {
  const box = document.getElementById('state-empty');
  box.hidden = !show;
  if (show) box.textContent = `Aucune donnée pour l'année ${year != null ? year : 'demandée'}.`;
  if (show) document.getElementById('year-view').hidden = true;
}

export function resolveYear(urlYear, config, data) {
  if (urlYear && Object.prototype.hasOwnProperty.call(data, urlYear)) return urlYear;
  const def = String(config.site.defaultYear);
  return Object.prototype.hasOwnProperty.call(data, def) ? def : null;
}

export function applyTheme(theme) {
  state.theme = theme;
  localStorage.setItem(THEME_KEY, theme);
  const resolved = theme === 'system'
    ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
    : theme;
  document.documentElement.setAttribute('data-theme', resolved);
  document.querySelectorAll('[data-theme-value]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(btn.getAttribute('data-theme-value') === theme));
  });
  document.documentElement.dispatchEvent(new Event('themechange'));
}

export function applyDensity(density) {
  if (!DENSITIES.includes(density)) density = 'compact';
  state.density = density;
  localStorage.setItem(DENSITY_KEY, density);
  document.querySelector('main').setAttribute('data-density', density);
  document.querySelectorAll('[data-density-value]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(btn.getAttribute('data-density-value') === density));
  });
}

export function initControls() {
  const savedTheme = localStorage.getItem(THEME_KEY) || 'system';
  document.querySelectorAll('[data-theme-value]').forEach((btn) => {
    btn.addEventListener('click', () => applyTheme(btn.getAttribute('data-theme-value')));
  });
  applyTheme(savedTheme);

  const savedDensity = localStorage.getItem(DENSITY_KEY) || 'compact';
  document.querySelectorAll('[data-density-value]').forEach((btn) => {
    btn.addEventListener('click', () => applyDensity(btn.getAttribute('data-density-value')));
  });
  applyDensity(savedDensity);

  const tabs = document.getElementById('year-tabs');
  tabs.textContent = '';
  for (const year of Object.keys(state.data)) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = year;
    b.setAttribute('aria-label', 'Année ' + year);
    b.setAttribute('aria-current', String(year === state.year));
    b.addEventListener('click', () => {
      const url = new URL(window.location.href);
      url.searchParams.set('annee', year);
      window.location.href = url.toString();
    });
    tabs.appendChild(b);
  }
}
```

```js title="app/js/palette.js"
import { state } from './state.js';

export const PALETTES = [
  { name: 'Indigo',   a: { light: '#6366F1', dark: '#818CF8' }, b: { light: '#F59E0B', dark: '#FBBF24' } },
  { name: 'Ambre',    a: { light: '#D97706', dark: '#FBBF24' }, b: { light: '#0EA5E9', dark: '#38BDF8' } },
  { name: 'Émeraude', a: { light: '#059669', dark: '#34D399' }, b: { light: '#DB2777', dark: '#F472B6' } },
  { name: 'Rose',     a: { light: '#DB2777', dark: '#F472B6' }, b: { light: '#7C3AED', dark: '#A78BFA' } },
  { name: 'Océan',    a: { light: '#0284C7', dark: '#38BDF8' }, b: { light: '#65A30D', dark: '#A3E635' } },
  { name: 'Violet',   a: { light: '#7C3AED', dark: '#A78BFA' }, b: { light: '#EA580C', dark: '#FB923C' } },
  { name: 'Citron',   a: { light: '#65A30D', dark: '#A3E635' }, b: { light: '#0891B2', dark: '#22D3EE' } },
  { name: 'Corail',   a: { light: '#DC2626', dark: '#F87171' }, b: { light: '#0D9488', dark: '#2DD4BF' } },
  { name: 'Menthe',   a: { light: '#0D9488', dark: '#2DD4BF' }, b: { light: '#9333EA', dark: '#C084FC' } },
  { name: 'Ardoise',  a: { light: '#475569', dark: '#94A3B8' }, b: { light: '#B45309', dark: '#FCD34D' } },
];

const PALETTE_KEY = 'myprivatelife-palette';

export function applyPalette(index) {
  const pal = PALETTES[index] || PALETTES[0];
  state.palette = PALETTES.indexOf(pal);
  localStorage.setItem(PALETTE_KEY, String(state.palette));
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';
  const root = document.documentElement;
  root.style.setProperty('--accent-a', dark ? pal.a.dark : pal.a.light);
  root.style.setProperty('--accent-b', dark ? pal.b.dark : pal.b.light);
  document.getElementById('palette-name').textContent = pal.name;
  const list = document.getElementById('palette-list');
  Array.from(list.children).forEach((li, i) => {
    li.setAttribute('aria-selected', String(i === state.palette));
  });
}

export function initPalette() {
  const btn = document.getElementById('palette-btn');
  const list = document.getElementById('palette-list');
  list.textContent = '';
  PALETTES.forEach((pal, i) => {
    const li = document.createElement('li');
    li.setAttribute('role', 'option');
    li.setAttribute('aria-selected', String(i === state.palette));
    li.textContent = pal.name;
    li.addEventListener('click', () => { applyPalette(i); closeList(); btn.focus(); });
    list.appendChild(li);
  });
  function openList() { list.hidden = false; btn.setAttribute('aria-expanded', 'true'); }
  function closeList() { list.hidden = true; btn.setAttribute('aria-expanded', 'false'); }
  btn.addEventListener('click', () => (list.hidden ? openList() : closeList()));
  btn.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { openList(); list.focus(); e.preventDefault(); }
  });
  list.tabIndex = -1;
  list.addEventListener('keydown', (e) => {
    const options = Array.from(list.children);
    let i = options.findIndex((o) => o.getAttribute('aria-selected') === 'true');
    if (e.key === 'ArrowDown') { i = Math.min(i + 1, options.length - 1); e.preventDefault(); }
    else if (e.key === 'ArrowUp') { i = Math.max(i - 1, 0); e.preventDefault(); }
    else if (e.key === 'Enter') { applyPalette(i); closeList(); btn.focus(); e.preventDefault(); return; }
    else if (e.key === 'Escape') { closeList(); btn.focus(); e.preventDefault(); return; }
    else return;
    options.forEach((o, j) => o.setAttribute('aria-selected', String(j === i)));
    state.palette = i;
  });
  document.addEventListener('click', (e) => { if (!e.target.closest('.palette')) closeList(); });
  document.documentElement.addEventListener('themechange', () => applyPalette(state.palette));
  applyPalette(Number(localStorage.getItem(PALETTE_KEY) || 0));
}
```

```js title="app/js/tooltip.js"
export function bindTooltip() {
  const tip = document.getElementById('tooltip');
  document.addEventListener('pointerover', (e) => {
    const cell = e.target.closest ? e.target.closest('.cell') : null;
    if (!cell || !cell.dataset.tip) { tip.hidden = true; return; }
    tip.textContent = cell.dataset.tip;
    tip.hidden = false;
    const r = cell.getBoundingClientRect();
    tip.style.left = r.left + 'px';
    tip.style.top = (r.bottom + 6) + 'px';
  });
  document.addEventListener('pointerout', (e) => {
    if (e.target.closest && e.target.closest('.cell')) tip.hidden = true;
  });
}
```

```js title="app/js/main.js"
import { state } from './state.js';
import { renderHeatmap } from './heatmap.js';
nimport { renderStats } from './stats.js';
import { initControls, showSkeleton, showError, showEmpty, resolveYear } from './controls.js';
import { initPalette } from './palette.js';
import { bindTooltip } from './tooltip.js';

export async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('HTTP ' + res.status + ' pour ' + url);
  return res.json();
}

function renderYear(year) {
  state.year = year;
  document.getElementById('year-title').textContent = 'Année ' + year;
  document.getElementById('year-view').hidden = false;
  renderHeatmap(year);
  renderStats(year);
}

async function bootstrap() {
  showSkeleton(true);
  try {
    const config = await loadJson('config.json');
    const data = await loadJson('data.json');
    state.config = config;
    state.data = data;
    const urlYear = new URLSearchParams(window.location.search).get('annee');
    const year = resolveYear(urlYear, config, data);
    if (!year) {
      showEmpty(true, urlYear);
      return;
    }
    initControls();
    initPalette();
    bindTooltip();
    renderYear(year);
    showSkeleton(false);
  } catch (err) {
    showError(err);
  }
}

bootstrap();
```

## ✅ PRÊT
Commande de vérification : `pip install -r app/requirements.txt && python -m pytest app/tests -q` (servir le site : `python -m http.server -d app`). Tous les points bloquants du rapport (ids manquants, `PALETTES`, accessibilité listbox, `showEmpty(true, urlYear)`, densités, icônes SVG, stats) sont traités ; aucun test obsolète à retirer.