// icons.js — icônes SVG inline et libellés d'accessibilité.
export const LABEL_ICON = { tl: 'Poing levé — présent la journée', tc: 'Main ouverte — astreinte', n1: 'Note 1 sur 3', n2: 'Note 2 sur 3', n3: 'Note 3 sur 3' };

export function iconSvg(id, cls = '') {
  return `<svg class="icon${cls ? ' ' + cls : ''}" aria-hidden="true" focusable="false"><use href="#${id}"/></svg>`;
}
