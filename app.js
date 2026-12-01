/* MAYEAR — vue annuelle d'activités (itération 1).
   100 % statique : lit config.json + data.json, aucun build, aucun framework. */

const MONTHS = [
  { short: 'JANV.', name: 'janvier' },
  { short: 'FÉVR.', name: 'février' },
  { short: 'MARS', name: 'mars' },
  { short: 'AVR.', name: 'avril' },
  { short: 'MAI', name: 'mai' },
  { short: 'JUIN', name: 'juin' },
  { short: 'JUIL.', name: 'juillet' },
  { short: 'AOÛT', name: 'août' },
  { short: 'SEPT.', name: 'septembre' },
  { short: 'OCT.', name: 'octobre' },
  { short: 'NOV.', name: 'novembre' },
  { short: 'DÉC.', name: 'décembre' },
];

const state = {
  config: null,
  data: null,
  year: null,
  periodByDate: {},
  theme: 'system',
  tooltipTimer: 0,
  tooltipCell: null,
};

try { state.theme = localStorage.getItem('mayear-theme') || 'system'; } catch (e) { /* stockage indisponible */ }

const els = {};
for (const id of ['site-title', 'year-label', 'counters', 'year-tabs', 'months', 'year-view',
  'state-loading', 'state-error', 'state-empty', 'error-detail', 'btn-retry', 'empty-year',
  'tooltip', 'skeleton']) {
  els[id] = document.getElementById(id);
}

