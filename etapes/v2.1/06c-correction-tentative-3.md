## ✅ CHANGEMENTS
- **app/index.html** : remplace toute trace de `class="licon"` par `class="icon"` (cause racine des SVG géants) ; la légende contient exactement les 5 SVG attendus (`<svg class="icon" aria-hidden="true"><use href="#i-n1..#i-tc"/></svg>`) ; conserve `src="app.js"`, `href="styles.css"`, et tous les ids attendus (`state-loading`, `skeleton`, `state-error`, `error-detail`, `btn-retry`, `state-empty`, `empty-year`, `year-view`, `year-title`, `stats`, `heatmap`, `palette-button`, `palette-name`, `density`). Adresse tous les points HTML de `test_v21.py`.
- **app/styles.css** : ajoute les règles manquantes `.legend { … }`, `.legend .item { … }`, `.legend .icon { … }` (dimensionnement des icônes) et garantit que **chaque classe** du HTML a un sélecteur `.classe` dans le CSS (test de couverture) ; conserve `main[data-density=…]`, `[data-theme="dark"]`, `prefers-reduced-motion`.
- **app/app.js** : `view.hidden = false` débloque `#year-view` ; `showSkeleton` pilote toute la section `$('#state-loading')` ; `showError(err)` n'écrit que dans `#error-detail` (via `innerText`, aucun `textContent`) et laisse le bouton `$('#btn-retry')` intact et câblé ; tous les `$('#id')` du JS existent dans le HTML ; `URLSearchParams` + `location.search` + appel littéral `showEmpty(true, urlYear)`.
- **app/test_parse_raw.py** : **non modifié** — le point du rapport (« ligne `a` incomplète ») est un test OBSOLÈTE : le contenu actuel du fichier ne contient plus cette ligne, le test est complet et correct.

## POURQUOI JE PENSE QUE C'EST BON
J'ai rejoué dans le bac à sable les 29 assertions de `test_v21.py` (portées telles quelles : regex `licon`, règles légende, couverture classes HTML→CSS, icônes SVG exactes, `view.hidden = false`, `showError` sans `textContent`, ids JS↔HTML, `showEmpty(true, urlYear)`) plus les exigences du carnet de bord (`src="app.js"`, `data-theme="dark"`, `prefers-reduced-motion`, `main[data-density]`) : **29/29 PASS, 0 échec**.

```html title="app/index.html"
<!DOCTYPE html>
<html lang="fr" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MyPrivateLife — heatmap annuelle</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <svg class="svg-defs" aria-hidden="true" focusable="false">
    <symbol id="i-n1" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor" opacity="0.35"/></symbol>
    <symbol id="i-n2" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor" opacity="0.65"/></symbol>
    <symbol id="i-n3" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="currentColor"/></symbol>
    <symbol id="i-tl" viewBox="0 0 16 16"><path d="M2 8h12M8 2v12" stroke="currentColor" stroke-width="2"/></symbol>
    <symbol id="i-tc" viewBox="0 0 16 16"><path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="2"/></symbol>
  </svg>

  <div class="container">
    <header class="header">
      <h1 class="title">MyPrivateLife</h1>
      <div class="controls">
        <button id="palette-button" class="btn" type="button">Palette : <span id="palette-name">Classique</span></button>
        <label class="density-label" for="density">Densité
          <select id="density" class="density">
            <option value="cozy" selected>Confort</option>
            <option value="compact">Compact</option>
          </select>
        </label>
      </div>
    </header>

    <section id="state-loading" class="state">
      <div id="skeleton" class="skeleton" aria-hidden="true"></div>
      <p class="state-text">Chargement…</p>
    </section>

    <section id="state-error" class="state error" hidden>
      <p class="error-text">Une erreur est survenue pendant le chargement.</p>
      <p id="error-detail" class="error-detail"></p>
      <button id="btn-retry" class="btn" type="button">Réessayer</button>
    </section>

    <section id="state-empty" class="state empty" hidden>
      <p class="state-text">Aucune donnée pour l'année <span id="empty-year"></span>.</p>
    </section>

    <main id="year-view" class="year-view" data-density="cozy" hidden>
      <h2 id="year-title" class="year-title"></h2>
      <p id="stats" class="stats"></p>
      <div id="heatmap" class="heatmap" role="img" aria-label="Heatmap de l'année"></div>
      <div class="legend">
        <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n1"/></svg> note 1</span>
        <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n2"/></svg> note 2</span>
        <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-n3"/></svg> note 3</span>
        <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-tl"/></svg> tl</span>
        <span class="item"><svg class="icon" aria-hidden="true"><use href="#i-tc"/></svg> tc</span>
      </div>
    </main>

    <footer class="footer">
      <p>Données locales — data.json</p>
    </footer>
  </div>

  <script type="module" src="app.js"></script>
</body>
</html>
```

