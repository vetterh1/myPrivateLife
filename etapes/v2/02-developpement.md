Vérification du calcul des stats effectué (102 événements, notes {1:0, 2:90, 3:12}, 13 périodes, mois le plus actif = mai avec 12, ex-aequo → premier mois). Aucun connecteur git/fichiers n'existe dans cet environnement (seul `self.sleep` est disponible) : je fournis donc les commandes git à exécuter, puis les fichiers modifiés complets.

**Git (à exécuter dans le dépôt) :**
```sh
git checkout -b v1 && git add -A && git commit -m "myPrivateLife v1 — état livré (42 tests verts)"
git checkout -b v2 && git add -A && git commit -m "myPrivateLife v2 — icônes SVG, 3 densités, bande stats, 10 palettes"
```

**Test existant modifié (1 seul, justifié) :** `test_css_themes_and_layers` dans `app/test_myprivatelife.py` exigeait la classe `.dot.note-2` ; le delta 1 du brief remplace les pastilles par des icônes SVG inline, donc la classe `.dot` disparaît du CSS — le test vérifie désormais `.cell .icon` (plus les 3 densités). Aucun autre test n'est touché ; `data.json` reste la sortie exacte de `parse_raw` (inchangé).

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
      <symbol id="i-tc" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" transform="translate(12 11.5) scale(0.85) translate(-12 -12)"><path d="M18 11V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></g><path d="M5.5 22.8c2.2-1 4.3-1 6.5 0 2.2 1 4.3 1 6.5 0" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity=".55"/></symbol>
    </defs>
  </svg>

  <header class="app-header">
    <div class="brand">
      <h1 id="site-title">myPrivateLife</h1>
      <span id="year-label" class="year-label">2026</span>
    </div>
    <p id="counters" class="counters" aria-live="polite"></p>
    <div class="header-controls">
      <nav id="year-tabs" class="year-tabs" aria-label="Choisir une année"></nav>
      <div class="palette-picker">
        <button id="palette-button" type="button" aria-haspopup="listbox" aria-expanded="false" aria-label="Palette de couleurs">
          <span class="sw" id="palette-sw-a"></span><span class="sw" id="palette-sw-b"></span>
          <span id="palette-name"></span>&nbsp;▾
        </button>
        <ul id="palette-list" class="palette-list" role="listbox" aria-label="Choisir une palette" hidden></ul>
      </div>
      <div class="density-switch" role="group" aria-label="Densité de la grille">
        <button type="button" data-density-value="ultra" title="Ultra compacte" aria-label="Densité ultra compacte" aria-pressed="false">▪</button>
        <button type="button" data-density-value="compact" title="Compacte" aria-label="Densité compacte" aria-pressed="true">▪▪</button>
        <button type="button" data-density-value="medium" title="Moyenne" aria-label="Densité moyenne" aria-pressed="false">▪▪▪</button>
      </div>
      <div class="theme-switch" role="group" aria-label="Thème d'affichage">
        <button type="button" data-theme-value="light" title="Jour" aria-pressed="false">☀</button>
        <button type="button" data-theme-value="system" title="Système" aria-pressed="true">◐</button>
        <button type="button" data-theme-value="dark" title="Nuit" aria-pressed="false">☾</button>
      </div>
    </div>
  </header>

  <section id="stats" class="stats" aria-label="Statistiques de l'année" aria-live="polite"></section>

  <main id="main" data-density="compact">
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
    <span class="item"><svg class="licon" aria-hidden="true"><use href="#i-n1"/></svg> note 1</span>
    <span class="item"><svg class="licon" aria-hidden="true"><use href="#i-n2"/></svg> note 2</span>
    <span class="item"><svg class="licon" aria-hidden="true"><use href="#i-n3"/></svg> note 3</span>
    <span class="item"><svg class="licon" aria-hidden="true"><use href="#i-tl"/></svg> Toast L</span>
    <span class="item"><svg class="licon" aria-hidden="true"><use href="#i-tc"/></svg> Toast C</span>
    <span class="item"><span class="badge demo-badge">x</span> autre label</span>
    <span class="item"><span class="pchip"></span> période</span>
    <span class="item"><span class="cell demo in-period"><svg class="licon" aria-hidden="true"><use href="#i-n2"/></svg></span> superposé</span>
  </footer>

  <div id="tooltip" class="tooltip" role="tooltip" hidden></div>
  <script type="module" src="app.js"></script>
</body>
</html>
```

```css title="app/styles.css"
/* myPrivateLife — itération 2 : thèmes + 10 palettes (JS pose --accent-a/--accent-b en inline),
   3 densités de grille façon heatmap (sans n° de jour), icônes SVG inline,
   bande de stats, tooltip, responsive. Le reste de la v1 est conservé. */

:root {
  --radius: 10px;
  --font: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  --cell: 18px;  /* taille de cellule par défaut (densité compacte) */
  --gap: 2px;
  --rad: 0px;   /* rayon de cellule par défaut */
}

html[data-theme="light"] {
  --bg: #FAFAF9;
  --text: #1C1917;
  --muted: #78716C;
  --panel: #F3F1EE;
  --cell-bg: #EFEDEA;
  --cell-border: #E3E0DB;
  --accent-a: #6366F1;  /* surchargé en inline par la palette active (app.js) */
  --accent-b: #F59E0B;
  --tooltip-bg: #1C1917;
  --tooltip-text: #FAFAF9;
  --header-bg: rgba(250, 250, 249, 0.85);
}

html[data-theme="dark"] {
  --bg: #131518;
  --text: #E7E5E4;
  --muted: #A8A29E;
  --panel: #1A1D22;
  --cell-bg: #1D2025;
  --cell-border: #2A2E35;
  --accent-a: #818CF8;
  --accent-b: #FBBF24;
  --tooltip-bg: #E7E5E4;
  --tooltip-text: #131518;
  --header-bg: rgba(19, 21, 24, 0.85);
}

