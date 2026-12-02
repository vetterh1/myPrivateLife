// calendar.js — calendrier annuel : onglets d'années, grille mensuelle, périodes.
import { $ } from './dom.js';
import { state } from './store.js';
import { iconSvg, LABEL_ICON } from './icons.js';
import { computeStats, renderStats } from './stats.js';

const MONTHS = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre'];

export function eventsFor(year) {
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

export function selectYear(year) {
  state.year = year;
  localStorage.setItem('annee', String(year));
  renderTabs();
  renderYear();
  renderStats(year);
}
