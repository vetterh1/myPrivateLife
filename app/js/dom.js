export const LABEL_ICON = { tl: 'i-tl', tc: 'i-tc' };

export function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

export function iconSvg(id) {
  return `<svg class="icon" aria-hidden="true"><use href="#${id}"/></svg>`;
}
