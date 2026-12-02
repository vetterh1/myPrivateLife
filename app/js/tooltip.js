// tooltip.js — infobulle au survol des cellules.
import { $ } from './dom.js';
import { state } from './store.js';
import { eventsFor } from './calendar.js';

export function bindTooltip() {
  const tip = $('#tooltip');
  const view = $('#year-view');
  if (!tip || !view) return;
  view.addEventListener('mouseover', (e) => {
    const cell = e.target.closest('.cell');
    if (!cell || !cell.getAttribute('data-key')) {
      tip.hidden = true;
      return;
    }
    const ev = eventsFor(state.year)[cell.getAttribute('data-key')];
    if (!ev) {
      tip.hidden = true;
      return;
    }
    tip.textContent = `${cell.getAttribute('data-key')} — note ${ev.note} sur 3`;
    tip.hidden = false;
  });
  view.addEventListener('mouseleave', () => {
    tip.hidden = true;
  });
}
