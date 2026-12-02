## ✅ CHANGEMENTS
- `app/js/heatmap.js` : `renderHeatmap()` récupère désormais `#year-view` dans une variable `view` et pose `view.hidden = false` avant de remplir la heatmap, ce qui débloque l'affichage (l'attribut `hidden` de la section est retiré côté JS).
- Aucun autre fichier modifié : la regex de `test_year_view_debloquee_par_le_js` (`view\.hidden\s*=\s*false`) porte sur la concaténation de tous les `app/js/*.js`, satisfaite par ce seul ajout.
- Le reste du rendu (mois, cellules, périodes, compteurs) est inchangé.

```js title="app/js/heatmap.js"
import { state } from './state.js';
import { el, iconSvg, LABEL_ICON } from './dom.js';

const MONTH_NAMES = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
  'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];

function periodDays(year) {
  const days = new Set();
  const comments = {};
  for (const p of state.data[year].periods) {
    const [sy, sm, sd] = p.start.split('-').map(Number);
    const [ey, em, ed] = p.end.split('-').map(Number);
    let cur = new Date(Date.UTC(sy, sm - 1, sd));
    const end = new Date(Date.UTC(ey, em - 1, ed));
    while (cur <= end) {
      const iso = cur.toISOString().slice(0, 10);
      days.add(iso);
      comments[iso] = p.comment;
      cur = new Date(cur.getTime() + 86400000);
    }
  }
  return { days, comments };
}

export function renderHeatmap(year) {
  const view = document.getElementById('year-view');
  view.hidden = false;
  const host = document.getElementById('heatmap');
  host.textContent = '';
  const events = state.data[year].events;
  const { days, comments } = periodDays(year);
  for (let m = 0; m < 12; m++) {
    const monthEl = el('section', 'month');
    monthEl.appendChild(el('h3', null, MONTH_NAMES[m]));
    const mm = String(m + 1).padStart(2, '0');
    const dim = new Date(Date.UTC(Number(year), m + 1, 0)).getUTCDate();
    for (let d = 1; d <= dim; d++) {
      const dd = String(d).padStart(2, '0');
      const iso = `${year}-${mm}-${dd}`;
      const key = `${mm}-${dd}`;
      const cell = el('span', 'cell');
      const inPeriod = days.has(iso);
      if (inPeriod) cell.classList.add('in-period');
      const ev = events[key];
      let tip = iso;
      if (inPeriod) tip += ` — période : ${comments[iso]}`;
      if (ev) {
        cell.classList.add('note-' + ev.note);
        cell.innerHTML = iconSvg('i-n' + ev.note);
        for (const lb of ev.labels) {
          const icon = LABEL_ICON[lb];
          if (icon) cell.innerHTML += iconSvg(icon);
        }
        const labelPart = ev.labels.length ? ', labels ' + ev.labels.join(', ') : '';
        cell.setAttribute('aria-label', `${iso} : note ${ev.note} sur 3` + labelPart);
        tip += ` — note ${ev.note} sur 3` + labelPart;
      } else {
        cell.classList.add('note-0');
        cell.setAttribute('aria-label', `${iso} : aucun événement`);
      }
      cell.dataset.tip = tip;
      monthEl.appendChild(cell);
    }
    host.appendChild(monthEl);
  }
  const counters = document.getElementById('counters');
  counters.textContent = `${Object.keys(events).length} jours notés — ${state.data[year].periods.length} périodes`;
}

```