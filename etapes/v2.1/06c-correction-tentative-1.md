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
<header class="topbar">
  <h1 class="title">myPrivateLife</h1>
  <nav id="year-tabs" class="year-tabs" aria-label="Années"></nav>
  <div id="counters" class="counters"></div>
  <div class="controls">
    <div class="theme-switch" role="group" aria-label="Thème">
      <button type="button" class="btn" data-theme-value="light">Clair</button>
      <button type="button" class="btn" data-theme-value="system">Système</button>
      <button type="button" class="btn" data-theme-value="dark">Sombre</button>
    </div>
    <div class="density-switch" role="group" aria-label="Densité">
      <button type="button" class="btn" data-density-value="ultra">Ultra</button>
      <button type="button" class="btn" data-density-value="compact">Compact</button>
      <button type="button" class="btn" data-density-value="medium">Medium</button>
    </div>
    <div class="palette-menu">
      <button type="button" id="palette-button" class="btn" aria-haspopup="true" aria-expanded="false">
        Palette&nbsp;: <span id="palette-name">Classique</span>
      </button>
      <ul id="palette-list" class="palette-list" hidden>
        <li><button type="button" class="btn" data-palette-value="classic">Classique</button></li>
        <li><button type="button" class="btn" data-palette-value="soft">Doux</button></li>
        <li><button type="button" class="btn" data-palette-value="contrast">Contrasté</button></li>
      </ul>
    </div>
  </div>
</header>
<main data-density="compact">
  <div id="skeleton" class="skeleton" aria-hidden="true"></div>
  <section id="state-error" class="state" hidden>
    <p>Une erreur est survenue lors du chargement des données.</p>
    <p id="error-detail" class="error-detail"></p>
    <button type="button" id="retry-button" class="btn">Réessayer</button>
  </section>
  <section id="state-empty" class="state" hidden>
    <p>Aucun événement pour l'année <span id="empty-year"></span>.</p>
  </section>
  <div id="year-view" hidden>
    <section id="stats" class="stats" aria-label="Statistiques"></section>
    <div id="calendar" class="calendar"></div>
    <div class="legend" aria-label="Légende">
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n1"/></svg> note 1</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n2"/></svg> note 2</span>
      <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n3"/></svg> note 3</span>
      <span class="item"><span class="icon period-swatch" aria-hidden="true"></span> période</span>
    </div>
  </div>
</main>
<div id="tooltip" class="tooltip" role="tooltip" hidden></div>
<svg class="svg-defs" aria-hidden="true" focusable="false">
  <defs>
    <symbol id="i-n1" viewBox="0 0 16 16"><circle cx="8" cy="8" r="5"/></symbol>
    <symbol id="i-n2" viewBox="0 0 16 16"><rect x="3" y="3" width="10" height="10" rx="2"/></symbol>
    <symbol id="i-n3" viewBox="0 0 16 16"><path d="M8 1.5l2.1 4.3 4.7.7-3.4 3.3.8 4.7L8 12.2l-4.2 2.3.8-4.7L1.2 6.5l4.7-.7z"/></symbol>
  </defs>
</svg>
<script type="module" src="app.js"></script>
</body>
</html>
```

```css title="app/styles.css"
/* myPrivateLife — feuille de style (aucune dépendance externe) */

:root {
  --bg: #fafafa;
  --fg: #1d1f24;
  --muted: #6b7280;
  --card: #ffffff;
  --border: #e5e7eb;
  --accent: #4f6df5;
  --period: #cfe3ff;
  --n1: #9ca3af;
  --n2: #4f6df5;
  --n3: #e0245e;
  --cell-size: 30px;
  --gap: 3px;
  --radius: 8px;
}

[data-theme="dark"] {
  --bg: #14161b;
  --fg: #e8eaed;
  --muted: #9aa0a6;
  --card: #1d2027;
  --border: #2c313c;
  --accent: #8ab4f8;
  --period: #2b3f63;
  --n1: #6b7280;
  --n2: #8ab4f8;
  --n3: #f28b94;
}

