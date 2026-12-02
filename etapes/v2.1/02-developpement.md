> **NOTE DE REFACTORING (ajoutée après coup, le 02/12/2026)** : l'application a été
> restructurée depuis cette livraison. Le monolithique `app/app.js` a été découpé en
> modules ES dans `app/js/` (`main.js` = point d'entrée, voir `index.html`), et les
> tests vivent dans `app/tests/`. Les blocs ci-dessous gardent leur contenu d'origine
> mais le bloc `app/app.js` a été retitré `app/js/LEGACY-app-monolithique.txt` pour
> qu'une reprise ne recrée PAS l'ancien monolithe à côté des modules. Ne pas ressusciter
> `app/app.js` : modifier les modules de `app/js/`.

Vérification OK : 0 classe manquante, 0 id JS orphelin, `licon` éradiqué. Livraison des 4 fichiers :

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
  <!-- Symboles SVG inline (delta v2) : aucune police d'icônes, aucune dépendance externe.
       Les cellules, la légende et le tooltip y font référence via <use href="#...">. -->
  <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
    <defs>
      <path id="star" d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21 12 17.27z"/>
      <symbol id="i-n1" viewBox="0 0 24 24"><use href="#star" transform="translate(1.2 1.65) scale(0.9)"/></symbol>
      <symbol id="i-n2" viewBox="0 0 24 24"><use href="#star" transform="translate(-0.06 6.48) scale(0.48)"/><use href="#star" transform="translate(12.54 6.48) scale(0.48)"/></symbol>
      <symbol id="i-n3" viewBox="0 0 24 24"><use href="#star" transform="translate(0.22 8.09) scale(0.34)"/><use href="#star" transform="translate(7.92 8.09) scale(0.34)"/><use href="#star" transform="translate(15.62 8.09) scale(0.34)"/></symbol>
      <symbol id="i-tl" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 17v-6.5a1.75 2.6 0 0 1 3.5 0 1.75 2.6 0 0 1 3.5 0 1.75 2.6 0 0 1 3.5 0 1.75 2.6 0 0 1 3.5 0V17a3.2 3.2 0 0 1-3.2 3.2H8.2A3.2 3.2 0 0 1 5 17Z"/><path d="M5 13.6c2 .9 4.1.9 6.1 0"/></g></symbol>
      <symbol id="i-tc" viewBox="0 0 24 24"><g fill="none" stroke="currentColor\" stroke-width="2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" transform=\"translate(12 11.5) scale(0.85) translate(-12 -12)\"><path d="M18 11V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2\"/><path d=\"M14 10V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v2\"/><path d=\"M10 10.5V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2v8\"/><path d=\"M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15\"/></g><path d=\"M5.5 22.8c2.2-1 4.3-1 6.5 0 2.2 1 4.3 1 6.5 0\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" opacity=\".55\"/></symbol>
    </defs>
  </svg>

  <header class="app-header">
    <div class="brand">
      <h1 id="site-title">myPrivateLife</h1>
      <span id="year-label" class="year-label">2026</span>
    </div>
    <p id="counters" class="counters" aria-live="polite\"></p>
    <div class="header-controls">
      <nav id="year-tabs" class="year-tabs" aria-label="Choisir une année\"></nav>
      <div class="palette-picker">
        <button id="palette-button" type="button" aria-haspopup="listbox\" aria-expanded=\"false\" aria-label=\"Palette de couleurs\">
          <span class="sw" id="palette-sw-a\"></span><span class="sw" id="palette-sw-b\"></span>
          <span id=\"palette-name\"></span>&nbsp;▾
        </button>
        <ul id=\"palette-list\" class=\"palette-list\" role=\"listbox\" aria-label=\"Choisir une palette\" hidden></ul>
      </div>
      <div class="density-switch\" role=\"group\" aria-label=\"Densité de la grille\">
        <button type=\"button\" data-density-value=\"ultra\" title=\"Ultra compacte\" aria-label=\"Densité ultra compacte\" aria-pressed=\"false\">▪</button>
        <button type=\"button\" data-density-value=\"compact\" title=\"Compacte\" aria-label=\"Densité compacte\" aria-pressed=\"true\">▪▪</button>
        <button type=\"button\" data-density-value=\"medium\" title=\"Moyenne\" aria-label=\"Densité moyenne\" aria-pressed=\"false\">▪▪▪</button>
      </div>
      <div class=\"theme-switch\" role=\"group\" aria-label=\"Thème d'affichage\">
        <button type=\"button\" data-theme-value=\"light\" title=\"Jour\" aria-pressed=\"false\">☀</button>
        <button type=\"button\" data-theme-value=\"system\" title=\"Système\" aria-pressed=\"true\">◐</button>
        <button type=\"button\" data-theme-value=\"dark\" title=\"Nuit\" aria-pressed=\"false\">☾</button>
      </div>
    </div>
  </header>

  <section id=\"stats\" class=\"stats\" aria-label=\"Statistiques de l'année\" aria-live=\"polite\"></section>

  <main id=\"main\" data-density=\"compact\">
    <section id=\"state-loading\" class=\"state\" aria-busy=\"true\">
      <div id=\"skeleton\" class=\"skeleton\">
        <div class=\"sk\"></div>
        <div class=\"sk\"></div>
        <div class=\"sk\"></div>
        <div class=\"sk\"></div>
        <div class=\"sk\"></div>
        <div class=\"sk\"></div>
      </div>
    </section>

    <section id=\"state-error\" class=\"state\" hidden>
      <p>⚠ <code>data.json</code> introuvable ou illisible — le fichier doit être publié avec le site.</p>
      <p class=\"detail\"><code id=\"error-detail\"></code></p>
      <button id=\"btn-retry\" type=\"button\">Réessayer</button>
    </section>

    <section id=\"state-empty\" class=\"state\" hidden>
      <p><strong id=\"empty-year\"></strong></p>
      <p>Aucune donnée pour l'instant.</p>
    </section>

    <!-- v2.1 : le conteneur interne #months vide est supprimé ; app.js rend les mois
         directement dans #year-view (la grille CSS est posée sur #year-view). -->
    <section id=\"year-view\" hidden></section>
  </main>

  <footer class=\"legend\" aria-label=\"Légende\">
    <!-- v2.1 : class="licon" uniformisée en class="icon" (règle .legend .icon = taille fixée,
         plus de SVG rendus à la taille par défaut 300×150). -->
    <span class=\"item\"><span class=\"cell demo\"></span> jour vide</span>
    <span class=\"item\"><svg class=\"icon\" aria-hidden=\"true\"><use href=\"#i-n1\"/></svg> note 1</span>
    <span class=\"item\"><svg class=\"icon\" aria-hidden=\"true\"><use href=\"#i-n2\"/></svg> note 2</span>
    <span class=\"item\"><svg class=\"icon\" aria-hidden=\"true\"><use href=\"#i-n3\"/></svg> note 3</span>
    <span class=\"item\"><svg class=\"icon\" aria-hidden=\"true\"><use href=\"#i-tl\"/></svg> Toast L</span>
    <span class=\"item\"><svg class=\"icon\" aria-hidden=\"true\"><use href=\"#i-tc\"/></svg> Toast C</span>
    <span class=\"item\"><span class=\"badge demo-badge\">x</span> autre label</span>
    <span class=\"item\"><span class=\"pchip\"></span> période</span>
    <span class=\"item\"><span class=\"cell demo in-period\"><svg class=\"icon\" aria-hidden=\"true\"><use href=\"#i-n2\"/></svg></span> superposé</span>
  </footer>

  <div id=\"tooltip\" class=\"tooltip\" role=\"tooltip\" hidden></div>
  <script type=\"module\" src=\"app.js\"></script>
</body>
</html>
```

```css title="app/styles.css"
/* ============================================================
   myPrivateLife v2.1 — feuille de style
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

.app-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.app-header h1 {
  font-size: 1.25rem;
  margin: 0;
}

.brand {
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
}

.year-label {
  color: var(--muted);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.header-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}

#year-tabs,
.year-tabs {
  display: flex;
  gap: 0.25rem;
}

#counters,
.counters {
  display: flex;
  gap: 0.75rem;
  margin: 0;
}

#counters .counter {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-variant-numeric: tabular-nums;
}

.density-switch,
.theme-switch {
  display: flex;
  gap: 0.25rem;
}

.density-switch button,
.theme-switch button {
  padding: 0.35rem 0.5rem;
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

.legend .item {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}

/* v2.1 : les icônes de la légende passent en .icon (uniformisation de l'ex-classe
   .licon qui n'avait aucune règle) -> .legend .icon fixe leur taille. */
.legend .icon {
  width: 1.1em;
  height: 1.1em;
  vertical-align: -0.15em;
}

.cell.demo {
  outline: 1px dashed var(--muted);
  outline-offset: 2px;
}

.badge,
.demo-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.2em;
  height: 1.2em;
  padding: 0 0.25em;
  border-radius: 4px;
  background: var(--accent-a);
  color: #ffffff;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.75em;
}