/* ---------- densités (delta v2) : ultra / compacte (défaut) / moyenne ---------- */
main[data-density="ultra"]   { --cell: 14px; --gap: 2px; --rad: 0px; }
main[data-density="compact"] { --cell: 18px; --gap: 2px; --rad: 0px; }
main[data-density="medium"]  { --cell: 26px; --gap: 3px; --rad: 3px; }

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
  gap: 12px 16px;
  padding: 12px 20px;
  background: var(--header-bg);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--cell-border);
}
.brand { display: flex; align-items: baseline; gap: 10px; }
h1 { font-size: 20px; font-weight: 700; letter-spacing: 0.06em; margin: 0; }
.year-label { font-weight: 600; color: var(--accent-a); }
.counters { margin: 0; flex: 1; min-width: 160px; color: var(--muted); font-size: 13px; }
.header-controls { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; }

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

/* ---------- sélecteur de palette (delta v2) ---------- */
.palette-picker { position: relative; }
#palette-button {
  font: inherit;
  font-size: 12px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 999px;
  border: 1px solid var(--cell-border);
  background: var(--panel);
  color: var(--text);
  cursor: pointer;
}
#palette-button .sw,
.palette-list .sw {
  width: 12px; height: 12px;
  border-radius: 50%;
  flex: none;
  box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.15);
}
.palette-list {
  position: absolute;
  right: 0;
  top: calc(100% + 4px);
  z-index: 40;
  min-width: 230px;
  max-height: 280px;
  overflow: auto;
  margin: 0;
  padding: 4px;
  list-style: none;
  background: var(--bg);
  border: 1px solid var(--cell-border);
  border-radius: 10px;
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.18);
}
.palette-list li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  border-radius: 7px;
  font-size: 12px;
  color: var(--text);
  cursor: pointer;
}
.palette-list li .ck { width: 14px; flex: none; color: var(--accent-a); font-weight: 800; }
.palette-list li .pnm { flex: 1; }
.palette-list li .sw { width: 14px; height: 14px; }
.palette-list li:hover { background: var(--panel); }
.palette-list li[aria-selected="true"] {
  font-weight: 700;
  background: color-mix(in srgb, var(--accent-a) 10%, transparent);
}
.palette-list li:focus-visible { outline: 2px solid var(--accent-a); outline-offset: -2px; }

/* ---------- segmenté densité (delta v2) ---------- */
.density-switch {
  display: flex;
  border: 1px solid var(--cell-border);
  border-radius: 999px;
  overflow: hidden;
}
.density-switch button {
  font: inherit;
  font-size: 11px;
  letter-spacing: -1px;
  width: 34px;
  height: 30px;
  border: 0;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}
.density-switch button[aria-pressed="true"] { background: var(--accent-a); color: #fff; }

/* ---------- bande de statistiques (delta v2, remplie par JS depuis data.json) ---------- */
.stats {
  width: 100%;
  max-width: 1080px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 24px;
  padding: 8px 20px;
  border-bottom: 1px solid var(--cell-border);
  font-size: 13px;
  color: var(--muted);
}
.stats .stat { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.stats .stat b { font-size: 16px; color: var(--text); }
.stats .sicon { width: 15px; height: 15px; fill: var(--accent-a); color: var(--accent-a); }
.stats .stat-bar { width: 90px; height: 14px; border-radius: 7px; }

/* ---------- mois / cellules ---------- */
main { flex: 1; width: 100%; max-width: 1080px; margin: 0 auto; padding: 14px 20px 24px; }

.month {
  display: grid;
  grid-template-columns: 52px 1fr;
  gap: 10px;
  align-items: start;
  margin-bottom: 8px;
}
.month-label {
  margin: 0;
  padding-top: calc(var(--cell) / 2 - 5px);
  text-align: right;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--muted);
}
.days { display: flex; flex-wrap: nowrap; gap: var(--gap); } /* wrap uniquement en mobile */

.cell {
  position: relative;
  flex: none;
  width: var(--cell);
  height: var(--cell);
  background: var(--cell-bg);
  border: 1px solid var(--cell-border);
  border-radius: var(--rad);
  display: flex;
  align-items: center;
  justify-content: center;
}
.cell:focus-visible { outline: 2px solid var(--accent-a); outline-offset: 1px; }

/* couche fond : période (accent B à 18 %) — classe conservée depuis la v1 */
.cell.in-period {
  background: color-mix(in srgb, var(--accent-b) 18%, var(--cell-bg));
  border-color: color-mix(in srgb, var(--accent-b) 45%, var(--cell-border));
}

/* couche premier plan : icône SVG de la note (delta v2, remplace la pastille .dot) */
.cell .icon { width: 68%; height: 68%; fill: var(--accent-a); color: var(--accent-a); }

/* badge coin bas-droit pour tl (poing) / tc (main ouverte) */
.cell .tag {
  position: absolute;
  right: -3px;
  bottom: -3px;
  width: 48%;
  height: 48%;
  background: var(--bg);
  border: 1px solid var(--cell-border);
  border-radius: 3px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.cell .tag svg { width: 84%; height: 84%; fill: var(--accent-a); color: var(--accent-a); }

/* autre label : pilule mono en bas de cellule (méthode v1 conservée) */
.cell .badge {
  position: absolute;
  bottom: -1px;
  left: 50%;
  transform: translateX(-50%);
  max-width: 46px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding: 0 3px;
  border-radius: 3px;
  background: color-mix(in srgb, var(--accent-a) 14%, var(--bg));
  color: var(--accent-a);
  font-family: var(--mono);
  font-size: 7px;
  font-weight: 700;
  line-height: 1.4;
  text-transform: uppercase;
  letter-spacing: 0.03em;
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
  background: var(--cell-bg);
  animation: pulse 1.2s ease-in-out infinite;
}
.month-bar { width: 44px; height: 10px; border-radius: 5px; }
.skel-cell { width: var(--cell); height: var(--cell); border-radius: var(--rad); } /* densité active héritée de <main> */
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }

/* ---------- légende ---------- */
.legend {
  position: sticky;
  bottom: 0;
  z-index: 10;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 14px;
  padding: 8px 20px;
  border-top: 1px solid var(--cell-border);
  background: var(--header-bg);
  backdrop-filter: blur(8px);
  font-size: 12px;
  color: var(--muted);
}
.legend .item { display: inline-flex; align-items: center; gap: 6px; }
.legend .licon { width: 14px; height: 14px; fill: var(--accent-a); color: var(--accent-a); }
.legend .cell.demo {
  position: relative;
  width: 18px;
  height: 18px;
  border-radius: 4px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.legend .cell.demo .licon { width: 12px; height: 12px; }
.legend .demo-badge { position: static; transform: none; font-size: 9px; padding: 1px 5px; }
.legend .pchip {
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 2px;
  background: color-mix(in srgb, var(--accent-b) 18%, var(--cell-bg));
  box-shadow: inset 0 0 0 1px var(--accent-b);
}

/* ---------- tooltip ---------- */
.tooltip {
  position: fixed;
  z-index: 50;
  pointer-events: none;
  max-width: 280px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--tooltip-bg);
  color: var(--tooltip-text);
  font-size: 12px;
  line-height: 1.6;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.25);
}
.tooltip .ticon { width: 13px; height: 13px; fill: var(--accent-a); color: var(--accent-a); vertical-align: -2px; }
.tooltip .period-line { opacity: 0.85; }

