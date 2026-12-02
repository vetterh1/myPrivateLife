// density.js — densité de la grille (ultra / compact / medium).
import { $ , $$ } from './dom.js';
import { state } from './store.js';

export const DENSITIES = ['ultra', 'compact', 'medium'];

export function applyDensity(d) {
  if (!DENSITIES.includes(d)) d = 'compact';
  state.density = d;
  const main = $('main');
  if (main) main.setAttribute('data-density', d);
  localStorage.setItem('myprivatelife-density', d);
  $$('[data-density-value]').forEach((b) => {
    b.setAttribute('aria-pressed', b.getAttribute('data-density-value') === d ? 'true' : 'false');
  });
}

export function initDensity() {
  applyDensity(localStorage.getItem('myprivatelife-density') || 'compact');
  $$('[data-density-value]').forEach((b) => {
    b.addEventListener('click', () => applyDensity(b.getAttribute('data-density-value')));
  });
}
