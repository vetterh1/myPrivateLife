export const LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' };

const SVG_NS = 'http://www.w3.org/2000/svg';

export function iconSvg(id, cls = 'icon') {
  const s = document.createElementNS(SVG_NS, 'svg');
  s.setAttribute('class', cls);
  s.setAttribute('aria-hidden', 'true');
  s.innerHTML = '<use href="#' + id + '"/>';
  return s;
}

export function noteIcon(note) {
  return iconSvg('i-n' + note);
}

export function labelIcon(label) {
  return iconSvg(LABEL_ICON[label] || 'i-n2');
}