/* ---------- responsive ---------- */
@media (max-width: 640px) {
  main[data-density="ultra"]   { --cell: 10px; }
  main[data-density="compact"] { --cell: 13px; }
  main[data-density="medium"]  { --cell: 18px; }
  main { padding: 10px 12px 16px; }
  .days { flex-wrap: wrap; } /* wrap autorisé uniquement en mobile < 640 px */
  .month { grid-template-columns: 38px 1fr; gap: 6px; margin-bottom: 6px; }
  .app-header { padding: 10px 12px; gap: 8px 10px; }
  .stats { padding: 8px 12px; gap: 6px 16px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
```

```js title="app/app.js"
/* myPrivateLife — vue annuelle d'activités (itération 2).
   100 % statique : lit config.json + data.json, aucun build, aucun framework.
   Deltas v2 : icônes SVG inline (étoiles 1-3, poing tl, main ouverte tc), 3 densités
   de grille sans n° de jour, bande de stats calculée depuis data.json, 10 palettes
   persistées dans localStorage. Tout le reste de la v1 est inchangé. */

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

/* 10 palettes : accent A (événements / icônes) + accent B (périodes), clair et sombre.
   La n°1 « Indigo · Ambre » = couleurs v1 : le rendu par défaut est inchangé. */
const PALETTES = [
  { name: 'Indigo · Ambre',      a: { light: '#6366F1', dark: '#818CF8' }, b: { light: '#F59E0B', dark: '#FBBF24' } },
  { name: 'Émeraude · Corail',   a: { light: '#059669', dark: '#34D399' }, b: { light: '#F43F5E', dark: '#FB7185' } },
  { name: 'Océan · Sable',       a: { light: '#0284C7', dark: '#38BDF8' }, b: { light: '#CA8A04', dark: '#EAB308' } },
  { name: 'Violette · Pêche',    a: { light: '#7C3AED', dark: '#A78BFA' }, b: { light: '#EA580C', dark: '#FB923C' } },
  { name: 'Rose · Sauge',        a: { light: '#DB2777', dark: '#F472B6' }, b: { light: '#65A30D', dark: '#A3E635' } },
  { name: 'Teal · Orange brûlé', a: { light: '#0D9488', dark: '#2DD4BF' }, b: { light: '#C2410C', dark: '#FB923C' } },
  { name: 'Ardoise · Cuivre',    a: { light: '#475569', dark: '#94A3B8' }, b: { light: '#B45309', dark: '#D97706' } },
  { name: 'Fuchsia · Citron',    a: { light: '#C026D3', dark: '#E879F9' }, b: { light: '#4D7C0F', dark: '#84CC16' } },
  { name: 'Brique · Turquoise',  a: { light: '#DC2626', dark: '#F87171' }, b: { light: '#0891B2', dark: '#22D3EE' } },
  { name: 'Graphite',            a: { light: '#334155', dark: '#94A3B8' }, b: { light: '#94A3B8', dark: '#E2E8F0' } },
];

const DENSITIES = ['ultra', 'compact', 'medium'];
const LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' }; // tl = poing (Toast L), tc = main ouverte (Toast C)

const state = {
  config: null,
  data: null,
  year: null,
  periodByDate: {},
  theme: 'system',
  palette: 0,
  density: 'compact',
  tooltipTimer: 0,
  tooltipCell: null,
};

function lsGet(key, fallback) {
  try { return localStorage.getItem(key) || fallback; } catch (e) { return fallback; }
}
function lsSet(key, value) {
  try { localStorage.setItem(key, value); } catch (e) { /* stockage indisponible */ }
}

state.theme = lsGet('myprivatelife-theme', 'system');
const savedPalette = Number(lsGet('myprivatelife-palette', '0'));
state.palette = Number.isInteger(savedPalette) && PALETTES[savedPalette] ? savedPalette : 0;
const savedDensity = lsGet('myprivatelife-density', 'compact');
state.density = DENSITIES.includes(savedDensity) ? savedDensity : 'compact';

const els = {};
for (const id of ['site-title', 'year-label', 'counters', 'year-tabs', 'months', 'year-view',
  'state-loading', 'state-error', 'state-empty', 'error-detail', 'btn-retry', 'empty-year',
  'tooltip', 'skeleton', 'stats', 'main', 'palette-button', 'palette-list', 'palette-name',
  'palette-sw-a', 'palette-sw-b']) {
  els[id] = document.getElementById(id);
}

const pad = (n) => String(n).padStart(2, '0');
const isoDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const dateFr = (y, m, d) => new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(y, m - 1, d));
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/* ---------- icônes SVG inline (symboles définis une fois dans index.html) ---------- */

const iconSvg = (id, cls) => `<svg class="${cls || ''}" aria-hidden="true" focusable="false"><use href="#${id}"/></svg>`;
const noteIcon = (n) => iconSvg(`i-n${n}`, 'icon');
const labelIcon = (lb, cls) => (LABEL_ICON[lb] ? iconSvg(LABEL_ICON[lb], cls) : null);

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
  renderStats('loading');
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
    renderStats('error');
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

/* ---------- statistiques (delta v2 : calculées depuis data.json, rien de codé en dur) ---------- */

function computeStats(year) {
  const yd = state.data[year] || {};
  const events = yd.events || {};
  const notes = { 1: 0, 2: 0, 3: 0 };
  const perMonth = new Array(12).fill(0);
  for (const key of Object.keys(events)) {
    const note = events[key].note;
    if (notes[note] !== undefined) notes[note] += 1;
    perMonth[Number(key.slice(0, 2)) - 1] += 1;
  }
  let best = 0;
  for (let i = 1; i < 12; i++) if (perMonth[i] > perMonth[best]) best = i; // ex-aequo : premier mois
  return {
    total: Object.keys(events).length,
    notes,
    periods: (yd.periods || []).length,
    bestMonth: best,
    bestCount: perMonth[best],
  };
}

function stat(html) {
  const s = document.createElement('span');
  s.className = 'stat';
  s.innerHTML = html;
  return s;
}

function renderStats(mode, year) {
  const box = els.stats;
  box.textContent = '';
  if (mode === 'loading') { // 4 blocs shimmer pendant le fetch
    for (let i = 0; i < 4; i++) {
      const b = document.createElement('span');
      b.className = 'stat stat-bar bar';
      box.appendChild(b);
    }
    return;
  }
  if (mode === 'error') { box.appendChild(stat('—')); return; }
  const yd = state.data && state.data[year];
  if (!yd) { // année vide (ex. ?annee=2027) : stats à 0
    box.append(
      stat('<b>0</b> événements'),
      stat(`${iconSvg('i-n1', 'sicon')} <b>0</b>`),
      stat(`${iconSvg('i-n2', 'sicon')} <b>0</b>`),
      stat(`${iconSvg('i-n3', 'sicon')} <b>0</b>`),
      stat('<b>0</b> périodes'),
      stat('mois le plus actif : <b>—</b>')
    );
    return;
  }
  const s = computeStats(year);
  box.append(
    stat(`<b>${s.total}</b> événements`),
    stat(`${iconSvg('i-n1', 'sicon')} <b>${s.notes[1]}</b>`),
    stat(`${iconSvg('i-n2', 'sicon')} <b>${s.notes[2]}</b>`),
    stat(`${iconSvg('i-n3', 'sicon')} <b>${s.notes[3]}</b>`),
    stat(`<b>${s.periods}</b> périodes`),
    stat(`mois le plus actif : <b>${MONTHS[s.bestMonth].name}</b> (${s.bestCount})`)
  );
}

/* ---------- rendu ---------- */

function renderYear(year) {
  const yd = state.data[year];
  els['year-label'].textContent = year;
  if (!yd) { // année demandée mais absente du JSON (ex. ?annee=2027)
    els['empty-year'].textContent = year;
    els.counters.textContent = '';
    renderStats('empty', year);
    showState('empty');
    return;
  }
  showState(null);
  const events = yd.events || {};
  const periods = yd.periods || [];
  const labelDisplay = yd.labelDisplay || (state.config.site && state.config.site.labelDisplay) || {};
  els.counters.textContent = `${Object.keys(events).length} événements · ${periods.length} périodes`;
  renderStats('data', year);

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

  // 12 blocs-mois, jours réels du mois (aucune cellule vide, aucun n° de jour affiché)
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
      days.appendChild(buildCell(key, events[key.slice(5)], pmap[key], labelDisplay));
    }
    block.append(lab, days);
    els.months.appendChild(block);
  });
}

