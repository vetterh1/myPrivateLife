## ✅ CHANGES
- **app/js/states.js** : `showError(err)` ne modifie plus `box.textContent` mais écrit uniquement dans `#error-detail` si l’élément existe, préservant le bouton « Réessayer » et le reste de la section.

```typescript
// runtypescript: write corrected app/js/states.js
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

```title="app/js/dom.js"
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