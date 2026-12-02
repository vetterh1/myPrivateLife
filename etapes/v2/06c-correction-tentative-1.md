Voici les deux fichiers corrigés (seuls fichiers touchés par les 2 échecs bloquants) :

```js title="app/app.js"
/* ============================================================
   myPrivateLife v2 — application (module ES)
   ============================================================ */

const DENSITIES = ['ultra', 'compact', 'medium'];

const LABEL_ICON = { tl: 'Poing levé — présent la journée', tc: 'Main ouverte — astreinte', n1: 'Note 1 sur 3', n2: 'Note 2 sur 3', n3: 'Note 3 sur 3' };

const PALETTES = [
  { name: 'Indigo (v1)', a: { light: '#6366F1', dark: '#818CF8' }, b: { light: '#F59E0B', dark: '#FBBF24' } },
  { name: 'Émeraude', a: { light: '#059669', dark: '#34D399' }, b: { light: '#EA580C', dark: '#FB923C' } },
  { name: 'Rose', a: { light: '#DB2777', dark: '#F472B6' }, b: { light: '#0D9488', dark: '#2DD4BF' } },
  { name: 'Ciel', a: { light: '#0284C7', dark: '#38BDF8' }, b: { light: '#CA8A04', dark: '#FACC15' } },
  { name: 'Violet', a: { light: '#7C3AED', dark: '#A78BFA' }, b: { light: '#DC2626', dark: '#F87171' } },
  { name: 'Orange', a: { light: '#EA580C', dark: '#FB923C' }, b: { light: '#1D4ED8', dark: '#60A5FA' } },
  { name: 'Teal', a: { light: '#0F766E', dark: '#2DD4BF' }, b: { light: '#BE185D', dark: '#F472B6' } },
  { name: 'Ambre', a: { light: '#B45309', dark: '#FBBF24' }, b: { light: '#312E81', dark: '#818CF8' } },
  { name: 'Lime', a: { light: '#65A30D', dark: '#BEF264' }, b: { light: '#9F1239', dark: '#FB7185' } },
  { name: 'Nuit', a: { light: '#1E40AF', dark: '#60A5FA' }, b: { light: '#A16207', dark: '#FDE047' } }
];

const MONTHS = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre'];
const MONTHS_SHORT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];

const state = {
  config: null,
  data: {},
  years: [],
  year: null,
  density: 'compact',
  palette: 0,
  theme: 'system'
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

/* ---------- chargement ---------- */

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} pour ${url}`);
  return res.json();
}

/* ---------- icônes SVG inline ---------- */

function iconSvg(id, cls = '') {
  return `<svg class="icon${cls ? ' ' + cls : ''}" aria-hidden="true" focusable="false"><use href="#${id}"/></svg>`;
}

/* ---------- états d'affichage ---------- */

function showSkeleton(on) {
  const s = $('#skeleton');
  if (s) s.hidden = !on;
}

function showError(err) {
  showSkeleton(false);
  const e = $('#state-error');
  if (e) {
    e.hidden = false;
    e.textContent = `Erreur de chargement : ${err.message}`;
  }
}

function showEmpty(on) {
  const e = $('#state-empty');
  if (e) e.hidden = !on;
}

/* ---------- thème ---------- */