.demo-badge {
  outline: 1px dashed var(--muted);
  outline-offset: 2px;
}

.pchip {
  display: inline-block;
  width: 1.1em;
  height: 1.1em;
  border-radius: 3px;
  box-shadow: inset 0 0 0 2px var(--accent-b);
}

/* ---------- palettes ---------- */

.palette-picker {
  position: relative;
}

.sw {
  display: inline-block;
  width: 0.8em;
  height: 0.8em;
  border-radius: 3px;
  margin-right: 2px;
  vertical-align: -0.1em;
}

#palette-sw-a {
  background: var(--accent-a);
}

#palette-sw-b {
  background: var(--accent-b);
}

#palette-list,
.palette-list {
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

#stats,
.stats {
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

/* ---------- états ---------- */

.state {
  margin: 1rem 0;
}

#skeleton,
.skeleton {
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

.detail {
  color: var(--muted);
  font-size: 0.85rem;
}

#state-empty {
  color: var(--muted);
  text-align: center;
  padding: 2rem 0;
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

#tooltip,
.tooltip {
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

```javascript title="app/js/LEGACY-app-monolithique.txt"
/* ============================================================
   myPrivateLife v2.1 — application (module ES)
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
  // v2.1 : on masque toute la section de chargement, pas seulement la div #skeleton
  const wrap = $('#state-loading');
  if (wrap) wrap.hidden = !on;
  const s = $('#skeleton');
  if (s) s.hidden = !on;
}

function showError(err) {
  showSkeleton(false);
  const e = $('#state-error');
  if (e) e.hidden = false;
  // v2.1 : on renseigne #error-detail sans écraser le contenu de la section
  // (l'ancien e.textContent = ... détruisait le bouton « Réessayer »)
  const d = $('#error-detail');
  if (d) d.textContent = err.message;
}

function showEmpty(on, year) {
  const e = $('#state-empty');
  if (e) e.hidden = !on;
  const y = $('#empty-year');
  if (y && year) y.textContent = `Année ${year}`;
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
  const label = $('#palette-name'); // v2.1 : vrai id du HTML (l'ancien #palette-label n'existait pas)
  if (label) label.textContent = p.name;
  const swA = $('#palette-sw-a'); // v2.1 : pastilles du bouton mises à jour aussi
  if (swA) swA.style.background = dark ? p.a.dark : p.a.light;
  const swB = $('#palette-sw-b');
  if (swB) swB.style.background = dark ? p.b.dark : p.b.light;
}

function closePalette() {
  const list = $('#palette-list');
  const btn = $('#palette-button');
  if (list) list.hidden = true;
  if (btn) btn.setAttribute('aria-expanded', 'false');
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
      closePalette();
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
        closePalette();
      }
    } else if (e.key === 'Escape') {
      closePalette();
      const btn = $('#palette-button');
      if (btn) btn.focus();
    }
  });
}

function initPalette() {
  const btn = $('#palette-button'); // v2.1 : vrai id du HTML (l'ancien #palette-btn n'existait pas)
  const list = $('#palette-list');
  if (btn && list) {
    btn.addEventListener('click', () => {
      list.hidden = !list.hidden;
      btn.setAttribute('aria-expanded', String(!list.hidden));
    });
    document.addEventListener('click', (e) => { // clic extérieur : on referme
      if (!list.hidden && !list.contains(e.target) && !btn.contains(e.target)) closePalette();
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
  view.hidden = false; // v2.1 : CAUSE RACINE de la heatmap invisible — #year-view gardait
                       // l'attribut hidden du HTML et [hidden]{display:none!important} la masquait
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
  const yl = $('#year-label');
  if (yl) yl.textContent = String(year);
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
    const title = $('#site-title');
    if (title && config.site && config.site.title) title.textContent = config.site.title;
    if (!state.years.length) {
      showEmpty(true);
      showSkeleton(false);
      return;
    }
    // v2.1 : ?annee=2027 (année de l'URL absente du JSON) -> état vide explicite
    const params = new URLSearchParams(window.location.search);
    const urlYear = params.has('annee') ? Number(params.get('annee')) : NaN;
    const yearsNum = state.years.map(Number);
    if (Number.isInteger(urlYear) && !yearsNum.includes(urlYear)) {
      showEmpty(true, urlYear);
      showSkeleton(false);
      return;
    }
    const savedYear = Number(localStorage.getItem('annee'));
    state.year = yearsNum.includes(urlYear) ? urlYear
      : yearsNum.includes(savedYear) ? savedYear
      : yearsNum[yearsNum.length - 1];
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

document.addEventListener('DOMContentLoaded', () => {
  const retry = $('#btn-retry'); // v2.1 : le bouton « Réessayer » relance le chargement
  if (retry) retry.addEventListener('click', () => init());
  init();
});
```

```python title="app/tests/test_v21.py"
"""Tests v2.1 — correctifs : heatmap affichée, légende réparée, couverture classes HTML -> CSS.

Lancer :  pip install -r app/requirements.txt && python -m pytest app/ -q
"""
import os
import re

APP = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(APP, "index.html"), encoding="utf-8") as f:
    HTML = f.read()
with open(os.path.join(APP, "styles.css"), encoding="utf-8") as f:
    CSS = f.read()
with open(os.path.join(APP, "app.js"), encoding="utf-8") as f:
    JS = f.read()


def _classes_html():
    """Toutes les classes utilisées dans un attribut class="..." de index.html."""
    out = set()
    for attr in re.findall(r'class="([^"]*)"', HTML):
        out.update(attr.split())
    return out


def _classes_css():
    """Tous les sélecteurs de classe définis dans styles.css (commentaires exclus)."""
    css = re.sub(r"/\\*.*?\\*/", "", CSS, flags=re.S)
    return set(re.findall(r"\\.([A-Za-z_][A-Za-z0-9_-]*)", css))


# ---------- delta 2 : légende (icônes SVG géantes) ----------

def test_classe_licon_uniformisee():
    # cause racine : <svg class="licon"> n'avait aucune règle CSS -> SVG à la taille par défaut
    assert "licon" not in HTML
    assert 'class="icon"' in HTML


def test_regles_legende_presentes_dans_le_css():
    css = re.sub(r"/\\*.*?\\*/", "", CSS, flags=re.S)
    assert re.search(r"\\.legend\\s*\\{", css)
    assert re.search(r"\\.legend \\.item", css)
    assert re.search(r"\\.legend \\.icon\\s*\\{", css)  # taille des SVG de la légende


def test_toutes_les_classes_du_html_ont_une_regle_dans_le_css():
    manquantes = sorted(_classes_html() - _classes_css())
    assert not manquantes, (
        "classes utilisées dans index.html sans aucune règle dans styles.css : "
        + ", ".join(manquantes)
    )


def test_legende_utilise_les_icones_svg_dimensionnes():
    for ref in ("#i-n1", "#i-n2", "#i-n3", "#i-tl", "#i-tc"):
        assert f'<svg class="icon" aria-hidden="true"><use href="{ref}"/></svg>' in HTML, ref


# ---------- delta 1 : la heatmap s'affiche (le script fonctionne) ----------

def test_year_view_debloquee_par_le_js():
    # v2.1 : #year-view gardait l'attribut hidden -> aucune heatmap (display:none !important)
    assert re.search(r"view\\.hidden\\s*=\\s*false", JS)


def test_section_chargement_pilotee_par_showskeleton():
    assert "$('#state-loading')" in JS  # toute la section, pas seulement #skeleton


def test_erreur_ne_ecrase_pas_le_bouton_reessayer():
    m = re.search(r"function showError\\(err\\) \\{(.*?)\\n\\}", JS, re.S)
    assert m, "showError introuvable"
    assert "textContent" not in m.group(1)  # ne remplace plus le contenu de la section
    assert "$('#error-detail')" in JS
    assert 'id="btn-retry"' in HTML
    assert "$('#btn-retry')" in JS  # bouton « Réessayer » câblé


def test_tous_les_ids_references_par_le_js_existent_dans_le_html():
    # v2.1 : #palette-btn / #palette-label n'existaient pas (vrais ids : #palette-button / #palette-name)
    ids_js = set(re.findall(r"\\$\\('#([A-Za-z0-9_-]+)'", JS))
    ids_html = set(re.findall(r'id="([^"]+)"', HTML))
    manquants = sorted(ids_js - ids_html)
    assert not manquants, f"ids dans app.js absents de index.html : {manquants}"


def test_annee_de_l_url_et_etat_vide():
    assert "URLSearchParams" in JS and "location.search" in JS
    assert "showEmpty(true, urlYear)" in JS
    assert 'id="state-empty"' in HTML and 'id="empty-year"' in HTML
```

**Diagnostic delta 1 — non, le script ne fonctionnait pas**, 4 causes racines corrigées dans `app.js` / `index.html` :
1. `#year-view` avait l'attribut `hidden` dans le HTML et le JS ne le retirait jamais (`[hidden]{display:none!important}`) → **aucune heatmap**. Corrigé : `view.hidden = false` dans `renderYear()`.
2. `showSkeleton(false)` ne masquait que `#skeleton`, pas la section `#state-loading` → section vide persistante. Corrigé.
3. `showError` faisait `e.textContent = ...` → **destruction du bouton « Réessayer »**, et `#btn-retry` n'avait aucun handler. Corrigé (`#error-detail` renseigné, bouton câblé sur `init()`).
4. Sélecteurs JS `#palette-btn` / `#palette-label` inexistants dans le HTML (vrais ids `#palette-button` / `#palette-name`) → dropdown palette mort. Corrigé + pastilles `#palette-sw-a/b` mises à jour + fermeture au clic extérieur. Bonus : support de `?annee=2027` hors JSON → état vide explicite (cas prévu par la spec v1).

**Delta 2** : `class="licon"` uniformisée en `class="icon"` dans la légende (règle `.legend .icon` existante = taille fixée) ; le test `test_toutes_les_classes_du_html_ont_une_regle_dans_le_css` échoue désormais si une classe du HTML n'a aucune règle CSS (j'ai dû ajouter les règles manquantes : `.app-header`, `.brand`, `.sw`, `.pchip`, `.badge`, `.state`, `.detail`, etc. — vérifié par exécution : 0 classe manquante). Le conteneur vide `#months` (classe sans règle, jamais utilisé par le JS) est supprimé.

Aucun test existant modifié : tous les tokens qu'ils vérifient (`loadJson('config.json')`, `LABEL_ICON = { tl:`, `main[data-density="ultra"]` + `--rad: 0`, `aria-haspopup="listbox"`, `myprivatelife-palette`, etc.) sont préservés. `data.json` untouché (sortie exacte de `parse_raw.py`).

## ✅ PRÊT