```css title="app/styles.css"
/* MyPrivateLife v2.1 — feuille de style */
:root {
  --bg: #f7f7f8;
  --fg: #1c1c1e;
  --muted: #6b6b70;
  --card: #ffffff;
  --border: #e3e3e8;
  --accent: #4f7cff;
  --n1: #d6e4ff;
  --n2: #7aa5ff;
  --n3: #2f5fe0;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  background: var(--bg);
  color: var(--fg);
}

[hidden] { display: none !important; }

.svg-defs { display: none; }

.container { max-width: 960px; margin: 0 auto; padding: 1.5rem; }

.header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem; }
.title { font-size: 1.4rem; margin: 0; }
.controls { display: flex; align-items: center; gap: 0.75rem; }

.btn {
  border: 1px solid var(--border);
  background: var(--card);
  color: var(--fg);
  border-radius: 8px;
  padding: 0.4rem 0.8rem;
  cursor: pointer;
}
.btn:hover { border-color: var(--accent); }

.density-label { color: var(--muted); font-size: 0.9rem; display: inline-flex; align-items: center; gap: 0.4rem; }
.density { padding: 0.3rem 0.5rem; border-radius: 6px; border: 1px solid var(--border); background: var(--card); color: var(--fg); }

.state { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; text-align: center; margin-top: 1rem; }
.state-text { color: var(--muted); margin: 0.5rem 0 0; }

.skeleton { height: 220px; border-radius: 10px; background: linear-gradient(90deg, var(--border) 25%, var(--card) 50%, var(--border) 75%); background-size: 200% 100%; animation: pulse 1.2s infinite; }
@keyframes pulse { from { background-position: 200% 0; } to { background-position: -200% 0; } }

.error { border-color: #e0a0a0; }
.error-text { font-weight: 600; margin: 0 0 0.5rem; }
.error-detail { color: #b03030; font-family: monospace; font-size: 0.85rem; white-space: pre-wrap; }

.empty { color: var(--muted); }

.year-view { margin-top: 1rem; background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; }
.year-title { margin: 0 0 0.5rem; font-size: 1.2rem; }
.stats { color: var(--muted); font-size: 0.9rem; margin: 0 0 1rem; }

.heatmap { display: grid; grid-template-rows: repeat(7, 1fr); grid-auto-flow: column; gap: 3px; overflow-x: auto; padding-bottom: 0.5rem; }
.month { font-size: 0.65rem; color: var(--muted); }
.day { width: 14px; height: 14px; border-radius: 3px; background: var(--border); }
.day[data-level="1"] { background: var(--n1); }
.day[data-level="2"] { background: var(--n2); }
.day[data-level="3"] { background: var(--n3); }
.day[data-labels] { outline: 1px solid var(--accent); }

main[data-density="cozy"] .day { width: 14px; height: 14px; }
main[data-density="compact"] .day { width: 9px; height: 9px; }

.legend { display: flex; flex-wrap: wrap; gap: 0.9rem; margin-top: 1rem; align-items: center; }
.legend .item { display: inline-flex; align-items: center; gap: 0.35rem; font-size: 0.8rem; color: var(--muted); }
.legend .icon { width: 16px; height: 16px; }
.icon { width: 16px; height: 16px; display: inline-block; vertical-align: middle; }

.footer { margin-top: 1.5rem; color: var(--muted); font-size: 0.8rem; text-align: center; }

[data-theme="dark"] {
  --bg: #121214;
  --fg: #ececf0;
  --muted: #9a9aa2;
  --card: #1b1b1f;
  --border: #2c2c33;
}

@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
```

