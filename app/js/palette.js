// palette.js — palettes de couleurs (10 thèmes d'accent).
import { $ , $$ } from './dom.js';
import { state } from './store.js';

export const PALETTES = [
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

export function applyPalette(i) {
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

export function initPalette() {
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