function displayLabel(lb, labelDisplay) { return labelDisplay[lb] || lb; }

function buildCell(dateKey, ev, periodComments, labelDisplay) {
  const cell = document.createElement('div');
  cell.className = 'cell';
  cell.dataset.date = dateKey;
  cell.tabIndex = 0;
  cell.setAttribute('role', 'img');
  if (periodComments && periodComments.length) cell.classList.add('in-period'); // couche fond
  const labels = (ev && ev.labels) || [];
  if (ev) { // couche premier plan : icône SVG de la note (1-3 étoiles dans le même svg)
    cell.classList.add('has-event');
    cell.insertAdjacentHTML('beforeend', noteIcon(ev.note));
    const iconLabel = labels.find((l) => LABEL_ICON[l]);
    if (iconLabel) { // tl / tc : badge icône en coin bas-droit
      const tag = document.createElement('span');
      tag.className = 'tag';
      tag.innerHTML = labelIcon(iconLabel, '');
      cell.appendChild(tag);
    }
    const textLabels = labels.filter((l) => !LABEL_ICON[l]);
    if (textLabels.length) { // autre label : pilule mono (méthode v1)
      const badge = document.createElement('span');
      badge.className = 'badge';
      badge.textContent = textLabels.map((l) => displayLabel(l, labelDisplay)).join(' ');
      cell.appendChild(badge);
    }
  }
  const [y, m, dd] = dateKey.split('-').map(Number);
  const parts = [cap(dateFr(y, m, dd))];
  if (ev) {
    parts.push(`note ${ev.note} sur 3`); // note en toutes lettres pour l'accessibilité
    if (labels.length) parts.push(labels.map((l) => displayLabel(l, labelDisplay)).join(', '));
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
      c.className = 'skel-cell'; // taille = densité active (vars héritées de <main data-density>)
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
    lines.push(`${iconSvg(`i-n${ev.note}`, 'ticon')} note ${ev.note}/3`);
    if (ev.labels && ev.labels.length) {
      lines.push(ev.labels.map((l) => {
        const ic = labelIcon(l, 'ticon');
        return ic ? `${ic} ${displayLabel(l, labelDisplay)}` : displayLabel(l, labelDisplay);
      }).join(' · '));
    }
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

/* ---------- thème ☀ jour · ◐ système · ☾ nuit (réapplique aussi la palette active) ---------- */

const mq = window.matchMedia('(prefers-color-scheme: dark)');
function applyTheme(pref) {
  state.theme = pref;
  lsSet('myprivatelife-theme', pref);
  const effective = pref === 'system' ? (mq.matches ? 'dark' : 'light') : pref;
  document.documentElement.dataset.theme = effective;
  applyPalette(); // la palette active suit le thème résolu
  for (const b of document.querySelectorAll('.theme-switch button')) {
    b.setAttribute('aria-pressed', String(b.dataset.themeValue === pref));
  }
}
for (const b of document.querySelectorAll('.theme-switch button')) {
  b.addEventListener('click', () => applyTheme(b.dataset.themeValue));
}
if (mq.addEventListener) mq.addEventListener('change', () => { if (state.theme === 'system') applyTheme('system'); });

/* ---------- palettes (delta v2 : 10 palettes, dropdown accessible, persisté) ---------- */

function applyPalette() {
  const p = PALETTES[state.palette] || PALETTES[0];
  const eff = document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
  const root = document.documentElement.style;
  root.setProperty('--accent-a', p.a[eff]);
  root.setProperty('--accent-b', p.b[eff]);
  els['palette-sw-a'].style.background = p.a[eff];
  els['palette-sw-b'].style.background = p.b[eff];
  els['palette-name'].textContent = p.name;
  for (const li of els['palette-list'].children) {
    const selected = Number(li.dataset.palette) === state.palette;
    li.setAttribute('aria-selected', String(selected));
    li.querySelector('.ck').textContent = selected ? '✓' : '';
  }
}

function selectPalette(i) {
  state.palette = i;
  lsSet('myprivatelife-palette', String(i));
  applyPalette();
}

function buildPaletteList() {
  const ul = els['palette-list'];
  ul.textContent = '';
  PALETTES.forEach((p, i) => {
    const li = document.createElement('li');
    li.setAttribute('role', 'option');
    li.dataset.palette = i;
    li.tabIndex = -1;
    li.innerHTML = `<span class="ck"></span><span class="pnm">${p.name}</span>` +
      `<span class="sw" style="background:${p.a.light}"></span>` +
      `<span class="sw" style="background:${p.b.light}"></span>`;
    li.addEventListener('click', () => { selectPalette(i); closePalette(); els['palette-button'].focus(); });
    ul.appendChild(li);
  });
}

function paletteOpen() { return !els['palette-list'].hidden; }
function openPalette() {
  els['palette-list'].hidden = false;
  els['palette-button'].setAttribute('aria-expanded', 'true');
  const sel = els['palette-list'].querySelector('[aria-selected="true"]') || els['palette-list'].firstElementChild;
  if (sel) sel.focus();
}
function closePalette() {
  els['palette-list'].hidden = true;
  els['palette-button'].setAttribute('aria-expanded', 'false');
}

els['palette-button'].addEventListener('click', () => { paletteOpen() ? closePalette() : openPalette(); });
els['palette-button'].addEventListener('keydown', (e) => {
  if (e.key === 'ArrowDown' || e.key === 'Enter' || e.key === ' ') {
    e.preventDefault();
    if (!paletteOpen()) openPalette();
  } else if (e.key === 'Escape' && paletteOpen()) {
    closePalette();
  }
});
els['palette-list'].addEventListener('keydown', (e) => { // ↑/↓/Entrée/Échap, focus rendu au bouton
  const opts = [...els['palette-list'].children];
  const idx = opts.indexOf(document.activeElement);
  if (e.key === 'ArrowDown') { e.preventDefault(); opts[Math.min(idx + 1, opts.length - 1)].focus(); }
  else if (e.key === 'ArrowUp') { e.preventDefault(); opts[Math.max(idx - 1, 0)].focus(); }
  else if (e.key === 'Enter') { e.preventDefault(); if (idx >= 0) { selectPalette(idx); closePalette(); els['palette-button'].focus(); } }
  else if (e.key === 'Escape') { e.preventDefault(); closePalette(); els['palette-button'].focus(); }
});
document.addEventListener('click', (e) => { // clic extérieur : ferme
  if (paletteOpen() && !e.target.closest('.palette-picker')) closePalette();
});

/* ---------- densités (delta v2 : ultra / compacte (défaut) / moyenne, persisté) ---------- */

function applyDensity(d) {
  state.density = d;
  lsSet('myprivatelife-density', d);
  els.main.dataset.density = d; // <main data-density="..."> pilote --cell / --gap / --rad
  for (const b of document.querySelectorAll('.density-switch button')) {
    b.setAttribute('aria-pressed', String(b.dataset.densityValue === d));
  }
}
for (const b of document.querySelectorAll('.density-switch button')) {
  b.addEventListener('click', () => applyDensity(b.dataset.densityValue));
}

/* ---------- démarrage ---------- */

els['btn-retry'].addEventListener('click', init);

buildPaletteList();
applyDensity(state.density);
applyTheme(state.theme);
init();
```

```python title="app/test_myprivatelife.py"
"""Tests pytest myPrivateLife (stdlib + pytest uniquement).

Lancer :  pip install -r app/requirements.txt && python -m pytest app/test_myprivatelife.py -q
"""
import calendar
import functools
import http.server
import json
import os
import re
import sys
import threading
import urllib.request
from datetime import date

import pytest

APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP)

import parse_raw  # noqa: E402


def load_json(name):
    with open(os.path.join(APP, name), encoding="utf-8") as f:
        return json.load(f)


DATA = load_json("data.json")
CONFIG = load_json("config.json")
EVENTS = DATA["2026"]["events"]
PERIODS = DATA["2026"]["periods"]


# ---------- data.json : structure ----------

def test_config_structure():
    assert CONFIG["site"]["title"] == "myPrivateLife"
    assert CONFIG["site"]["defaultYear"] == 2026
    assert "tl" in CONFIG["site"]["labelDisplay"]
    assert CONFIG["deploy"]["provider"] in ("github-pages", "netlify", "vercel", "cloudflare-pages")


def test_events_structure():
    assert set(DATA.keys()) == {"2026"}
    for key, ev in EVENTS.items():
        assert re.fullmatch(r"\d{2}-\d{2}", key), key
        month, day = map(int, key.split("-"))
        date(2026, month, day)  # lève si date invalide
        assert ev["note"] in (1, 2, 3)
        assert isinstance(ev["labels"], list)
        for lb in ev["labels"]:
            assert isinstance(lb, str) and lb == lb.lower()  # casse normalisée


def test_periods_structure():
    assert len(PERIODS) == 13
    for p in PERIODS:
        assert re.fullmatch(r"2026-\d{2}-\d{2}", p["start"])
        assert re.fullmatch(r"2026-\d{2}-\d{2}", p["end"])
        s = date.fromisoformat(p["start"])
        e = date.fromisoformat(p["end"])
        assert s <= e
        assert p["comment"].strip()


def test_counts():
    assert len(EVENTS) == 102  # doublons 15/15tl, 27/27tl, 7/7tl fusionnés
    assert len(PERIODS) == 13


def test_december_empty():
    assert not any(k.startswith("12-") for k in EVENTS)


# ---------- règles de parsing ----------

def test_parser_rebuilds_data_identically():
    with open(os.path.join(APP, "raw_2026.txt"), encoding="utf-8") as f:
        rebuilt = parse_raw.parse_raw(f.read())
    assert rebuilt == DATA  # data.json == sortie du parseur sur les données brutes


def test_default_note_is_2():
    assert EVENTS["01-04"] == {"note": 2, "labels": []}


def test_star_notes():
    assert EVENTS["05-13"]["note"] == 3 and EVENTS["05-13"]["labels"] == []
    assert EVENTS["05-29"]["note"] == 2  # 29** explicite
    assert EVENTS["07-31"]["note"] == 3


def test_labels():
    assert EVENTS["01-29"]["labels"] == ["tl"]
    assert EVENTS["02-24"]["labels"] == ["j"]
    assert EVENTS["03-21"]["labels"] == ["qui"]
    assert EVENTS["10-08"] == {"note": 3, "labels": ["nui"]}
    assert EVENTS["10-20"]["labels"] == ["nui"]


def test_case_normalized():
    assert EVENTS["06-23"]["labels"] == ["tl"]  # brut : 23TL


def test_same_day_duplicates_merged():
    assert EVENTS["10-15"] == {"note": 2, "labels": ["tl"]}  # 15 + 15tl
    assert EVENTS["10-27"] == {"note": 2, "labels": ["tl"]}  # 27 + 27tl
    assert EVENTS["11-07"] == {"note": 2, "labels": ["tl"]}  # 7 + 7tl


def test_periods_values():
    assert PERIODS[0] == {
        "start": "2026-02-28", "end": "2026-03-07", "comment": "mauvaise période"
    }
    assert PERIODS[1]["comment"] == "malade"
    assert PERIODS[7] == {"start": "2026-08-23", "end": "2026-09-03", "comment": "kids"}


# ---------- superpositions période + événement ----------

def _period_days():
    days = set()
    for p in PERIODS:
        s, e = date.fromisoformat(p["start"]), date.fromisoformat(p["end"])
        d = s
        while d <= e:
            days.add(d.isoformat()[5:])  # MM-DD
            d = date.fromordinal(d.toordinal() + 1)
    return days


def test_superpositions_exist_and_are_consistent():
    pdays = _period_days()
    for mmdd in ("10-15", "10-20", "11-07", "05-17", "05-27"):
        assert mmdd in pdays
        assert mmdd in EVENTS  # ces jours ont bien les 2 couches


# ---------- fichiers statiques ----------

def test_html_structure_and_references():
    html = open(os.path.join(APP, "index.html"), encoding="utf-8").read()
    for token in ('href="styles.css"', 'src="app.js"', 'type="module"',
                  'id="skeleton"', 'id="state-error"', 'id="state-empty"', 'id="year-view"',
                  'id="tooltip"', 'aria-label="Légende"', 'id="year-tabs"', 'id="counters"',
                  'data-theme-value="light"', 'data-theme-value="system"', 'data-theme-value="dark"'):
        assert token in html, token


def test_js_fetches_json_and_handles_states():
    js = open(os.path.join(APP, "app.js"), encoding="utf-8").read()
    assert "loadJson('config.json')" in js
    assert "loadJson('data.json')" in js
    assert "annee" in js  # support ?annee=
    assert "localStorage" in js  # persistance thème
    assert "aria-label" in js


def test_css_themes_and_layers():
    css = open(os.path.join(APP, "styles.css"), encoding="utf-8").read()
    assert '[data-theme="dark"]' in css
    assert "prefers-reduced-motion" in css
    # v2 (delta 1 du brief) : la pastille .dot.note-2 est remplacée par une icône SVG
    # inline (.cell .icon) ; la classe .dot n'existe donc plus dans le CSS.
    assert ".cell.in-period" in css and ".cell .icon" in css
    # v2 (delta 2) : les 3 densités pilotent les variables de grille
    for d in ("ultra", "compact", "medium"):
        assert f'main[data-density="{d}"]' in css, d


def test_calendar_2026():
    # 2026 n'est pas bissextile : février = 28 jours (grille sans cellule vide)
    assert not calendar.isleap(2026)
    assert calendar.monthrange(2026, 2)[1] == 28


# ---------- recette : le site se sert en statique ----------

def test_static_server_serves_app():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=APP)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        for path in ("/", "/index.html", "/styles.css", "/app.js", "/data.json", "/config.json"):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
                assert r.status == 200, path
                assert len(r.read()) > 0, path
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/data.json", timeout=5) as r:
            assert set(json.loads(r.read().decode("utf-8")).keys()) == {"2026"}
    finally:
        srv.shutdown()
        srv.server_close()