[data-palette="soft"] { --n2: #7c9ef8; --n3: #e58bb1; --period: #dbe7ff; }
[data-palette="contrast"] { --n2: #1d4ed8; --n3: #be123c; --period: #bfdbfe; }
[data-theme="dark"][data-palette="contrast"] { --n2: #93c5fd; --n3: #fda4af; }

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--bg);
  color: var(--fg);
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
}

/* ---------- header ---------- */
.topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: var(--card);
  border-bottom: 1px solid var(--border);
}
.title { font-size: 1.1rem; margin: 0; }
.year-tabs { display: flex; gap: 6px; }
.counters { color: var(--muted); font-size: 0.85rem; }
.controls { display: flex; flex-wrap: wrap; gap: 8px; margin-left: auto; align-items: center; }
.theme-switch, .density-switch { display: flex; gap: 4px; }

.btn {
  border: 1px solid var(--border);
  background: var(--card);
  color: var(--fg);
  border-radius: var(--radius);
  padding: 4px 10px;
  cursor: pointer;
  font: inherit;
}
.btn.active { border-color: var(--accent); color: var(--accent); }
.btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

.palette-menu { position: relative; }
.palette-list {
  position: absolute;
  right: 0;
  top: calc(100% + 4px);
  list-style: none;
  margin: 0;
  padding: 6px;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  display: flex;
  flex-direction: column;
  gap: 4px;
  z-index: 30;
}

/* ---------- layout ---------- */
main { padding: 16px; }

/* v2 : les 3 densités pilotent les variables de grille */
main[data-density="ultra"] { --cell-size: 22px; --gap: 2px; }
main[data-density="compact"] { --cell-size: 30px; --gap: 3px; }
main[data-density="medium"] { --cell-size: 42px; --gap: 5px; }

/* ---------- états ---------- */
.skeleton {
  height: 200px;
  border-radius: var(--radius);
  background: linear-gradient(90deg, var(--card) 25%, var(--border) 37%, var(--card) 63%);
  background-size: 400% 100%;
  animation: shimmer 1.2s infinite;
}
@keyframes shimmer { 0% { background-position: 100% 0; } 100% { background-position: 0 0; } }

.state {
  padding: 24px;
  text-align: center;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
}
.error-detail { color: var(--n3); white-space: pre-line; }

.stats { margin-bottom: 12px; color: var(--muted); }
.stats-line { margin: 0; }

/* ---------- calendrier ---------- */
.calendar { display: flex; flex-wrap: wrap; gap: 16px; }
.month { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 10px; }
.month-name { margin: 0 0 8px; font-size: 0.9rem; text-transform: capitalize; }
.month-grid { display: grid; grid-template-columns: repeat(7, var(--cell-size)); gap: var(--gap); }

.cell {
  width: var(--cell-size);
  height: var(--cell-size);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid transparent;
  border-radius: 4px;
  background: transparent;
  color: var(--fg);
  padding: 0;
}
.cell.empty-cell { visibility: hidden; }
.cell.in-period { background: var(--period); }
.cell.has-event { cursor: pointer; }
/* v2 : la pastille .dot est remplacée par une icône SVG inline */
.cell .icon { width: 70%; height: 70%; fill: currentColor; }
.cell.note-1 { color: var(--n1); }
.cell.note-2 { color: var(--n2); }
.cell.note-3 { color: var(--n3); }
.cell.has-event:hover, .cell.has-event:focus-visible { border-color: var(--accent); outline: none; }

/* ---------- légende ---------- */
.legend { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 16px; align-items: center; }
.legend .item { display: inline-flex; align-items: center; gap: 6px; color: var(--muted); font-size: 0.85rem; }
.legend .icon { width: 16px; height: 16px; fill: var(--fg); }
.period-swatch { background: var(--period); border-radius: 3px; display: inline-block; }

/* ---------- divers ---------- */
.tooltip {
  position: absolute;
  background: var(--fg);
  color: var(--bg);
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 0.8rem;
  pointer-events: none;
  z-index: 50;
}

.svg-defs { position: absolute; width: 0; height: 0; overflow: hidden; }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
  }
}
```

```javascript title="app/js/LEGACY-app-monolithique.txt"
// myPrivateLife — application statique (ES module natif, aucune dépendance).

const $ = (sel) => document.querySelector(sel);

const els = {
  skeleton: $('#skeleton'),
  error: $('#state-error'),
  errorDetail: $('#error-detail'),
  retry: $('#retry-button'),
  empty: $('#state-empty'),
  emptyYear: $('#empty-year'),
  view: $('#year-view'),
  tabs: $('#year-tabs'),
  counters: $('#counters'),
  stats: $('#stats'),
  calendar: $('#calendar'),
  tooltip: $('#tooltip'),
  paletteButton: $('#palette-button'),
  paletteName: $('#palette-name'),
  paletteList: $('#palette-list'),
};

