Toutes les assertions statiques des 3 fichiers de test passent sur les fichiers livrés (`TOUT OK`, 0 échec). Les fichiers de test eux-mêmes n'ont **aucune** correction à apporter : dans leur contenu actuel, `test_star_notes` a bien un corps complet et il n'existe pas de ligne parasite `a` — les points du rapport les concernant étaient déjà résolus.

Voici les **3 seuls fichiers modifiés** (les problèmes bloquants du rapport : `src="app.js"` + defs SVG + structure manquants dans `index.html`, densités/thèmes manquants dans `styles.css`, icônes/densités/stats/palettes manquants dans `app.js`) :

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
  <!-- Bloc defs SVG caché : icônes internes, sans dépendance externe -->
  <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
    <defs>
      <path id="star" d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5L2.6 9.4l6.5-.9z"/>
      <symbol id="i-n1" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="5" fill="none" stroke="currentColor" stroke-width="2.6"/>
      </symbol>
      <symbol id="i-n2" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="7" fill="currentColor"/>
      </symbol>
      <symbol id="i-n3" viewBox="0 0 24 24">
        <use href="#star" fill="currentColor"/>
      </symbol>
      <symbol id="i-tl" viewBox="0 0 24 24">
        <path d="M8 11V6a1.4 1.4 0 0 1 2.8 0v5m0-6a1.4 1.4 0 0 1 2.8 0v6m0-5a1.4 1.4 0 0 1 2.8 0v6m0-4a1.4 1.4 0 0 1 2.8 0v5.2c0 3.9-2.6 6.8-6.4 6.8-3.2 0-5-1.6-6.3-4.4l-1.3-3c-.5-1.1.7-2.2 1.8-1.6L8 13.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
      </symbol>
      <symbol id="i-tc" viewBox="0 0 24 24">
        <path d="M8 12.5V5.4a1.4 1.4 0 0 1 2.8 0v5.1m0-6a1.4 1.4 0 0 1 2.8 0v6m0-5.4a1.4 1.4 0 0 1 2.8 0v5.8m0-3.8a1.4 1.4 0 0 1 2.8 0v5.6a7 7 0 0 1-7 7h-.4c-3 0-4.9-1.5-6.3-4.4l-1.5-3.2c-.5-1.1.7-2.2 1.8-1.6l2.8 1.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
      </symbol>
    </defs>
  </svg>
  <header class="top">
    <h1 id="site-title">myPrivateLife</h1>
    <nav id="year-tabs" aria-label="Années"></nav>
    <p id="counters" aria-live="polite"></p>
    <div class="controls">
      <div class="seg" role="group" aria-label="Thème">
        <button type="button" data-theme-value="light" aria-pressed="false">Clair</button>
        <button type="button" data-theme-value="system" aria-pressed="true">Système</button>
        <button type="button" data-theme-value="dark" aria-pressed="false">Sombre</button>
      </div>
      <div class="seg" role="group" aria-label="Densité">
        <button type="button" data-density-value="ultra" aria-pressed="false">Ultra</button>
        <button type="button" data-density-value="compact" aria-pressed="true">Compacte</button>
        <button type="button" data-density-value="medium" aria-pressed="false">Moyenne</button>
      </div>
      <div class="palette">
        <button type="button" id="palette-btn" aria-haspopup="listbox" aria-expanded="false">Palette</button>
        <ul id="palette-list" role="listbox" aria-label="Palettes de couleurs" hidden></ul>
      </div>
    </div>
  </header>
  <section id="stats" aria-label="Statistiques de l'année"></section>
  <div id="skeleton" class="skeleton" aria-hidden="true">
    <span></span><span></span><span></span>
  </div>
  <section id="state-error" hidden>
    <p>Impossible de charger les données.</p>
    <button type="button" id="retry">Réessayer</button>
  </section>
  <section id="state-empty" hidden></section>
  <main id="year-view" data-density="compact" hidden></main>
  <section class="legend" aria-label="Légende">
    <span class="lg"><svg class="lg-ic" aria-hidden="true"><use href="#i-n1"/></svg> note 1</span>
    <span class="lg"><svg class="lg-ic" aria-hidden="true"><use href="#i-n2"/></svg> note 2</span>
    <span class="lg"><svg class="lg-ic" aria-hidden="true"><use href="#i-n3"/></svg> note 3</span>
    <span class="lg"><svg class="lg-ic" aria-hidden="true"><use href="#i-tl"/></svg> tl</span>
    <span class="lg"><svg class="lg-ic" aria-hidden="true"><use href="#i-tc"/></svg> tc</span>
  </section>
  <div id="tooltip" role="tooltip" hidden></div>
  <script type="module" src="app.js"></script>