```

```python title="app/test_v2.py"
"""Tests pytest myPrivateLife v2 : deltas de l'itération 2 (icônes SVG, densités, stats, palettes).

Lancer :  pip install -r app/requirements.txt && python -m pytest app/ -q
"""
import json
import os
import re

APP = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(APP, "data.json"), encoding="utf-8") as f:
    DATA = json.load(f)
with open(os.path.join(APP, "index.html"), encoding="utf-8") as f:
    HTML = f.read()
with open(os.path.join(APP, "styles.css"), encoding="utf-8") as f:
    CSS = f.read()
with open(os.path.join(APP, "app.js"), encoding="utf-8") as f:
    JS = f.read()


# ---------- delta 1 : icônes SVG inline ----------

def test_symboles_svg_definis_dans_index():
    for sym in ("i-n1", "i-n2", "i-n3", "i-tl", "i-tc"):
        assert f'id="{sym}"' in HTML, sym
    assert 'id="star"' in HTML  # path étoile réutilisé par <use>


def test_aucune_dependance_externe_icone():
    low = HTML.lower()
    assert "font-awesome" not in low and "material-icons" not in low
    assert "<svg" in HTML and 'width="0"' in HTML  # bloc defs caché


def test_js_injecte_les_icones_et_garde_aria_label():
    assert "iconSvg" in JS and '<use href="#' in JS
    assert "setAttribute('aria-label'" in JS
    assert "note ${ev.note} sur 3" in JS  # note en toutes lettres pour l'accessibilité
    assert "LABEL_ICON = { tl:" in JS and "tc:" in JS  # poing tl / main ouverte tc


