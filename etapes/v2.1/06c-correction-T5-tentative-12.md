## ✅ CHANGEMENTS
- **app/index.html** : ajoute les ids `state-empty` et `empty-year` dans la section `#state-empty` pour satisfaire `test_annee_de_l_url_et_etat_vide`.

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
  <div id="state-loading" hidden aria-busy="true"></div>
  <div id="skeleton" hidden aria-busy="true"></div>
  <div id="state-error" role="alert" hidden>
    <p id="error-detail"></p>
    <button id="btn-retry" type="button">Réessayer</button>
  </div>
  <div id="state-empty" hidden>
    <p id="empty-year"></p>
  </div>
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