## ✅ CHANGEMENTS
- **app/js/states.js** : `showError(err)` écrit désormais uniquement dans `#error-detail` si l’élément existe, préservant le bouton « Réessayer » et le reste de la section.

```title="app/js/states.js"
/* states.js — états d'affichage : chargement (skeleton), erreur, vide. */
import { $ } from './dom.js';

export function showSkeleton(on) {
  const s = $('#skeleton');
  if (s) s.hidden = !on;
  const l = $('#state-loading');
  if (l) l.hidden = !on;
}

export function showError(err) {
  showSkeleton(false);
  const e = $('#state-error');
  if (e) {
    e.hidden = false;
    const detail = $('#error-detail');
    if (detail) detail.textContent = `Erreur de chargement : ${err.message}`;
  }
}

export function showEmpty(on) {
  const e = $('#state-empty');
  if (e) e.hidden = !on;
}
```