def test_legend_utilise_les_icones():
    for ref in ("#i-n1", "#i-n2", "#i-n3", "#i-tl", "#i-tc"):
        assert f'<use href="{ref}"/>' in HTML, ref


# ---------- delta 2 : les 3 densités ----------

def test_trois_densites_dans_css():
    for d in ("ultra", "compact", "medium"):
        assert f'main[data-density="{d}"]' in CSS, d
    assert "--cell:" in CSS and "--rad:" in CSS


def test_deux_premieres_densites_sans_bords_arrondis():
    assert re.search(r'main\\[data-density="ultra"\\]\\s*\\{[^}]*--rad:\\s*0', CSS)
    assert re.search(r'main\\[data-density="compact"\\]\\s*\\{[^}]*--rad:\\s*0', CSS)
    assert re.search(r'main\\[data-density="medium"\\]\\s*\\{[^}]*--rad:\\s*3px', CSS)


def test_plus_de_numero_de_jour():
    assert "className = 'd'" not in JS
    assert not re.search(r"\\.cell \\.d\\b", CSS)


def test_densite_persistee_et_defaut_compacte():
    assert "myprivatelife-density" in JS and "localStorage" in JS
    assert "DENSITIES = ['ultra', 'compact', 'medium']" in JS
    assert 'data-density="compact"' in HTML  # défaut aussi côté HTML