const pad = (n) => String(n).padStart(2, '0');
const isoDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const dateFr = (y, m, d) => new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(y, m - 1, d));
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/* ---------- chargement ---------- */

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url} → HTTP ${res.status}`);
  return res.json();
}

function showState(name) {
  for (const key of ['loading', 'error', 'empty']) els[`state-${key}`].hidden = key !== name;
  els['year-view'].hidden = name !== null;
}

async function init() {
  showState('loading');
  buildSkeleton();
  try {
    const [config, data] = await Promise.all([loadJson('config.json'), loadJson('data.json')]);
    state.config = config;
    state.data = data;
    els['site-title'].textContent = (config.site && config.site.title) || 'MAYEAR';
    buildYearTabs();
    selectYear(pickYear(), false);
  } catch (err) {
    els['error-detail'].textContent = String((err && err.message) || err);
    showState('error');
  }
}

/* ---------- années ---------- */

function availableYears() { return Object.keys(state.data).sort(); }

function pickYear() {
  const asked = new URLSearchParams(location.search).get('annee');
  const years = availableYears();
  if (asked && state.data[asked]) return asked;
  const def = String((state.config.site && state.config.site.defaultYear) || '');
  if (def && state.data[def]) return def;
  return years[0];
}

function buildYearTabs() {
  els['year-tabs'].textContent = '';
  for (const y of availableYears()) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = y;
    b.dataset.year = y;
    b.addEventListener('click', () => selectYear(y, true));
    els['year-tabs'].appendChild(b);
  }
}

function selectYear(year, updateUrl) {
  state.year = year;
  if (updateUrl) history.replaceState(null, '', `?annee=${year}`);
  renderYear(year);
}

/* ---------- rendu ---------- */

function renderYear(year) {
  const yd = state.data[year];
  els['year-label'].textContent = year;
  if (!yd) { // année demandée mais absente du JSON (ex. ?annee=2027)
    els['empty-year'].textContent = year;
    els.counters.textContent = '';
    showState('empty');
    return;
  }
  showState(null);
  const events = yd.events || {};
  const periods = yd.periods || [];
  const labelDisplay = yd.labelDisplay || (state.config.site && state.config.site.labelDisplay) || {};
  els.counters.textContent = `${Object.keys(events).length} événements · ${periods.length} périodes`;

  for (const b of els['year-tabs'].children) b.classList.toggle('active', b.dataset.year === year);

  // carte date ISO -> commentaires de période (bornes incluses)
  const pmap = {};
  for (const p of periods) {
    let d = new Date(`${p.start}T00:00:00`);
    const end = new Date(`${p.end}T00:00:00`);
    while (d <= end) {
      const key = isoDate(d);
      (pmap[key] = pmap[key] || []).push(p.comment);
      d = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1);
    }
  }
  state.periodByDate = pmap;

  // 12 blocs-mois, jours réels du mois (aucune cellule vide)
  els.months.textContent = '';
  const y = Number(year);
  MONTHS.forEach((mo, mi) => {
    const block = document.createElement('section');
    block.className = 'month';
    const lab = document.createElement('h2');
    lab.className = 'month-label';
    lab.textContent = mo.short;
    lab.title = mo.name;
    const days = document.createElement('div');
    days.className = 'days';
    const nbDays = new Date(y, mi + 1, 0).getDate();
    for (let day = 1; day <= nbDays; day++) {
      const key = `${year}-${pad(mi + 1)}-${pad(day)}`;
      days.appendChild(buildCell(key, day, events[key.slice(5)], pmap[key], labelDisplay));
    }
    block.append(lab, days);
    els.months.appendChild(block);
  });
}

function displayLabel(lb, labelDisplay) { return labelDisplay[lb] || lb; }

function buildCell(dateKey, day, ev, periodComments, labelDisplay) {
  const cell = document.createElement('div');
  cell.className = 'cell';
  cell.dataset.date = dateKey;
  cell.tabIndex = 0;
  cell.setAttribute('role', 'img');
  const d = document.createElement('span');
  d.className = 'd';
  d.textContent = day;
  cell.appendChild(d);
  if (periodComments && periodComments.length) cell.classList.add('in-period'); // couche fond
  if (ev) { // couche premier plan
    cell.classList.add('has-event');
    const dot = document.createElement('span');
    dot.className = `dot note-${ev.note}`;
    cell.appendChild(dot);
    if (ev.labels && ev.labels.length) {
      const badge = document.createElement('span');
      badge.className = 'badge';
      badge.textContent = ev.labels.join(' '); // libellé complet dans le tooltip
      cell.appendChild(badge);
    }
  }
  const [y, m, dd] = dateKey.split('-').map(Number);
  const parts = [cap(dateFr(y, m, dd))];
  if (ev) {
    parts.push(`note ${ev.note}/3`);
    if (ev.labels && ev.labels.length) parts.push(`labels : ${ev.labels.map((l) => displayLabel(l, labelDisplay)).join(', ')}`);
  } else {
    parts.push('aucun événement');
  }
  if (periodComments && periodComments.length) parts.push(`période : ${periodComments.join(', ')}`);
  cell.setAttribute('aria-label', parts.join(', '));
  return cell;
}

/* ---------- skeleton ---------- */

function buildSkeleton() {
  const sk = els.skeleton;
  sk.textContent = '';
  for (let m = 0; m < 12; m++) {
    const row = document.createElement('div');
    row.className = 'month';
    const bar = document.createElement('div');
    bar.className = 'bar month-bar';
    const days = document.createElement('div');
    days.className = 'days';
    const n = new Date(2026, m + 1, 0).getDate();
    for (let i = 0; i < n; i++) {
      const c = document.createElement('div');
      c.className = 'cell skel-cell';
      days.appendChild(c);
    }
    row.append(bar, days);
    sk.appendChild(row);
  }
}

/* ---------- tooltip (hover / focus clavier / tap mobile 3 s) ---------- */

function showTooltip(cell) {
  const dateKey = cell.dataset.date;
  const [y, m, d] = dateKey.split('-').map(Number);
  const yd = state.data[state.year];
  const ev = (yd.events || {})[dateKey.slice(5)];
  const labelDisplay = yd.labelDisplay || (state.config.site && state.config.site.labelDisplay) || {};
  const periods = state.periodByDate[dateKey] || [];
  const lines = [`<strong>${cap(dateFr(y, m, d))}</strong>`];
  if (ev) {
    lines.push(`<span class="stars">${'★'.repeat(ev.note)}${'☆'.repeat(3 - ev.note)}</span> note ${ev.note}/3`);
    if (ev.labels && ev.labels.length) lines.push(`labels : ${ev.labels.map((l) => displayLabel(l, labelDisplay)).join(' · ')}`);
  } else {
    lines.push('aucun événement');
  }
  if (periods.length) lines.push(`<span class="period-line">période : « ${periods.join(' », « ')} »</span>`);
  els.tooltip.innerHTML = lines.join('<br>');
  els.tooltip.hidden = false;
  const r = cell.getBoundingClientRect();
  const tr = els.tooltip.getBoundingClientRect();
  const left = Math.max(8, Math.min(r.left + r.width / 2 - tr.width / 2, window.innerWidth - tr.width - 8));
  let top = r.bottom + 8;
  if (top + tr.height > window.innerHeight - 8) top = r.top - tr.height - 8;
  els.tooltip.style.left = `${left}px`;
  els.tooltip.style.top = `${top}px`;
}

function hideTooltip() {
  els.tooltip.hidden = true;
  state.tooltipCell = null;
  clearTimeout(state.tooltipTimer);
}

els.months.addEventListener('mouseover', (e) => {
  const c = e.target.closest('.cell[data-date]');
  if (c && c !== state.tooltipCell) { state.tooltipCell = c; showTooltip(c); }
});
els.months.addEventListener('mouseout', (e) => {
  if (state.tooltipCell && !state.tooltipCell.contains(e.relatedTarget)) hideTooltip();
});
els.months.addEventListener('focusin', (e) => {
  const c = e.target.closest('.cell[data-date]');
  if (c) { state.tooltipCell = c; showTooltip(c); }
});
els.months.addEventListener('focusout', () => hideTooltip());
els.months.addEventListener('click', (e) => { // tap mobile : tooltip 3 s
  const c = e.target.closest('.cell[data-date]');
  if (!c) return;
  state.tooltipCell = c;
  showTooltip(c);
  clearTimeout(state.tooltipTimer);
  state.tooltipTimer = setTimeout(hideTooltip, 3000);
});

/* ---------- thème : ☀ jour · ◐ système · ☾ nuit ---------- */

const mq = window.matchMedia('(prefers-color-scheme: dark)');
function applyTheme(pref) {
  state.theme = pref;
  try { localStorage.setItem('mayear-theme', pref); } catch (e) { /* ignore */ }
  const effective = pref === 'system' ? (mq.matches ? 'dark' : 'light') : pref;
  document.documentElement.dataset.theme = effective;
  for (const b of document.querySelectorAll('.theme-switch button')) {
    b.setAttribute('aria-pressed', String(b.dataset.themeValue === pref));
  }
}
for (const b of document.querySelectorAll('.theme-switch button')) {
  b.addEventListener('click', () => applyTheme(b.dataset.themeValue));
}
if (mq.addEventListener) mq.addEventListener('change', () => { if (state.theme === 'system') applyTheme('system'); });

/* ---------- démarrage ---------- */

els['btn-retry'].addEventListener('click', init);

applyTheme(state.theme);
init();