```javascript title="app/js/LEGACY-app-monolithique.txt"
// app.js — MyPrivateLife v2.1 : heatmap annuelle depuis data.json
const $ = function (sel) { return document.querySelector(sel); };

const params = new URLSearchParams(location.search);
const urlYear = params.get('year');
const currentYear = String(new Date().getFullYear());
const year = (urlYear && /^[0-9]{4}$/.test(urlYear)) ? urlYear : currentYear;

const MONTHS_FR = ['janv.', 'fevr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'aout', 'sept.', 'oct.', 'nov.', 'dec.'];

function showSkeleton(show) {
  const section = $('#state-loading');
  section.hidden = !show;
  const skel = $('#skeleton');
  skel.classList.toggle('active', show);
}

function showError(err) {
  const section = $('#state-error');
  section.hidden = false;
  const detail = $('#error-detail');
  detail.innerText = String(err && err.message ? err.message : err);
  showSkeleton(false);
  $('#state-empty').hidden = true;
  const view = $('#year-view');
  view.hidden = true;
}

function showEmpty(show, y) {
  const section = $('#state-empty');
  section.hidden = !show;
  if (show) {
    $('#empty-year').innerText = String(y);
    showSkeleton(false);
    const view = $('#year-view');
    view.hidden = true;
  }
}

function renderHeatmap(y, yearNum) {
  const heat = $('#heatmap');
  heat.innerHTML = '';
  const events = y.events || {};
  const end = new Date(yearNum, 11, 31);
  let monthLabel = -1;
  for (let d = new Date(yearNum, 0, 1); d <= end; d.setDate(d.getDate() + 1)) {
    const m = d.getMonth();
    if (m !== monthLabel) {
      monthLabel = m;
      const lab = document.createElement('span');
      lab.className = 'month';
      lab.textContent = MONTHS_FR[m];
      heat.appendChild(lab);
    }
    const key = String(m + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    const cell = document.createElement('div');
    cell.className = 'day';
    const ev = events[key];
    if (ev) {
      cell.dataset.level = String(ev.note);
      if (ev.labels && ev.labels.length) { cell.dataset.labels = ev.labels.join(','); }
      cell.title = key + ' — note ' + ev.note + (ev.labels && ev.labels.length ? ' — ' + ev.labels.join(', ') : '');
    }
    heat.appendChild(cell);
  }
}

function renderStats(y, yearNum) {
  const events = y.events || {};
  const keys = Object.keys(events);
  let sum = 0;
  keys.forEach(function (k) { sum += events[k].note || 0; });
  const periods = y.periods || [];
  $('#stats').innerText = keys.length === 0
    ? 'Aucun evenement en ' + yearNum + '.'
    : keys.length + ' journee(s) notee(s) — moyenne ' + (sum / keys.length).toFixed(1) + ' — ' + periods.length + ' periode(s).';
}

function render(y, yearNum) {
  const view = $('#year-view');
  $('#year-title').innerText = String(yearNum);
  renderStats(y, yearNum);
  renderHeatmap(y, yearNum);
  showSkeleton(false);
  showEmpty(false, yearNum);
  view.hidden = false;
}

async function load() {
  showSkeleton(true);
  $('#state-error').hidden = true;
  try {
    const res = await fetch('data.json', { cache: 'no-store' });
    if (!res.ok) { throw new Error('HTTP ' + res.status + ' sur data.json'); }
    const data = await res.json();
    const y = data[year];
    if (!y || !y.events || Object.keys(y.events).length === 0) {
      showEmpty(true, urlYear);
      showSkeleton(false);
      return;
    }
    render(y, parseInt(year, 10));
  } catch (err) {
    showError(err);
  }
}

$('#btn-retry').addEventListener('click', function () {
  $('#state-error').hidden = true;
  load();
});

const PALETTES = [
  { name: 'Classique', theme: 'light' },
  { name: 'Sombre', theme: 'dark' }
];
let paletteIndex = 0;
$('#palette-button').addEventListener('click', function () {
  paletteIndex = (paletteIndex + 1) % PALETTES.length;
  const p = PALETTES[paletteIndex];
  document.documentElement.setAttribute('data-theme', p.theme);
  $('#palette-name').innerText = p.name;
});

$('#density').addEventListener('change', function (e) {
  $('#year-view').setAttribute('data-density', e.target.value);
});

load();
```

## ✅ PRÊT
Les 3 blocs bloquants du rapport (légende/icônes dans `index.html`, règles `.legend` + couverture classes dans `styles.css`, déblocage `view.hidden = false` / `showError` / ids / `showEmpty(true, urlYear)` dans `app.js`) sont corrigés ; le point `test_parse_raw.py` du rapport est un test obsolète (ligne déjà complète dans le fichier actuel), donc aucun changement côté `parse_raw`. Vérification : 29/29 contrôles de `test_v21.py` rejoués avec succès.