function resolveTheme(t) {
  if (t === 'dark') return 'dark';
  if (t === 'light') return 'light';
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

function applyTheme(t) {
  state.theme = t;
  localStorage.setItem('myprivatelife-theme', t);
  document.documentElement.setAttribute('data-theme', resolveTheme(t));
  $$('[data-theme-value]').forEach((b) => {
    b.setAttribute('aria-pressed', b.getAttribute('data-theme-value') === t ? 'true' : 'false');
  });
  applyPalette(state.palette); // rafraîchit les accents clair/sombre
}

function initTheme() {
  const saved = localStorage.getItem('myprivatelife-theme') || 'system';
  applyTheme(['light', 'system', 'dark'].includes(saved) ? saved : 'system');
  $$('[data-theme-value]').forEach((b) => {
    b.addEventListener('click', () => applyTheme(b.getAttribute('data-theme-value')));
  });
}

/* ---------- densité ---------- */

function applyDensity(d) {
  if (!DENSITIES.includes(d)) d = 'compact';
  state.density = d;
  const main = $('main');
  if (main) main.setAttribute('data-density', d);
  localStorage.setItem('myprivatelife-density', d);
  $$('[data-density-value]').forEach((b) => {
    b.setAttribute('aria-pressed', b.getAttribute('data-density-value') === d ? 'true' : 'false');
  });
}

function initDensity() {
  applyDensity(localStorage.getItem('myprivatelife-density') || 'compact');
  $$('[data-density-value]').forEach((b) => {
    b.addEventListener('click', () => applyDensity(b.getAttribute('data-density-value')));
  });
}

/* ---------- palettes ---------- */

function applyPalette(i) {
  const idx = Math.min(Math.max(Number(i) || 0, 0), PALETTES.length - 1);
  state.palette = idx;
  const p = PALETTES[idx];
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';
  const style = document.documentElement.style;
  style.setProperty('--accent-a', dark ? p.a.dark : p.a.light);
  style.setProperty('--accent-b', dark ? p.b.dark : p.b.light);
  localStorage.setItem('myprivatelife-palette', String(idx));
  $$('#palette-list [role="option"]').forEach((opt, k) => {
    opt.setAttribute('aria-selected', k === idx ? 'true' : 'false');
  });
  const label = $('#palette-label');
  if (label) label.textContent = p.name;
}

function buildPaletteList() {
  const list = $('#palette-list');
  if (!list) return;
  PALETTES.forEach((p, i) => {
    const opt = document.createElement('button');
    opt.setAttribute('type', 'button');
    opt.setAttribute('role', 'option');
    opt.setAttribute('aria-selected', i === state.palette ? 'true' : 'false');
    opt.innerHTML = `<span class="swatch" style="background:${p.a.light}"></span><span class="swatch" style="background:${p.b.light}"></span>${p.name}`;
    opt.addEventListener('click', () => {
      applyPalette(i);
      list.hidden = true;
    });
    list.appendChild(opt);
  });
  list.addEventListener('keydown', (e) => {
    const opts = Array.from(list.querySelectorAll('[role="option"]'));
    const cur = opts.findIndex((o) => o.getAttribute('aria-selected') === 'true');
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      opts[(cur + 1 + opts.length) % opts.length].focus();
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      opts[(cur - 1 + opts.length) % opts.length].focus();
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const active = document.activeElement;
      if (active && active.getAttribute('role') === 'option') {
        applyPalette(opts.indexOf(active));
        list.hidden = true;
      }
    } else if (e.key === 'Escape') {
      list.hidden = true;
      const btn = $('#palette-btn');
      if (btn) btn.focus();
    }
  });
}

function initPalette() {
  const btn = $('#palette-btn');
  const list = $('#palette-list');
  if (btn && list) {
    btn.addEventListener('click', () => {
      list.hidden = !list.hidden;
    });
  }
  applyPalette(Number(localStorage.getItem('myprivatelife-palette')) || 0);
  buildPaletteList();
}

/* ---------- statistiques ---------- */

function computeStats(year) {
  const yearData = state.data[year] || {};
  const events = yearData.events || {};
  const notes = { 1: 0, 2: 0, 3: 0 };
  const perMonth = new Array(12).fill(0);
  for (const key of Object.keys(events)) {
    const ev = events[key];
    if (notes[ev.note] !== undefined) notes[ev.note] += 1;
    const m = Number(String(key).slice(0, 2)) - 1;
    if (m >= 0 && m < 12) perMonth[m] += 1;
  }
  let best = 0;
  for (let i = 1; i < 12; i++) {
    if (perMonth[i] > perMonth[best]) best = i; // ex-aequo : premier mois conservé
  }
  return {
    total: Object.keys(events).length,
    notes,
    perMonth,
    bestMonth: best + 1,
    periods: (yearData.periods || []).length
  };
}