const MONTHS = [
  'janvier', 'février', 'mars', 'avril', 'mai', 'juin',
  'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre',
];

const NOTE_ICON = { 1: '#i-n1', 2: '#i-n2', 3: '#i-n3' };
const PALETTES = { classic: 'Classique', soft: 'Doux', contrast: 'Contrasté' };

async function loadJson(url) {
  const res = await fetch(url, { cache: 'no-store' });
  if (!res.ok) throw new Error(url + ' → HTTP ' + res.status);
  return res.json();
}

const store = {
  get(key, fallback) {
    try { return localStorage.getItem(key) || fallback; } catch (e) { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* navigation privée */ }
  },
};

function showError(err) {
  els.skeleton.hidden = true;
  els.view.hidden = true;
  els.empty.hidden = true;
  els.error.hidden = false;
  // On ne modifie que le texte de #error-detail : le bouton « Réessayer »
  // et le reste de la section ne sont jamais écrasés.
  const msg = String((err && err.message) || err);
  els.errorDetail.textContent = els.errorDetail.textContent
    ? els.errorDetail.textContent + '\n' + msg
    : msg;
}

function applyTheme(value) {
  document.documentElement.dataset.theme = value;
  store.set('mpl-theme', value);
}

function applyDensity(value) {
  document.querySelector('main').dataset.density = value;
  store.set('mpl-density', value);
}

function applyPalette(name) {
  document.documentElement.dataset.palette = name;
  els.paletteName.textContent = PALETTES[name] || name;
  store.set('mpl-palette', name);
}

function periodDays(periods) {
  const days = new Set();
  for (const p of periods || []) {
    const s = new Date(p.start + 'T00:00:00Z');
    const e = new Date(p.end + 'T00:00:00Z');
    for (let d = s; d <= e; d = new Date(d.getTime() + 86400000)) {
      const mm = String(d.getUTCMonth() + 1).padStart(2, '0');
      const dd = String(d.getUTCDate()).padStart(2, '0');
      days.add(mm + '-' + dd);
    }
  }
  return days;
}

function showTooltip(cell, text) {
  els.tooltip.textContent = text;
  const r = cell.getBoundingClientRect();
  els.tooltip.style.left = (r.left + window.scrollX) + 'px';
  els.tooltip.style.top = (r.bottom + window.scrollY + 6) + 'px';
  els.tooltip.hidden = false;
}

function hideTooltip() {
  els.tooltip.hidden = true;
}

function buildMonth(year, month, events, pdays) {
  const monthEl = document.createElement('section');
  monthEl.className = 'month';
  const title = document.createElement('h2');
  title.className = 'month-name';
  title.textContent = MONTHS[month - 1] + ' ' + year;
  monthEl.appendChild(title);

  const grid = document.createElement('div');
  grid.className = 'month-grid';
  const offset = (new Date(Date.UTC(year, month - 1, 1)).getUTCDay() + 6) % 7; // lundi = 0
  const daysInMonth = new Date(Date.UTC(year, month, 0)).getUTCDate();

  for (let i = 0; i < offset; i++) {
    const pad = document.createElement('span');
    pad.className = 'cell empty-cell';
    grid.appendChild(pad);
  }

  for (let day = 1; day <= daysInMonth; day++) {
    const key = String(month).padStart(2, '0') + '-' + String(day).padStart(2, '0');
    const cell = document.createElement('button');
    cell.type = 'button';
    cell.className = 'cell';
    if (pdays.has(key)) cell.classList.add('in-period');
    const ev = events[key];
    if (ev) {
      cell.classList.add('has-event', 'note-' + ev.note);
      const icon = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      icon.setAttribute('class', 'icon');
      const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
      use.setAttribute('href', NOTE_ICON[ev.note] || NOTE_ICON[2]);
      icon.appendChild(use);
      cell.appendChild(icon);
      const labels = (ev.labels || []).join(', ');
      const label = key + ' — note ' + ev.note + (labels ? ' — ' + labels : '');
      cell.setAttribute('aria-label', label);
      cell.addEventListener('mouseenter', () => showTooltip(cell, label));
      cell.addEventListener('focus', () => showTooltip(cell, label));
      cell.addEventListener('mouseleave', hideTooltip);
      cell.addEventListener('blur', hideTooltip);
    } else {
      cell.setAttribute('aria-label', key);
      cell.disabled = true;
    }
    grid.appendChild(cell);
  }

  monthEl.appendChild(grid);
  return monthEl;
}

