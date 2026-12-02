import { state } from './state.js';

export const PALETTES = [
  { name: 'Indigo',   a: { light: '#6366F1', dark: '#818CF8' }, b: { light: '#F59E0B', dark: '#FBBF24' } },
  { name: 'Ambre',    a: { light: '#D97706', dark: '#FBBF24' }, b: { light: '#0EA5E9', dark: '#38BDF8' } },
  { name: 'Émeraude', a: { light: '#059669', dark: '#34D399' }, b: { light: '#DB2777', dark: '#F472B6' } },
  { name: 'Rose',     a: { light: '#DB2777', dark: '#F472B6' }, b: { light: '#7C3AED', dark: '#A78BFA' } },
  { name: 'Océan',    a: { light: '#0284C7', dark: '#38BDF8' }, b: { light: '#65A30D', dark: '#A3E635' } },
  { name: 'Violet',   a: { light: '#7C3AED', dark: '#A78BFA' }, b: { light: '#EA580C', dark: '#FB923C' } },
  { name: 'Citron',   a: { light: '#65A30D', dark: '#A3E635' }, b: { light: '#0891B2', dark: '#22D3EE' } },
  { name: 'Corail',   a: { light: '#DC2626', dark: '#F87171' }, b: { light: '#0D9488', dark: '#2DD4BF' } },
  { name: 'Menthe',   a: { light: '#0D9488', dark: '#2DD4BF' }, b: { light: '#9333EA', dark: '#C084FC' } },
  { name: 'Ardoise',  a: { light: '#475569', dark: '#94A3B8' }, b: { light: '#B45309', dark: '#FCD34D' } },
];

const PALETTE_KEY = 'myprivatelife-palette';

export function applyPalette(index) {
  const pal = PALETTES[index] || PALETTES[0];
  state.palette = PALETTES.indexOf(pal);
  localStorage.setItem(PALETTE_KEY, String(state.palette));
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';
  const root = document.documentElement;
  root.style.setProperty('--accent-a', dark ? pal.a.dark : pal.a.light);
  root.style.setProperty('--accent-b', dark ? pal.b.dark : pal.b.light);
  document.getElementById('palette-name').textContent = pal.name;
  const list = document.getElementById('palette-list');
  Array.from(list.children).forEach((li, i) => {
    li.setAttribute('aria-selected', String(i === state.palette));
  });
}

export function initPalette() {
  const btn = document.getElementById('palette-btn');
  const list = document.getElementById('palette-list');
  list.textContent = '';
  PALETTES.forEach((pal, i) => {
    const li = document.createElement('li');
    li.setAttribute('role', 'option');
    li.setAttribute('aria-selected', String(i === state.palette));
    li.textContent = pal.name;
    li.addEventListener('click', () => { applyPalette(i); closeList(); btn.focus(); });
    list.appendChild(li);
  });
  function openList() { list.hidden = false; btn.setAttribute('aria-expanded', 'true'); }
  function closeList() { list.hidden = true; btn.setAttribute('aria-expanded', 'false'); }
  btn.addEventListener('click', () => (list.hidden ? openList() : closeList()));
  btn.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { openList(); list.focus(); e.preventDefault(); }
  });
  list.tabIndex = -1;
  list.addEventListener('keydown', (e) => {
    const options = Array.from(list.children);
    let i = options.findIndex((o) => o.getAttribute('aria-selected') === 'true');
    if (e.key === 'ArrowDown') { i = Math.min(i + 1, options.length - 1); e.preventDefault(); }
    else if (e.key === 'ArrowUp') { i = Math.max(i - 1, 0); e.preventDefault(); }
    else if (e.key === 'Enter') { applyPalette(i); closeList(); btn.focus(); e.preventDefault(); return; }
    else if (e.key === 'Escape') { closeList(); btn.focus(); e.preventDefault(); return; }
    else return;
    options.forEach((o, j) => o.setAttribute('aria-selected', String(j === i)));
    state.palette = i;
  });
  document.addEventListener('click', (e) => { if (!e.target.closest('.palette')) closeList(); });
  document.documentElement.addEventListener('themechange', () => applyPalette(state.palette));
  applyPalette(Number(localStorage.getItem(PALETTE_KEY) || 0));
}