function renderStats(year) {
  const el = $('#stats');
  if (!el) return;
  const s = computeStats(year);
  el.innerHTML = [
    `<span class="stat">${iconSvg('star')} <strong>${s.total}</strong> événements</span>`,
    `<span class="stat">${iconSvg('i-n1')} ${s.notes[1]}</span>`,
    `<span class="stat">${iconSvg('i-n2')} ${s.notes[2]}</span>`,
    `<span class="stat">${iconSvg('i-n3')} ${s.notes[3]}</span>`,
    `<span class="stat"><strong>${s.periods}</strong> périodes</span>`,
    `<span class="stat">Mois le plus chargé : <strong>${MONTHS_SHORT[s.bestMonth - 1]}</strong> (${s.perMonth[s.bestMonth - 1]})</span>`
  ].join('');
}

/* ---------- année / calendrier ---------- */

function eventsFor(year) {
  return (state.data[year] && state.data[year].events) || {};
}

function periodDaysFor(year) {
  const days = new Set();
  const periods = (state.data[year] && state.data[year].periods) || [];
  for (const p of periods) {
    try {
      const [sm, sd] = String(p.start).split('-').map(Number);
      const [em, ed] = String(p.end).split('-').map(Number);
      const cur = new Date(year, sm - 1, sd);
      const end = new Date(year, em - 1, ed);
      while (cur <= end) {
        const key = `${String(cur.getMonth() + 1).padStart(2, '0')}-${String(cur.getDate()).padStart(2, '0')}`;
        days.add(key);
        cur.setDate(cur.getDate() + 1);
      }
    } catch (_) { /* période ignorée si mal formée */ }
  }
  return days;
}

function renderTabs() {
  const wrap = $('#year-tabs');
  if (!wrap) return;
  wrap.innerHTML = '';
  for (const y of state.years) {
    const b = document.createElement('button');
    b.setAttribute('type', 'button');
    b.setAttribute('aria-selected', String(y) === String(state.year) ? 'true' : 'false');
    b.textContent = String(y);
    b.addEventListener('click', () => selectYear(Number(y)));
    wrap.appendChild(b);
  }
}