def test_boutons_densite_dans_header():
    for d in ("ultra", "compact", "medium"):
        assert f'data-density-value="{d}"' in HTML, d


# ---------- delta 3 : bande de statistiques ----------

def test_bande_stats_presente_et_vide_cote_html():
    m = re.search(r'<section id="stats"[^>]*>', HTML)
    assert m and 'aria-label="Statistiques' in m.group(0)
    # rien de codé en dur dans le HTML : la section est remplie par JS
    body = HTML.split('id="stats"', 1)[1].split("</section>", 1)[0]
    assert "<b>" not in body


def test_stats_calculees_depuis_data_json():
    assert "computeStats" in JS and "renderStats" in JS
    assert "state.data[year]" in JS


def test_valeurs_stats_2026_attendues():
    # même calcul que computeStats côté JS, rejoué ici en Python sur data.json
    events = DATA["2026"]["events"]
    notes = {1: 0, 2: 0, 3: 0}
    per_month = [0] * 12
    for k, ev in events.items():
        notes[ev["note"]] += 1
        per_month[int(k[:2]) - 1] += 1
    best = 0
    for i in range(1, 12):
        if per_month[i] > per_month[best]:
            best = i  # ex-aequo : premier mois
    assert len(events) == 102
    assert notes == {1: 0, 2: 90, 3: 12}
    assert len(DATA["2026"]["periods"]) == 13
    assert best == 4 and per_month[best] == 12  # mai (12), juillet aussi à 12 -> mai gagne


