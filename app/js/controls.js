import { state } from './state.js';

export const DENSITIES = ['ultra', 'compact', 'medium'];
const THEME_KEY = 'myprivatelife-theme';
const DENSITY_KEY = 'myprivatelife-density';

export function showSkeleton(show) {
  document.getElementById('skeleton').hidden = !show;
  if (show) document.getElementById('year-view').hidden = true;
}

export function showError(err) {
  showSkeleton(false);
  const box = document.getElementById('state-error');
  box.hidden = false;
  box.textContent = 'Erreur de chargement : ' + (err && err.message ? err.message : err);
}

export function showEmpty(show, year) {
  const box = document.getElementById('state-empty');
  box.hidden = !show;
  if (show) box.textContent = `Aucune donnée pour l'année ${year != null ? year : 'demandée'}.`;
  if (show) document.getElementById('year-view').hidden = true;
}

export function resolveYear(urlYear, config, data) {
  if (urlYear && Object.prototype.hasOwnProperty.call(data, urlYear)) return urlYear;
  const def = String(config.site.defaultYear);
  return Object.prototype.hasOwnProperty.call(data, def) ? def : null;
}

export function applyTheme(theme) {
  state.theme = theme;
  localStorage.setItem(THEME_KEY, theme);
  const resolved = theme === 'system'
    ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
    : theme;
  document.documentElement.setAttribute('data-theme', resolved);
  document.querySelectorAll('[data-theme-value]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(btn.getAttribute('data-theme-value') === theme));
  });
  document.documentElement.dispatchEvent(new Event('themechange'));
}

export function applyDensity(density) {
  if (!DENSITIES.includes(density)) density = 'compact';
  state.density = density;
  localStorage.setItem(DENSITY_KEY, density);
  document.querySelector('main').setAttribute('data-density', density);
  document.querySelectorAll('[data-density-value]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(btn.getAttribute('data-density-value') === density));
  });
}

export function initControls() {
  const savedTheme = localStorage.getItem(THEME_KEY) || 'system';
  document.querySelectorAll('[data-theme-value]').forEach((btn) => {
    btn.addEventListener('click', () => applyTheme(btn.getAttribute('data-theme-value')));
  });
  applyTheme(savedTheme);

  const savedDensity = localStorage.getItem(DENSITY_KEY) || 'compact';
  document.querySelectorAll('[data-density-value]').forEach((btn) => {
    btn.addEventListener('click', () => applyDensity(btn.getAttribute('data-density-value')));
  });
  applyDensity(savedDensity);

  const tabs = document.getElementById('year-tabs');
  tabs.textContent = '';
  for (const year of Object.keys(state.data)) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = year;
    b.setAttribute('aria-label', 'Année ' + year);
    b.setAttribute('aria-current', String(year === state.year));
    b.addEventListener('click', () => {
      const url = new URL(window.location.href);
      url.searchParams.set('annee', year);
      window.location.href = url.toString();
    });
    tabs.appendChild(b);
  }
}