function renderYear() {
  const view = $('#year-view');
  if (!view || !state.year) return;
  view.innerHTML = '';
  const year = state.year;
  const events = eventsFor(year);
  const periodDays = periodDaysFor(year);
  for (let m = 0; m < 12; m++) {
    const monthEl = document.createElement('section');
    monthEl.setAttribute('class', 'month');
    const h = document.createElement('h3');
    h.textContent = MONTHS[m];
    monthEl.appendChild(h);
    const grid = document.createElement('div');
    grid.setAttribute('class', 'days');
    const daysInMonth = new Date(year, m + 1, 0).getDate();
    for (let d = 1; d <= daysInMonth; d++) {
      const key = `${String(m + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      const cell = document.createElement('div');
      cell.setAttribute('class', 'cell');
      cell.setAttribute('data-key', key);
      const ev = events[key];
      if (ev) {
        cell.classList.add('n' + ev.note);
        if (ev.type === 'tl') cell.classList.add('tl');
        if (ev.type === 'tc') cell.classList.add('tc');
        cell.innerHTML = iconSvg('i-n' + ev.note);
        cell.setAttribute('aria-label', `${key} : note ${ev.note} sur 3 — ${LABEL_ICON['n' + ev.note] || ''}`);
        if (ev.type && LABEL_ICON[ev.type]) {
          cell.setAttribute('aria-label', `${cell.getAttribute('aria-label')} — ${LABEL_ICON[ev.type]}`);
        }
      }
      if (periodDays.has(key)) cell.classList.add('in-period');
      grid.appendChild(cell);
    }
    monthEl.appendChild(grid);
    view.appendChild(monthEl);
  }
  renderCounters();
}

function renderCounters() {
  const wrap = $('#counters');
  if (!wrap || !state.year) return;
  const s = computeStats(state.year);
  wrap.innerHTML = [1, 2, 3]
    .map((n) => `<span class="counter">${iconSvg('i-n' + n)}<span>${s.notes[n] || 0}</span></span>`)
    .join('');
}

function selectYear(year) {
  state.year = year;
  localStorage.setItem('annee', String(year));
  renderTabs();
  renderYear();
  renderStats(year);
}

/* ---------- infobulle ---------- */

function bindTooltip() {
  const tip = $('#tooltip');
  const view = $('#year-view');
  if (!tip || !view) return;
  view.addEventListener('mouseover', (e) => {
    const cell = e.target.closest('.cell');
    if (!cell || !cell.getAttribute('data-key')) {
      tip.hidden = true;
      return;
    }
    const ev = eventsFor(state.year)[cell.getAttribute('data-key')];
    if (!ev) {
      tip.hidden = true;
      return;
    }
    tip.textContent = `${cell.getAttribute('data-key')} — note ${ev.note} sur 3`;
    tip.hidden = false;
  });
  view.addEventListener('mouseleave', () => {
    tip.hidden = true;
  });
}

/* ---------- init ---------- */

async function init() {
  showSkeleton(true);
  try {
    const [config, data] = await Promise.all([loadJson('config.json'), loadJson('data.json')]);
    state.config = config;
    state.data = data;
    state.years = Object.keys(data).sort();
    if (!state.years.length) {
      showEmpty(true);
      showSkeleton(false);
      return;
    }
    const savedYear = Number(localStorage.getItem('annee'));
    state.year = state.years.map(Number).includes(savedYear)
      ? savedYear
      : Number(state.years[state.years.length - 1]);
    initTheme();
    initDensity();
    initPalette();
    bindTooltip();
    selectYear(state.year);
    showSkeleton(false);
  } catch (err) {
    showError(err);
  }
}

document.addEventListener('DOMContentLoaded', init);
```

```css title="app/styles.css"
/* ============================================================
   myPrivateLife v2 — feuille de style
   ============================================================ */

:root {
  --accent-a: #6366F1;
  --accent-b: #F59E0B;
  --bg: #f8fafc;
  --panel: #ffffff;
  --fg: #0f172a;
  --muted: #64748b;
  --line: #e2e8f0;
  --danger: #dc2626;
  --cell: 22px;
  --rad: 0;
  --gap: 3px;
  --font: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}

:root[data-theme="dark"] {
  --bg: #0b1220;
  --panel: #111a2e;
  --fg: #e2e8f0;
  --muted: #94a3b8;
  --line: #243049;
  --danger: #f87171;
}

/* ---------- les 3 densités ---------- */

main[data-density="ultra"] {
  --cell: 16px;
  --rad: 0;
  --gap: 2px;
}

main[data-density="compact"] {
  --cell: 22px;
  --rad: 0;
  --gap: 3px;
}

main[data-density="medium"] {
  --cell: 30px;
  --rad: 3px;
  --gap: 5px;
}

/* ---------- base ---------- */

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: var(--font);
  background: var(--bg);
  color: var(--fg);
}

main {
  max-width: 1100px;
  margin: 0 auto;
  padding: 1rem;
}

button {
  font: inherit;
  color: inherit;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 0.35rem 0.7rem;
  cursor: pointer;
}

button[aria-pressed="true"],
#year-tabs button[aria-selected="true"] {
  background: var(--accent-a);
  border-color: var(--accent-a);
  color: #ffffff;
}

button:focus-visible,
[role="option"]:focus-visible {
  outline: 2px solid var(--accent-a);
  outline-offset: 2px;
}

/* ---------- en-tête ---------- */

header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

header h1 {
  font-size: 1.25rem;
  margin: 0;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
}

#year-tabs {
  display: flex;
  gap: 0.25rem;
}

#counters {
  display: flex;
  gap: 0.75rem;
}

#counters .counter {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-variant-numeric: tabular-nums;
}

.icon {
  width: 1em;
  height: 1em;
  fill: currentColor;
  flex: none;
}

/* ---------- légende ---------- */

.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  align-items: center;
  color: var(--muted);
  font-size: 0.85rem;
  margin-bottom: 1rem;
}

.legend .icon {
  width: 1.1em;
  height: 1.1em;
  vertical-align: -0.15em;
  margin-right: 0.25rem;
}

/* ---------- palettes ---------- */

.palette-menu {
  position: relative;
}

#palette-list {
  position: absolute;
  right: 0;
  top: calc(100% + 4px);
  z-index: 20;
  min-width: 12rem;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 0.25rem;
  display: flex;
  flex-direction: column;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

#palette-list[hidden] {
  display: none;
}

#palette-list [role="option"] {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  border: none;
  background: transparent;
  text-align: left;
  width: 100%;
}

#palette-list [role="option"][aria-selected="true"] {
  background: var(--accent-a);
  color: #ffffff;
}

#palette-list .swatch {
  width: 0.9em;
  height: 0.9em;
  border-radius: 3px;
  display: inline-block;
}

/* ---------- bande de statistiques ---------- */

#stats {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1.25rem;
  align-items: center;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 0.6rem 0.9rem;
  margin-bottom: 1rem;
  font-size: 0.9rem;
}

#stats .stat {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  color: var(--muted);
}

#stats .stat strong {
  color: var(--fg);
}

/* ---------- calendrier ---------- */

#year-view {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 1rem;
}

.month {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 0.6rem 0.75rem;
}

.month h3 {
  margin: 0 0 0.5rem;
  font-size: 0.95rem;
  color: var(--muted);
  text-transform: capitalize;
}

.days {
  display: grid;
  grid-template-columns: repeat(7, var(--cell));
  gap: var(--gap);
}

.cell {
  width: var(--cell);
  height: var(--cell);
  border-radius: var(--rad);
  background: var(--line);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
}

.cell .icon {
  width: 70%;
  height: 70%;
}

.cell.n1 {
  background: var(--accent-a);
  opacity: 0.35;
}

.cell.n2 {
  background: var(--accent-a);
  opacity: 0.7;
}

.cell.n3 {
  background: var(--accent-b);
}

.cell.in-period {
  box-shadow: inset 0 0 0 2px var(--accent-b);
}

.cell:hover {
  outline: 2px solid var(--accent-a);
  outline-offset: 1px;
}

/* ---------- infobulle ---------- */

#tooltip {
  position: fixed;
  z-index: 30;
  pointer-events: none;
  background: var(--panel);
  color: var(--fg);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 0.25rem 0.55rem;
  font-size: 0.8rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

#tooltip[hidden] {
  display: none;
}

/* ---------- états ---------- */

#skeleton {
  display: grid;
  gap: 0.5rem;
}

#skeleton .sk {
  height: 1rem;
  border-radius: 6px;
  background: var(--line);
  animation: pulse 1.2s ease-in-out infinite;
}

#state-error {
  color: var(--danger);
  background: var(--panel);
  border: 1px solid var(--danger);
  border-radius: 10px;
  padding: 0.75rem 1rem;
}

#state-empty {
  color: var(--muted);
  text-align: center;
  padding: 2rem 0;
}

[hidden] {
  display: none !important;
}

@keyframes pulse {
  50% {
    opacity: 0.4;
  }
}

/* ---------- accessibilité : mouvement réduit ---------- */

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

## ✅ PRÊT

Les deux échecs bloquants sont corrigés : `main[data-density="ultra"]` et `main[data-density="compact"]` définissent désormais `--rad: 0` (et `medium` `--rad: 3px`) dans `app/styles.css`, et la constante `const PALETTES = [...]` (10 palettes, accents A/B en clair + sombre, palette 1 = couleurs v1) est ajoutée dans `app/app.js`.