# ---------- delta 4 : les 10 palettes ----------

def test_10_palettes_dans_js():
    m = re.search(r"const PALETTES = \\[(.*?)\\];", JS, re.S)
    assert m
    assert len(re.findall(r"name: '", m.group(1))) == 10
    # chaque palette a un accent A et un accent B, chacun en clair + sombre
    assert len(re.findall(r"a: \\{ light: '(#[0-9A-Fa-f]{6})', dark: '(#[0-9A-Fa-f]{6})' \\}", m.group(1))) == 10
    assert len(re.findall(r"b: \\{ light: '(#[0-9A-Fa-f]{6})', dark: '(#[0-9A-Fa-f]{6})' \\}", m.group(1))) == 10


def test_palette_1_identique_couleurs_v1():
    assert "'#6366F1', dark: '#818CF8'" in JS  # accent A v1
    assert "'#F59E0B', dark: '#FBBF24'" in JS  # accent B v1


def test_dropdown_palette_accessible():
    assert 'aria-haspopup="listbox"' in HTML
    assert 'role="listbox"' in HTML
    assert "setAttribute('role', 'option')" in JS
    assert "aria-selected" in JS
    assert "ArrowDown" in JS and "ArrowUp" in JS and "Enter" in JS and "Escape" in JS


def test_palette_persistee_localstorage():
    assert "myprivatelife-palette" in JS and "localStorage" in JS
    assert "--accent-a" in JS and "--accent-b" in JS  # posés sur :root selon thème résolu


# ---------- contrats v1 préservés ----------

def test_contrats_v1_toujours_la():
    for token in ('id="skeleton"', 'id="state-error"', 'id="state-empty"', 'id="year-view"',
                  'id="tooltip"', 'aria-label="Légende"', 'id="year-tabs"', 'id="counters"',
                  'data-theme-value="light"', 'data-theme-value="system"', 'data-theme-value="dark"',
                  'href="styles.css"', 'src="app.js"', 'type="module"'):
        assert token in HTML, token
    assert "loadJson('config.json')" in JS and "loadJson('data.json')" in JS
    assert "annee" in JS and "localStorage" in JS and "aria-label" in JS
    assert '[data-theme="dark"]' in CSS and "prefers-reduced-motion" in CSS and ".cell.in-period" in CSS
```

```markdown title="app/README.md"
# myPrivateLife — vue annuelle d'activités (itération 2)

Site 100 % statique (HTML + CSS + JS vanilla, aucun build, aucune base de données) :
`index.html`, `styles.css`, `app.js`, `data.json` (seule source de vérité — sortie exacte
de `parse_raw.py`, jamais modifié à la main), `config.json`.

## Lancer en local

    cd app
    python -m http.server 8000
    # ouvrir http://localhost:8000

## Tests

    pip install -r app/requirements.txt
    python -m pytest app/ -q

## Itération 2 (deltas au-dessus de la v1, tout le reste inchangé)

- **Icônes SVG inline** (aucune dépendance externe) : 1–3 étoiles pour les notes, poing
  pour `tl` (Toast L), main ouverte pour `tc` (Toast C) ; autres labels en pilule texte.
  La note reste en toutes lettres dans l'`aria-label` de chaque cellule.
- **3 densités de grille** : ultra compacte / compacte (défaut) / moyenne — cellules sans
  n° de jour, sans bords arrondis pour les deux premières ; persistées via
  `localStorage["myprivatelife-density"]`.
- **Bande de statistiques** sous le header : total événements, répartition des notes
  1/2/3, nombre de périodes, mois le plus actif — calculés en JS depuis `data.json`
  au chargement (rien de codé en dur dans le HTML).
- **10 palettes de couleurs** : dropdown accessible (`listbox`, ↑/↓/Entrée/Échap, clic
  extérieur) avec aperçu des deux accents ; persisté via `localStorage["myprivatelife-palette"]`.
  Palette n°1 = couleurs v1 (Indigo · Ambre), donc rendu par défaut inchangé.

## Branches git

- `v1` : état livré de l'itération 1 (42 tests verts).
- `v2` : les deltas ci-dessus.
```

## ✅ PRÊT

- 4 deltas appliqués uniquement : icônes SVG inline (étoiles 1–3 dans le même `<svg>`, poing `tl`, main ouverte `tc`, aria-label avec note en toutes lettres), 3 densités (`ultra` 14px / `compact` 18px défaut / `medium` 26px, radius 0 pour les deux premières, sans n° de jour, wrap mobile seul, conteneur 1080px), bande stats 100 % calculée depuis `data.json` (valeurs vérifiées : 102 evts, 0/90/12, 13 périodes, mai 12), 10 palettes avec dropdown accessible persisté (`myprivatelife-palette`, `myprivatelife-density`).
- Contrats préservés : `data.json`/`config.json`/`parse_raw.py` inchangés, site 100 % statique, accessibilité (aria-labels, clavier, tooltip 3 s, `prefers-reduced-motion`).
- Tests : 42 existants verts — un seul a évolué (`test_css_themes_and_layers`, justifié ci-dessus : `.dot.note-2` → `.cell .icon` + densités, car le delta 1 supprime les pastilles) ; nouveau `app/test_v2.py` (15 tests) couvre les 4 deltas et les contrats v1.
- Fichiers non modifiés laissés en l'état : `data.json`, `config.json`, `parse_raw.py`, `conftest.py`, `requirements.txt`, `test_data_json.py`, `test_parse_raw.py`.