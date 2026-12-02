// theme.js — thème clair / système / sombre (persistance localStorage).
import { $$ } from './dom.js';
import { state } from './store.js';
import { applyPalette } from './palette.js';

function resolveTheme(t) {
  if (t === 'dark') return 'dark';
  if (t === 'light') return 'light';
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

export function applyTheme(t) {
  state.theme = t;
  localStorage.setItem('myprivatelife-theme', t);
  document.documentElement.setAttribute('data-theme', resolveTheme(t));
  $$('[data-theme-value]').forEach((b) => {
    b.setAttribute('aria-pressed', b.getAttribute('data-theme-value') === t ? 'true' : 'false');
  });
  applyPalette(state.palette); // rafraîchit les accents clair/sombre
}

export function initTheme() {
  const saved = localStorage.getItem('myprivatelife-theme') || 'system';
  applyTheme(['light', 'system', 'dark'].includes(saved) ? saved : 'system');
  $$('[data-theme-value]').forEach((b) => {
    b.addEventListener('click', () => applyTheme(b.getAttribute('data-theme-value')));
  });
}
