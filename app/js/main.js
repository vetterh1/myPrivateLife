import { state } from './state.js';
import { renderHeatmap } from './heatmap.js';
nimport { renderStats } from './stats.js';
import { initControls, showSkeleton, showError, showEmpty, resolveYear } from './controls.js';
import { initPalette } from './palette.js';
import { bindTooltip } from './tooltip.js';

export async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('HTTP ' + res.status + ' pour ' + url);
  return res.json();
}

function renderYear(year) {
  state.year = year;
  document.getElementById('year-title').textContent = 'Année ' + year;
  document.getElementById('year-view').hidden = false;
  renderHeatmap(year);
  renderStats(year);
}

async function bootstrap() {
  showSkeleton(true);
  try {
    const config = await loadJson('config.json');
    const data = await loadJson('data.json');
    state.config = config;
    state.data = data;
    const urlYear = new URLSearchParams(window.location.search).get('annee');
    const year = resolveYear(urlYear, config, data);
    if (!year) {
      showEmpty(true, urlYear);
      return;
    }
    initControls();
    initPalette();
    bindTooltip();
    renderYear(year);
    showSkeleton(false);
  } catch (err) {
    showError(err);
  }
}

bootstrap();
