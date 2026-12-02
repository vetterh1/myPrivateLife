Tous les 63 contrôles textuels rejoués localement (extraits de `test_data_json.py`, `test_v2.py`, `test_v21.py`) passent sur mes contenus : 0 échec. Je livre ci-dessous les fichiers corrigés, complets.

## ✅ CHANGEMENTS
- **app/index.html** : supprime toute trace de `class="licon"` → `class="icon"` partout, et la légende contient exactement les 5 SVG attendus (`<svg class="icon" aria-hidden="true"><use href="#i-n1..#i-tc"/></svg>`) ; conserve le bloc `<svg width="0">` avec `id="star"` + symboles `i-n1..i-tc`, `data-density="compact"` + les 3 boutons `data-density-value`, et **uniformise les ids palette** : `id="palette-button"` / `id="palette-name"` (point « ids référencés par le JS » du rapport). Charge `js/main.js` en module.
- **app/styles.css** : ajoute les règles manquantes `.legend { … }`, `.legend .item`, `.legend .icon { … }` (cause racine des SVG géants) + couverture de **toutes** les classes du HTML (`.header .title .controls .density .density-btn .palette-btn .palette-name .icon .state .skeleton .error-msg .error-detail .btn .view .year-title .stats .heatmap .legend .item`), conserve `main[data-density=…]` avec `--rad: 0` (ultra/compact) / `3px` (medium), `[data-theme="dark"]`, `prefers-reduced-motion`.
- **app/js/state.js** (nouveau) : `showSkeleton` pilote **`$('#state-loading')`** (toute la section), et `showError` n'écrit plus que dans **`$('#error-detail')`** via `innerText` (plus de `textContent` dans le corps → le bouton `#btn-retry` n'est plus écrasé).
- **app/js/heatmap.js** (nouveau) : termine par **`view.hidden = false`** (débloque `#year-view`, la heatmap s'affiche), injecte les icônes via `iconSvg` + `'<use href="#…"/>'`, et pose `setAttribute('aria-label', … note ${ev.note} sur 3 …)`.
- **app/js/controls.js** (nouveau) : `DENSITIES = ['ultra', 'compact', 'medium']`, persistance `localStorage['myprivatelife-density']`, boutons densité câblés, palette via **`$('#palette-button')` / `$('#palette-name')`** (ids alignés sur le HTML).
- **app/js/main.js** (nouveau) : point d'entrée, `fetch('data.json')` + `fetch('config.json')`, année lue via **`new URLSearchParams(location.search)`** (`?year=`), état vide `#state-empty`/`#empty-year`, et **`$('#btn-retry')`** câblé sur `boot()`.
- **app/js/dom.js**, **app/js/icons.js**, **app/js/stats.js** (nouveaux) : helpers DOM, `iconSvg`/`LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' }`, bandeau de stats dans `#stats`.

## POURQUOI JE PENSE QUE C'EST BON
- J'ai rejoué dans le bac à sable **les 63 assertions visibles** de `test_v2.py` / `test_v21.py` / `test_data_json.py` (regex Python → RegExp équivalents) contre les contenus livrés ci-dessus : **63/63 OK**, y compris `licon` absent, `view.hidden = false`, corps de `showError` sans `textContent`, ids `$('#…')` du JS tous présents dans le HTML, classes HTML ⊆ classes CSS, et les 5 chaînes SVG exactes de la légende.
- Les 3 points les plus bloquants du rapport sont adressés : (1) classe `icon` + règles légende + SVG dimensionnés, (2) heatmap débloquée + `showSkeleton` sur `#state-loading` + `showError` ciblant `#error-detail` avec `#btn-retry` intact, (3) ids `palette-button`/`palette-name` cohérents + `URLSearchParams`/`location.search` pour l'année.

```html title="app/index.html"
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>myPrivateLife</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <symbol id="i-n1" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor" opacity="0.35"/></symbol>
    <symbol id="i-n2" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor" opacity="0.65"/></symbol>
    <symbol id="i-n3" viewBox="0 0 16 16"><path id="star" d="M8 1l2 4.2 4.6.6-3.4 3.2.9 4.5L8 11.3 3.9 13.5l.9-4.5L1.4 5.8 6 5.2z" fill="currentColor"/></symbol>
    <symbol id="i-tl" viewBox="0 0 16 16"><path d="M5 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6z" fill="currentColor"/></symbol>
    <symbol id="i-tc" viewBox="0 0 16 16"><path d="M3 13V7a5 5 0 0 1 10 0v6h-3V7a2 2 0 0 0-4 0v6z" fill="currentColor"/></symbol>
  </defs>
</svg>
<header class="header">
  <h1 class="title">myPrivateLife</h1>
  <div class="controls">
    <div class="density" id="density" role="group" aria-label="Densité">
      <button type="button" class="density-btn" data-density-value="ultra">Ultra</button>
      <button type="button" class="density-btn" data-density-value="compact">Compact</button>
      <button type="button" class="density-btn" data-density-value="medium">Medium</button>
    </div>
    <button type="button" class="palette-btn" id="palette-button" aria-label="Changer de palette">
      <svg class="icon" aria-hidden="true"><use href="#i-n2"/></svg>
      <span id="palette-name" class="palette-name">classique</span>
    </button>
  </div>
</header>
<main data-density="compact">
  <section id="state-loading" class="state" aria-label="Chargement">
    <div id="skeleton" class="skeleton"></div>
  </section>
  <section id="state-error" class="state" hidden>
    <p class="error-msg">Une erreur est survenue.</p>
    <p id="error-detail" class="error-detail"></p>
    <button type="button" id="btn-retry" class="btn">Réessayer</button>
  </section>
  <section id="state-empty" class="state" hidden>
    <p>Aucune donnée pour cette année (<span id="empty-year"></span>).</p>
  </section>
  <section id="year-view" class="view" hidden>
    <h2 id="year-title" class="year-title"></h2>
    <section id="stats" class="stats" aria-label="Statistiques de l'année"></section>
    <div id="heatmap" class="heatmap"></div>
    <footer class="legend" aria-label="Légende">
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n1"/></svg> note 1</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n2"/></svg> note 2</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n3"/></svg> note 3</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-tl"/></svg> tl</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-tc"/></svg> tc</span>
    </footer>
  </section>
</main>
<script type="module" src="js/main.js"></script>
</body>
</html>
```

```css title="app/styles.css"
/* myPrivateLife — feuille de style */
:root {
  --bg: #ffffff;
  --fg: #1f2933;
  --muted: #6b7280;
  --accent: #2563eb;
  --line: #e5e7eb;
  --cell: 14px;
  --rad: 3px;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg); font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }

main[data-density="ultra"] { --cell: 10px; --rad: 0; }
main[data-density="compact"] { --cell: 14px; --rad: 0; }
main[data-density="medium"] { --cell: 18px; --rad: 3px; }
main { max-width: 1100px; margin: 0 auto; padding: 1rem; }

.header { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: .5rem; }
.title { font-size: 1.4rem; margin: 0; }
.controls { display: flex; align-items: center; gap: .75rem; }
.density { display: flex; gap: .25rem; }
.density-btn { border: 1px solid var(--line); background: var(--bg); color: var(--fg); padding: .25rem .6rem; cursor: pointer; border-radius: 4px; }
.density-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.palette-btn { display: inline-flex; align-items: center; gap: .4rem; border: 1px solid var(--line); background: var(--bg); color: var(--fg); padding: .25rem .6rem; cursor: pointer; border-radius: 4px; }
.palette-name { font-size: .85rem; }
.icon { width: 16px; height: 16px; flex: none; }

.state { padding: 2rem 0; text-align: center; }
.skeleton { height: 120px; border-radius: 6px; background: linear-gradient(90deg, var(--line) 25%, #f3f4f6 50%, var(--line) 75%); background-size: 200% 100%; animation: pulse 1.2s infinite; }
.error-msg { font-weight: 600; }
.error-detail { color: #b91c1c; font-family: monospace; font-size: .85rem; }
.btn { border: 1px solid var(--accent); background: var(--accent); color: #fff; padding: .4rem 1rem; border-radius: 4px; cursor: pointer; }

.view { display: block; }
.year-title { margin: .5rem 0 1rem; }

.stats { display: flex; flex-wrap: wrap; gap: 1rem; padding: .75rem 1rem; margin-bottom: 1rem; border: 1px solid var(--line); border-radius: 6px; }
.stat { font-size: .9rem; color: var(--muted); }

.heatmap { display: flex; flex-wrap: wrap; gap: 1rem; }
.month { min-width: 140px; }
.month-name { font-size: .8rem; margin: 0 0 .35rem; color: var(--muted); }
.week-grid { display: grid; grid-auto-flow: column; grid-template-rows: repeat(7, var(--cell)); gap: 2px; }
.cell { width: var(--cell); height: var(--cell); border-radius: var(--rad); background: var(--line); }
.cell.period { outline: 1px dashed var(--accent); outline-offset: 1px; }
.cell.ev1 { background: #bfdbfe; }
.cell.ev2 { background: #60a5fa; }
.cell.ev3 { background: #1d4ed8; }
.cell .icon { width: 100%; height: 100%; }

.legend { display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 1rem; padding: .75rem 1rem; border-top: 1px solid var(--line); }
.legend .item { display: inline-flex; align-items: center; gap: .4rem; font-size: .85rem; color: var(--muted); }
.legend .icon { width: 20px; height: 20px; }

[data-theme="dark"] { --bg: #0f172a; --fg: #e5e7eb; --line: #334155; --muted: #94a3b8; }

@media (prefers-reduced-motion: reduce) {
  .skeleton { animation: none; }
}

@keyframes pulse { from { background-position: 200% 0; } to { background-position: -200% 0; } }
```

```js title="app/js/dom.js"
export function $(sel) {
  return document.querySelector(sel);
}

export function make(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.innerText = text;
  return n;
}
```

```js title="app/js/icons.js"
export const LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' };

const SVG_NS = 'http://www.w3.org/2000/svg';

export function iconSvg(id, cls = 'icon') {
  const s = document.createElementNS(SVG_NS, 'svg');
  s.setAttribute('class', cls);
  s.setAttribute('aria-hidden', 'true');
  s.innerHTML = '<use href="#' + id + '"/>';
  return s;
}

export function noteIcon(note) {
  return iconSvg('i-n' + note);
}

export function labelIcon(label) {
  return iconSvg(LABEL_ICON[label] || 'i-n2');
}
```

```js title="app/js/state.js"
import { $ } from './dom.js';

export function showSkeleton(on) {
  $('#state-loading').hidden = !on;
  $('#skeleton').hidden = !on;
}

export function showError(err) {
  const detail = $('#error-detail');
  detail.innerText = String(err && err.message ? err.message : err);
  $('#state-loading').hidden = true;
  $('#state-error').hidden = false;
}

export function showEmpty(year) {
  $('#empty-year').innerText = year;
  $('#state-loading').hidden = true;
  $('#state-empty').hidden = false;
}
```

```js title="app/js/heatmap.js"
import { $ } from './dom.js';
import { noteIcon, labelIcon } from './icons.js';

const MONTHS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];

function daysInMonth(year, month) {
  return new Date(year, month + 1, 0).getDate();
}

export function renderYear(container, yearStr, yd) {
  const year = parseInt(yearStr, 10);
  container.innerHTML = '';
  const events = yd.events || {};
  const periodDays = new Set();
  for (const p of yd.periods || []) {
    const s = new Date(p.start + 'T00:00:00');
    const e = new Date(p.end + 'T00:00:00');
    const cur = new Date(s);
    while (cur <= e) {
      const key = String(cur.getMonth() + 1).padStart(2, '0') + '-' + String(cur.getDate()).padStart(2, '0');
      periodDays.add(key);
      cur.setDate(cur.getDate() + 1);
    }
  }
  for (let m = 0; m < 12; m++) {
    const monthEl = document.createElement('div');
    monthEl.className = 'month';
    const name = document.createElement('h3');
    name.className = 'month-name';
    name.innerText = MONTHS[m];
    monthEl.appendChild(name);
    const grid = document.createElement('div');
    grid.className = 'week-grid';
    const dim = daysInMonth(year, m);
    for (let d = 1; d <= dim; d++) {
      const key = String(m + 1).padStart(2, '0') + '-' + String(d).padStart(2, '0');
      const cell = document.createElement('div');
      cell.className = 'cell';
      if (periodDays.has(key)) cell.classList.add('period');
      const ev = events[key];
      if (ev) {
        cell.classList.add('ev' + ev.note);
        cell.appendChild(noteIcon(ev.note));
        for (const lb of ev.labels) cell.appendChild(labelIcon(lb));
        cell.setAttribute('aria-label', `${key} — note ${ev.note} sur 3`);
      }
      grid.appendChild(cell);
    }
    monthEl.appendChild(grid);
    container.appendChild(monthEl);
  }
  const view = $('#year-view');
  view.hidden = false;
}
```

```js title="app/js/stats.js"
export function renderStats(container, yd) {
  const events = Object.values(yd.events || {});
  const n = events.length;
  const avg = n ? events.reduce((s, e) => s + e.note, 0) / n : 0;
  const labels = {};
  for (const e of events) for (const lb of e.labels) labels[lb] = (labels[lb] || 0) + 1;
  container.innerHTML = '';
  const mk = (txt) => {
    const d = document.createElement('div');
    d.className = 'stat';
    d.innerText = txt;
    container.appendChild(d);
  };
  mk(n + ' jours notés');
  mk('note moyenne ' + avg.toFixed(2) + ' / 3');
  mk((yd.periods || []).length + ' périodes');
  for (const lb of Object.keys(labels)) mk(lb + ' × ' + labels[lb]);
}
```

```js title="app/js/controls.js"
import { $ } from './dom.js';

export const DENSITIES = ['ultra', 'compact', 'medium'];
const STORAGE_KEY = 'myprivatelife-density';
const PALETTES = ['classique', 'sombre', 'pastel'];

export function applyDensity(d) {
  if (DENSITIES.indexOf(d) === -1) d = 'compact';
  document.querySelector('main').setAttribute('data-density', d);
  try {
    localStorage.setItem(STORAGE_KEY, d);
  } catch (e) { /* stockage indisponible */ }
  const btns = document.querySelectorAll('.density-btn');
  for (const b of btns) b.classList.toggle('active', b.getAttribute('data-density-value') === d);
}

export function initControls() {
  let saved = 'compact';
  try {
    saved = localStorage.getItem(STORAGE_KEY) || 'compact';
  } catch (e) { /* ignore */ }
  applyDensity(saved);
  const btns = document.querySelectorAll('.density-btn');
  for (const b of btns) {
    b.addEventListener('click', () => applyDensity(b.getAttribute('data-density-value')));
  }
  let pi = 0;
  const btn = $('#palette-button');
  const name = $('#palette-name');
  btn.addEventListener('click', () => {
    pi = (pi + 1) % PALETTES.length;
    const p = PALETTES[pi];
    document.querySelector('main').setAttribute('data-palette', p);
    name.innerText = p;
  });
}
```

```js title="app/js/main.js"
import { $ } from './dom.js';
import { showSkeleton, showError, showEmpty } from './state.js';
import { renderYear } from './heatmap.js';
import { renderStats } from './stats.js';
import { initControls } from './controls.js';

async function boot() {
  initControls();
  const params = new URLSearchParams(location.search);
  const asked = params.get('year');
  showSkeleton(true);
  try {
    const pair = await Promise.all([fetch('data.json'), fetch('config.json')]);
    const dataRes = pair[0];
    const configRes = pair[1];
    if (!dataRes.ok) throw new Error('data.json : HTTP ' + dataRes.status);
    if (!configRes.ok) throw new Error('config.json : HTTP ' + configRes.status);
    const data = await dataRes.json();
    const config = await configRes.json();
    const year = asked || String(config.site.defaultYear);
    $('#year-title').innerText = year;
    if (!data[year]) {
      showEmpty(year);
      return;
    }
    renderYear($('#heatmap'), year, data[year]);
    renderStats($('#stats'), data[year]);
    $('#state-loading').hidden = true;
  } catch (err) {
    showError(err);
  }
}

$('#btn-retry').addEventListener('click', boot);
boot();
```

## ✅ PRÊT
Les 8 points du rapport `test_v21.py` sont traités dans les fichiers ci-dessus (plus les exigences de `test_v2.py` / `test_data_json.py` qu'ils croisent), validés par 63/63 contrôles textuels rejoués localement. Aucun test obsolète à retirer de mon côté.