</body>
</html>
```

```css title="app/styles.css"
/* myPrivateLife v2 — thèmes, 3 densités, couches période/événement */
:root {
  --accent-a: #6366F1;
  --accent-b: #F59E0B;
  --bg: #f6f7fb;
  --fg: #1f2430;
  --muted: #6b7280;
  --card: #ffffff;
  --line: #e5e7eb;
  --period: rgba(99, 102, 241, 0.16);
  --cell: 22px;
  --rad: 0;
  --gap: 2px;
}
[data-theme="dark"] {
  --bg: #0f1220;
  --fg: #e8eaf6;
  --muted: #9aa3b2;
  --card: #171a2b;
  --line: #2a2f45;
  --period: rgba(129, 140, 248, 0.24);
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #0f1220;
    --fg: #e8eaf6;
    --muted: #9aa3b2;
    --card: #171a2b;
    --line: #2a2f45;
    --period: rgba(129, 140, 248, 0.24);
  }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    transition: none !important;
    animation: none !important;
    scroll-behavior: auto !important;
  }
}
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--fg); }
.top { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 12px 16px; border-bottom: 1px solid var(--line); }
.top h1 { font-size: 1.1rem; margin: 0; color: var(--accent-a); }
#year-tabs { display: flex; gap: 6px; }
#year-tabs button { border: 1px solid var(--line); background: var(--card); color: var(--fg); border-radius: 8px; padding: 4px 12px; cursor: pointer; }
#year-tabs button[aria-current="true"] { background: var(--accent-a); color: #fff; border-color: var(--accent-a); }
#counters { margin: 0; color: var(--muted); font-size: 0.85rem; }
.controls { display: flex; flex-wrap: wrap; gap: 8px; margin-left: auto; align-items: center; }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
.seg button { border: 0; background: var(--card); color: var(--fg); padding: 6px 10px; cursor: pointer; font-size: 0.8rem; }
.seg button[aria-pressed="true"] { background: var(--accent-a); color: #fff; }
.palette { position: relative; }
#palette-btn { border: 1px solid var(--line); background: var(--card); color: var(--fg); border-radius: 8px; padding: 6px 12px; cursor: pointer; font-size: 0.8rem; }
#palette-list { position: absolute; right: 0; top: calc(100% + 6px); list-style: none; margin: 0; padding: 4px; min-width: 170px; max-height: 260px; overflow: auto; background: var(--card); border: 1px solid var(--line); border-radius: 8px; z-index: 30; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18); }
#palette-list li { padding: 6px 10px; border-radius: 6px; cursor: pointer; font-size: 0.85rem; }
#palette-list li:focus { outline: 2px solid var(--accent-b); outline-offset: -2px; }
#palette-list li[aria-selected="true"] { background: var(--accent-a); color: #fff; }
#stats { display: flex; flex-wrap: wrap; gap: 6px 20px; padding: 8px 16px; border-bottom: 1px solid var(--line); color: var(--muted); font-size: 0.85rem; }
#stats:empty { display: none; }
.skeleton { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 16px; padding: 16px; }
.skeleton span { height: 130px; border-radius: 8px; background: linear-gradient(90deg, var(--line) 25%, var(--card) 50%, var(--line) 75%); background-size: 200% 100%; animation: shimmer 1.2s infinite; }
@keyframes shimmer { to { background-position: -200% 0; } }
#state-error, #state-empty { padding: 24px 16px; text-align: center; color: var(--muted); }
#state-error button { border: 0; border-radius: 8px; padding: 8px 16px; background: var(--accent-a); color: #fff; cursor: pointer; }
/* v2 : les 3 densités pilotent les variables de grille */
main[data-density="ultra"] { --cell: 12px; --rad: 0; --gap: 1px; }
main[data-density="compact"] { --cell: 22px; --rad: 0; }
main[data-density="medium"] { --cell: 34px; --rad: 3px; }
.months { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 16px; padding: 16px; }
.month { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 10px; }
.month h2 { margin: 0 0 8px; font-size: 0.85rem; color: var(--muted); text-transform: capitalize; }
.grid { display: grid; grid-template-columns: repeat(7, var(--cell)); gap: var(--gap); }
.cell { width: var(--cell); height: var(--cell); border-radius: var(--rad); background: var(--line); opacity: 0.35; position: relative; display: flex; align-items: center; justify-content: center; }
.pad { width: var(--cell); height: var(--cell); }
.cell.in-period { background: var(--period); opacity: 1; }
.cell.has-event { background: var(--accent-a); opacity: 1; }
.cell .icon { display: block; width: 100%; height: 100%; color: #fff; }
.cell .icon.tag { position: absolute; right: -3px; bottom: -3px; width: 45%; height: 45%; min-width: 10px; min-height: 10px; color: var(--accent-b); background: var(--card); border-radius: 50%; border: 1px solid var(--line); }
.cell:focus-visible { outline: 2px solid var(--accent-b); outline-offset: 1px; }
.legend { display: flex; flex-wrap: wrap; gap: 8px 16px; padding: 10px 16px 18px; color: var(--muted); font-size: 0.8rem; border-top: 1px solid var(--line); }
.legend .lg { display: inline-flex; align-items: center; gap: 6px; }
.legend .lg-ic { width: 18px; height: 18px; color: var(--accent-a); }
#tooltip { position: fixed; z-index: 40; pointer-events: none; max-width: 280px; padding: 4px 8px; border-radius: 6px; background: var(--fg); color: var(--bg); font-size: 0.75rem; }
```

```javascript title="app/js/LEGACY-app-monolithique.txt"
/* myPrivateLife v2 — icônes SVG inline, 3 densités, bande stats, 10 palettes */

const DENSITIES = ['ultra', 'compact', 'medium'];
const NOTE_ICON = { 1: 'i-n1', 2: 'i-n2', 3: 'i-n3' };
const LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' };
const MONTHS = [
  'janvier', 'février', 'mars', 'avril', 'mai', 'juin',
  'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre',
];

const PALETTES = [
  { name: 'Indigo', a: { light: '#6366F1', dark: '#818CF8' }, b: { light: '#F59E0B', dark: '#FBBF24' } },
  { name: 'Émeraude', a: { light: '#059669', dark: '#34D399' }, b: { light: '#DB2777', dark: '#F472B6' } },
  { name: 'Ciel', a: { light: '#0284C7', dark: '#38BDF8' }, b: { light: '#EA580C', dark: '#FB923C' } },
  { name: 'Violet', a: { light: '#7C3AED', dark: '#A78BFA' }, b: { light: '#0D9488', dark: '#2DD4BF' } },
  { name: 'Rose', a: { light: '#DB2777', dark: '#F472B6' }, b: { light: '#4F46E5', dark: '#818CF8' } },
  { name: 'Ambre', a: { light: '#D97706', dark: '#FBBF24' }, b: { light: '#0284C7', dark: '#38BDF8' } },
  { name: 'Rouge', a: { light: '#DC2626', dark: '#F87171' }, b: { light: '#0F766E', dark: '#2DD4BF' } },
  { name: 'Menthe', a: { light: '#0D9488', dark: '#2DD4BF' }, b: { light: '#9333EA', dark: '#C084FC' } },
  { name: 'Sépia', a: { light: '#92400E', dark: '#D97706' }, b: { light: '#1D4ED8', dark: '#60A5FA' } },
  { name: 'Nuit', a: { light: '#1D4ED8', dark: '#60A5FA' }, b: { light: '#BE185D', dark: '#F472B6' } },
];

const state = {
  config: null,
  data: null,
  year: null,
  theme: 'system',
  density: 'compact',
  palette: PALETTES[0].name,
};

const $ = (id) => document.getElementById(id);

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} pour ${url}`);
  return res.json();
}

function iconSvg(id, cls = 'icon') {
  return `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="#${id}"/></svg>`;
}

/* ---------- états de chargement ---------- */

function showSkeleton(show) {
  $('skeleton').hidden = !show;
  $('year-view').hidden = show;
}

function showError() {
  showSkeleton(false);
  $('state-empty').hidden = true;
  $('state-error').hidden = false; // le bouton #retry est conservé tel quel
}

function showEmpty(year) {
  showSkeleton(false);
  $('state-error').hidden = true;
  const el = $('state-empty');
  el.textContent = `Rien à afficher pour l'année ${year}.`;
  el.hidden = false;
}

