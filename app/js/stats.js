// stats.js — statistiques de l'année (bandeau + compteurs).
import { $ } from './dom.js';
import { state } from './store.js';
import { iconSvg } from './icons.js';

const MONTHS_SHORT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];

export function computeStats(year) {
  const yearData = state.data[year] || {};
  const events = yearData.events || {};
  const notes = { 1: 0, 2: 0, 3: 0 };
  const perMonth = new Array(12).fill(0);
  for (const key of Object.keys(events)) {
    const ev = events[key];
    if (notes[ev.note] !== undefined) notes[ev.note] += 1;
    const m = Number(String(key).slice(0, 2)) - 1;
    if (m >= 0 && m < 12) perMonth[m] += 1;
  }
  let best = 0;
  for (let i = 1; i < 12; i++) {
    if (perMonth[i] > perMonth[best]) best = i; // ex-aequo : premier mois conservé
  }
  return {
    total: Object.keys(events).length,
    notes,
    perMonth,
    bestMonth: best + 1,
    periods: (yearData.periods || []).length
  };
}

export function renderStats(year) {
  const el = $('#stats');
  if (!el) return;
  const s = computeStats(year);
  el.innerHTML = [
    `<span class="stat">${iconSvg('star')} <strong>${s.total}</strong> événements</span>`,
    `<span class="stat">${iconSvg('i-n1')} ${s.notes[1]}</span>`,
    `<span class="stat">${iconSvg('i-n2')} ${s.notes[2]}</span>`,
    `<span class="stat">${iconSvg('i-n3')} ${s.notes[3]}</span>`,
    `<span class="stat"><strong>${s.periods}</strong> périodes</span>`,
    `<span class="stat">Mois le plus chargé : <strong>${MONTHS_SHORT[s.bestMonth - 1]}</strong> (${s.perMonth[s.bestMonth - 1]})</span>`
  ].join('');
}
