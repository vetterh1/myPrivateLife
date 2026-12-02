export function bindTooltip() {
  const tip = document.getElementById('tooltip');
  document.addEventListener('pointerover', (e) => {
    const cell = e.target.closest ? e.target.closest('.cell') : null;
    if (!cell || !cell.dataset.tip) { tip.hidden = true; return; }
    tip.textContent = cell.dataset.tip;
    tip.hidden = false;
    const r = cell.getBoundingClientRect();
    tip.style.left = r.left + 'px';
    tip.style.top = (r.bottom + 6) + 'px';
  });
  document.addEventListener('pointerout', (e) => {
    if (e.target.closest && e.target.closest('.cell')) tip.hidden = true;
  });
}