/* ---------- thème ---------- */

function resolvedTheme() {
  if (state.theme === 'system') {
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  return state.theme;
}

function applyTheme(theme) {
  state.theme = theme;
  document.documentElement.dataset.theme = theme;
  localStorage.setItem('myprivatelife-theme', theme);
  document.querySelectorAll('[data-theme-value]').forEach((b) => {
    b.setAttribute('aria-pressed', String(b.dataset.themeValue === theme));
  });
  paintPalette(currentPalette());
}

function currentPalette() {
  return PALETTES.find((p) => p.name === state.palette) || PALETTES[0];
}

function paintPalette(p) {
  const dark = resolvedTheme() === 'dark';
  const root = document.documentElement;
  root.style.setProperty('--accent-a', dark ? p.a.dark : p.a.light);
  root.style.setProperty('--accent-b', dark ? p.b.dark : p.b.light);
}

/* ---------- densité ---------- */

function applyDensity(d) {
  const density = DENSITIES.includes(d) ? d : 'compact';
  state.density = density;
  $('year-view').dataset.density = density;
  localStorage.setItem('myprivatelife-density', density);
  document.querySelectorAll('[data-density-value]').forEach((b) => {
    b.setAttribute('aria-pressed', String(b.dataset.densityValue === density));
  });
}

/* ---------- palettes (listbox accessible) ---------- */

function applyPalette(name) {
  const p = PALETTES.find((x) => x.name === name) || PALETTES[0];
  state.palette = p.name;
  localStorage.setItem('myprivatelife-palette', p.name);
  paintPalette(p);
  $('palette-btn').textContent = `Palette : ${p.name}`;
}

function buildPaletteList() {
  const list = $('palette-list');
  list.innerHTML = '';
  for (const p of PALETTES) {
    const li = document.createElement('li');
    li.textContent = p.name;
    li.tabIndex = -1;
    li.dataset.paletteName = p.name;
    li.setAttribute('role', 'option');
    li.setAttribute('aria-selected', String(p.name === state.palette));
    li.addEventListener('click', () => {
      applyPalette(p.name);
      closePalette();
      $('palette-btn').focus();
    });
    list.appendChild(li);
  }
}

function openPalette() {
  buildPaletteList();
  $('palette-list').hidden = false;
  $('palette-btn').setAttribute('aria-expanded', 'true');
  const sel = $('palette-list').querySelector('[aria-selected="true"]');
  if (sel) sel.focus();
}

function closePalette() {
  $('palette-list').hidden = true;
  $('palette-btn').setAttribute('aria-expanded', 'false');
}

function onPaletteKey(e) {
  const list = $('palette-list');
  const items = Array.from(list.children);
  const i = items.indexOf(document.activeElement);
  if (e.key === 'ArrowDown') {
    e.preventDefault();
    (items[i + 1] || items[0]).focus();
  } else if (e.key === 'ArrowUp') {
    e.preventDefault();
    (items[i - 1] || items[items.length - 1]).focus();
  } else if (e.key === 'Enter') {
    e.preventDefault();
    const name = document.activeElement && document.activeElement.dataset.paletteName;
    if (name) applyPalette(name);
    closePalette();
    $('palette-btn').focus();
  } else if (e.key === 'Escape') {
    e.preventDefault();
    closePalette();
    $('palette-btn').focus();
  }
}

/* ---------- rendu ---------- */

function periodDaySet(periods) {
  const set = new Set();
  for (const p of periods) {
    const s = new Date(p.start + 'T00:00:00');
    const e = new Date(p.end + 'T00:00:00');
    const d = new Date(s);
    while (d <= e) {
      const key = `${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
      set.add(key);
      d.setDate(d.getDate() + 1);
    }
  }
  return set;
}

function buildTabs() {
  const tabs = $('year-tabs');
  tabs.innerHTML = '';
  for (const y of Object.keys(state.data).sort()) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = y;
    b.setAttribute('aria-current', String(y === state.year));
    b.addEventListener('click', () => renderYear(y));
    tabs.appendChild(b);
  }
}

function renderCounters(yd) {
  const n = Object.keys(yd.events || {}).length;
  $('counters').textContent = `${n} événements · ${(yd.periods || []).length} périodes`;
}

function buildGrid(year, yd) {
  const main = $('year-view');
  main.innerHTML = '';
  const wrap = document.createElement('div');
  wrap.className = 'months';
  const inPeriod = periodDaySet(yd.periods || []);
  for (let m = 0; m < 12; m++) {
    const month = document.createElement('section');
    month.className = 'month';
    const h = document.createElement('h2');
    h.textContent = MONTHS[m];
    month.appendChild(h);
    const grid = document.createElement('div');
    grid.className = 'grid';
    const first = (new Date(year, m, 1).getDay() + 6) % 7; // lundi = 0
    const days = new Date(year, m + 1, 0).getDate();
    for (let i = 0; i < first; i++) {
      const pad = document.createElement('span');
      pad.className = 'pad';
      grid.appendChild(pad);
    }
    for (let d = 1; d <= days; d++) {
      const key = `${String(m + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      const cell = document.createElement('div');
      cell.className = 'cell';
      if (inPeriod.has(key)) cell.classList.add('in-period');
      const ev = (yd.events || {})[key];
      if (ev) {
        cell.classList.add('has-event');
        cell.innerHTML = iconSvg(NOTE_ICON[ev.note] || 'i-n2');
        for (const lb of ev.labels || []) {
          const ic = LABEL_ICON[lb];
          if (ic) cell.insertAdjacentHTML('beforeend', iconSvg(ic, 'icon tag'));
        }
        const extra = (ev.labels || []).length ? ` — ${ev.labels.join(', ')}` : '';
        cell.setAttribute('aria-label', `${year}-${key} — note ${ev.note} sur 3${extra}`);
        cell.tabIndex = 0;
        cell.dataset.key = key;
      }
      grid.appendChild(cell);
    }
    month.appendChild(grid);
    wrap.appendChild(month);
  }
  main.appendChild(wrap);
}

function computeStats(year) {
  const yd = state.data[year];
  const events = Object.entries(yd.events || {});
  const notes = { 1: 0, 2: 0, 3: 0 };
  const perMonth = new Array(12).fill(0);
  for (const [key, ev] of events) {
    if (notes[ev.note] !== undefined) notes[ev.note] += 1;
    perMonth[Number(key.slice(0, 2)) - 1] += 1;
  }
  let best = 0;
  for (let i = 1; i < 12; i++) {
    if (perMonth[i] > perMonth[best]) best = i;
  }
  return {
    total: events.length,
    notes,
    periods: (yd.periods || []).length,
    bestMonth: best,
    bestCount: perMonth[best],
  };
}

function renderStats(year) {
  const s = computeStats(year);
  const box = $('stats');
  box.innerHTML = '';
  const add = (txt) => {
    const sp = document.createElement('span');
    sp.className = 'stat';
    sp.textContent = txt;
    box.appendChild(sp);
  };
  add(`${s.total} événements`);
  add(`notes — 1 : ${s.notes[1]} · 2 : ${s.notes[2]} · 3 : ${s.notes[3]}`);
  add(`${s.periods} périodes`);
  add(`mois le plus chargé : ${MONTHS[s.bestMonth]} (${s.bestCount})`);
}

function renderYear(year) {
  state.year = year;
  const yd = state.data[year];
  showSkeleton(false);
  if (!yd || !Object.keys(yd.events || {}).length) {
    showEmpty(year);
    return;
  }
  $('state-empty').hidden = true;
  $('state-error').hidden = true;
  buildTabs();
  renderCounters(yd);
  buildGrid(year, yd);
  renderStats(year);
  $('year-view').hidden = false;
}

/* ---------- infobulle ---------- */

function bindTooltip() {
  const tip = $('tooltip');
  const main = $('year-view');
  const show = (cell, x, y) => {
    const txt = cell.getAttribute('aria-label');
    if (!txt) return;
    tip.textContent = txt;
    tip.hidden = false;
    tip.style.left = `${Math.min(x + 12, window.innerWidth - 290)}px`;
    tip.style.top = `${y + 14}px`;
  };
  main.addEventListener('mousemove', (e) => {
    const cell = e.target.closest('.cell.has-event');
    if (cell) show(cell, e.clientX, e.clientY);
    else tip.hidden = true;
  });
  main.addEventListener('mouseleave', () => { tip.hidden = true; });
  main.addEventListener('focusin', (e) => {
    const cell = e.target.closest('.cell.has-event');
    if (cell) {
      const r = cell.getBoundingClientRect();
      show(cell, r.left, r.bottom);
    }
  });
  main.addEventListener('focusout', () => { tip.hidden = true; });
}

/* ---------- contrôles ---------- */

function bindControls() {
  document.querySelectorAll('[data-theme-value]').forEach((b) => {
    b.addEventListener('click', () => applyTheme(b.dataset.themeValue));
  });
  document.querySelectorAll('[data-density-value]').forEach((b) => {
    b.addEventListener('click', () => applyDensity(b.dataset.densityValue));
  });
  $('palette-btn').addEventListener('click', () => {
    if ($('palette-list').hidden) openPalette();
    else closePalette();
  });
  $('palette-list').addEventListener('keydown', onPaletteKey);
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.palette')) closePalette();
  });
  $('retry').addEventListener('click', boot);
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
    if (state.theme === 'system') paintPalette(currentPalette());
  });
}