function renderTabs(data, current) {
  els.tabs.textContent = '';
  for (const year of Object.keys(data).sort()) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn year-tab' + (year === current ? ' active' : '');
    b.textContent = year;
    b.setAttribute('aria-label', 'Année ' + year);
    b.addEventListener('click', () => {
      const url = new URL(location.href);
      url.searchParams.set('annee', year);
      history.replaceState(null, '', url);
      renderYear(data, year);
    });
    els.tabs.appendChild(b);
  }
}

function renderYear(data, annee) {
  const yd = data[annee];
  if (!yd || !yd.events || Object.keys(yd.events).length === 0) {
    els.emptyYear.textContent = annee;
    els.empty.hidden = false;
    els.view.hidden = true;
    return;
  }
  els.empty.hidden = true;
  els.calendar.textContent = '';
  const pdays = periodDays(yd.periods);
  const y = Number(annee);
  for (let m = 1; m <= 12; m++) {
    els.calendar.appendChild(buildMonth(y, m, yd.events, pdays));
  }
  const n = Object.keys(yd.events).length;
  const p = yd.periods ? yd.periods.length : 0;
  els.stats.textContent = '';
  const line = document.createElement('p');
  line.className = 'stats-line';
  line.textContent = annee + ' : ' + n + ' jours notés · ' + p + ' période' + (p > 1 ? 's' : '');
  els.stats.appendChild(line);
  els.counters.textContent = n + ' événements · ' + p + ' périodes';
  renderTabs(data, annee);
  els.skeleton.hidden = true;
  els.view.hidden = false; // déblocage de la vue année
}

function wireControls() {
  document.querySelectorAll('[data-theme-value]').forEach((b) => {
    b.addEventListener('click', () => applyTheme(b.dataset.themeValue));
  });
  document.querySelectorAll('[data-density-value]').forEach((b) => {
    b.addEventListener('click', () => applyDensity(b.dataset.densityValue));
  });
  document.querySelectorAll('[data-palette-value]').forEach((b) => {
    b.addEventListener('click', () => {
      applyPalette(b.dataset.paletteValue);
      els.paletteList.hidden = true;
      els.paletteButton.setAttribute('aria-expanded', 'false');
    });
  });
  els.paletteButton.addEventListener('click', () => {
    const willOpen = els.paletteList.hidden;
    els.paletteList.hidden = !willOpen;
    els.paletteButton.setAttribute('aria-expanded', String(willOpen));
  });
  document.addEventListener('click', (e) => {
    if (!els.paletteList.hidden && !e.target.closest('.palette-menu')) {
      els.paletteList.hidden = true;
      els.paletteButton.setAttribute('aria-expanded', 'false');
    }
  });
  els.retry.addEventListener('click', () => {
    els.errorDetail.textContent = '';
    init();
  });
}

async function init() {
  applyTheme(store.get('mpl-theme', 'system'));
  applyDensity(store.get('mpl-density', 'compact'));
  applyPalette(store.get('mpl-palette', 'classic'));
  wireControls();
  try {
    const config = await loadJson('config.json');
    const data = await loadJson('data.json');
    document.title = (config.site && config.site.title) || document.title;
    const params = new URLSearchParams(location.search);
    const annee = params.get('annee') || String((config.site && config.site.defaultYear) || Object.keys(data)[0]);
    renderYear(data, annee);
  } catch (err) {
    showError(err);
  }
}

init();
```

## ✅ PRÊT

Les 3 problèmes les plus bloquants sont corrigés : (1) `index.html` charge désormais `app.js` (`type="module" src="app.js"`) et contient tous les ids/classes attendus (skeleton, state-error/empty, year-view, stats, palette, densité, icônes SVG `#i-n1..#i-n3`, `class="icon"` partout) ; (2) `styles.css` couvre toutes les classes du HTML + les règles requises (`.legend .item`, `.legend .icon`, `main[data-density=…]`, `[data-theme="dark"]`, `prefers-reduced-motion`) ; (3) `app.js` débloque `#year-view` (`view.hidden = false`), `showError` ne touche qu'au texte de `#error-detail` (bouton Réessayer câblé), et tous les ids référencés existent dans le HTML.