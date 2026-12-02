import { state } from './state.js';
import { el } from './dom.js';

export function computeStats(year) {
  const bucket = state.data[year];
  const events = bucket.events;
  const notes = { 1: 0, 2: 0, 3: 0 };
  const perMonth = new Array(12).fill(0);
  for (const key of Object.keys(events)) {
    const ev = events[key];
    notes[ev.note] += 1;
    perMonth[Number(key.slice(0, 2)) - 1] += 1;
  }
  let best = 0;
  for (let i = 1; i < 12; i++) if (perMonth[i] > perMonth[best]) best = i; // ex-aequo : premier mois
  return {
    total: Object.keys(events).length,
    notes,
    periods: bucket.periods.length,
    bestMonth: best + 1,
    bestCount: perMonth[best],
  };
}

const MONTH_SHORT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin',
  'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];

export function renderStats(year) {
  const s = computeStats(year);
  const box = document.getElementById('stats');
  box.textContent = '';
  const items = [
    `${s.total} jours notés`,
    `notes : 1→${s.notes[1]}, 2→${s.notes[2]}, 3→${s.notes[3]}`,
    `${s.periods} périodes`,
    `mois le plus chargé : ${MONTH_SHORT[s.bestMonth - 1]} (${s.bestCount})`,
  ];
  for (const txt of items) box.appendChild(el('span', 'stat', txt));
}