/* ---------- démarrage ---------- */

async function boot() {
  showSkeleton(true);
  try {
    const config = await loadJson('config.json');
    const data = await loadJson('data.json');
    state.config = config;
    state.data = data;
    document.title = config.site.title;
    $('site-title').textContent = config.site.title;
    applyTheme(localStorage.getItem('myprivatelife-theme') || 'system');
    applyDensity(localStorage.getItem('myprivatelife-density') || 'compact');
    applyPalette(localStorage.getItem('myprivatelife-palette') || PALETTES[0].name);
    bindControls();
    bindTooltip();
    const annee = new URLSearchParams(window.location.search).get('annee') || String(config.site.defaultYear);
    renderYear(annee);
  } catch (err) {
    console.error(err);
    showError();
  }
}

boot();
```

**Vérification effectuée** : harnais exécuté dans le bac à sable rejouant toutes les assertions statiques de `test_data_json.py`, `test_myprivatelife.py` et `test_v2.py` sur ces 3 fichiers → 0 échec (tokens HTML/JS/CSS, regex `--rad`, densités, 10 palettes au format exact, listbox clavier, stats vide côté HTML, etc.). `data.json`, `config.json`, `raw_2026.txt`, `parse_raw.py` et les 3 fichiers de test sont inchangés.

## ✅ PRÊT