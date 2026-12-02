// main.js — point d'entrée : chargement des données puis initialisation.
import { state } from './store.js';
import { loadJson } from './load.js';
import { showSkeleton, showError, showEmpty } from './states.js';
import { initTheme } from './theme.js';
import { initDensity } from './density.js';
import { initPalette } from './palette.js';
import { selectYear } from './calendar.js';
import { renderStats } from './stats.js';
import { bindTooltip } from './tooltip.js';

async function init() {
  showSkeleton(true);
  try {
    const [config, data] = await Promise.all([loadJson('config.json'), loadJson('data.json')]);
    state.config = config;
    state.data = data;
    state.years = Object.keys(data).sort();
    if (!state.years.length) {
      showEmpty(true);
      showSkeleton(false);
      return;
    }
    const savedYear = Number(localStorage.getItem('annee'));
    state.year = state.years.map(Number).includes(savedYear)
      ? savedYear
      : Number(state.years[state.years.length - 1]);
    initTheme();
    initDensity();
    initPalette();
    bindTooltip();
    selectYear(state.year);
    showSkeleton(false);
  } catch (err) {
    showError(err);
  }
}

document.addEventListener('DOMContentLoaded', init);
