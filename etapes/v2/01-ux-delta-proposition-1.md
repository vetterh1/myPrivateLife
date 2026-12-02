# myPrivateLife v2 — Deltas UX/UI (à appliquer par-dessus la v1, le reste est inchangé)

## 0. Ce qui ne change pas
Parcours 4 états (chargement / annuel / erreur / vide), tooltip hover/focus/tap, switch thème 3 positions persisté, sélecteur d'année, légende fixe, `data.json` intouché, site 100 % statique. Aucun renommage de classes CSS existant (tests inchangés).

---

## 1. Icônes SVG inline (notes + types d'activité)

**Règle générale** : icône = `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">` injecté en inline par JS (template string), `fill`/`stroke = currentColor`, couleur = `--accent-a` (inchangée, pilotée par la palette active). Aucune font d'icônes, aucun fichier externe. Taille = `62 %` de la cellule (≈ 11 px en ultra, ≈ 16 px en moyenne), donc lisible à 44 px comme à 30 px.

**Notes 1–3 étoiles** — un seul SVG contenant jusqu'à 3 étoiles côte à côte (les 3 dans le même `<svg>`) :
```js
const STAR = "M12 2l2.9 6.26 6.6.56-5 4.4 1.5 6.5L12 16.9 6 19.72l1.5-6.5-5-4.4 6.6-.56L12 2z";
const XS = [0.5, 7.8, 15.1];
function starSvg(note){ // note = 1, 2 ou 3 → rend 1, 2 ou 3 étoiles remplies
  let p = "";
  for (let i = 0; i < note; i++)
    p += `<path d="${STAR}" transform="translate(${XS[i]} 7) scale(0.42)"/>`;
  return `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">${p}</svg>`;
}
```

**`tl` → poing fermé sobre** (stroke, pas de remplissage, silhouette lisible à 16 px) :
```html
<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor"
  stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
  <path d="M7 13V8.2a1.6 1.6 0 0 1 3.2 0V6.6a1.6 1.6 0 0 1 3.2 0v1.6a1.6 1.6 0 0 1 3.2 0v1.4a1.6 1.6 0 0 1 3.2 0v4A5.5 5.5 0 0 1 15.9 20.5h-1.6A5.7 5.7 0 0 1 8.6 14.8"/>
  <path d="M7 14.2c1.6 0 3.2-.4 4.6-1.2"/></g></svg>
```
*(Silhouette : paume arrondie + 4 jointures + pouce en travers. Ajustement au pixel près autorisé tant que la lecture « poing » tient à 16 px.)*

**`tc` → main ouverte, paume vers le haut** — même grammaire, la main ouverte tournée paume vers le haut :
```html
<svg viewBox="0 0 24 24" aria-hidden="true"><g transform="rotate(90 12 12)" fill="none"
  stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
  <path d="M8 12V5.8a1.5 1.5 0 0 1 3 0V11M11 11V4.2a1.5 1.5 0 0 1 3 0V11M14 11V5.8a1.5 1.5 0 0 1 3 0V13
           M17 12l1.1-1.5a1.5 1.5 0 0 1 2.4 1.7L17.6 18A6.6 6.6 0 0 1 11.2 21h-.4A6.8 6.8 0 0 1 4 14.2V9.8a1.5 1.5 0 0 1 3 0V12"/></g></svg>
```

**Autres labels** (`nui`, `qui`, `j`…) : badge mono sous l'icône, inchangé (taille `max(7px, 0.32 × cellule)`, overflow hidden).

**Accessibilité** : la cellule garde `tabindex="0"` + `aria-label` complet, la note y reste lisible en texte :
`aria-label="mercredi 13 mai 2026, note 3 sur 3, Toast L, période « absent »"`. Les SVG sont `aria-hidden`.

**Légende mise à jour** :
```
[★] note 1   [★★] note 2   [★★★] note 3   [poing] Toast L   [main] Toast C
[autre] label texte   [▒] fond période   [▒★] superposé
```

---

## 2. Grille compacte — 3 densités

Nouveau segmenté **« Densité »** dans le header (à côté du switch thème) : 3 boutons avec glyphe de 3 petits carrés de taille croissante + `aria-label` (« Ultra compacte », « Compacte », « Moyenne »). **Défaut = Compacte**, persisté dans `localStorage` (`myprivatelife-density`).

| Densité | Cellule desktop | Cellule mobile (<640px) | Gap | Radius cellule | N° jour |
|---|---|---|---|---|---|
| Ultra compacte | 14px | 10px | 2px | **0** | non |
| **Compacte (défaut)** | 18px | 13px | 2px | **0** | non |
| Moyenne | 26px | 18px | 3px | 3px | non |

Implémentation : CSS vars sur le conteneur — `.grid[data-density="ultra"]{--cell:14px;--gap:2px;--radius:0}` (+ override mobile via media query). Le numéro de jour est supprimé dans les 3 versions (date toujours dans tooltip + aria-label). Les 12 rangées mensuelles restent en flux continu (`flex-wrap` uniquement en mobile étroit). Au desktop (≥1024 px) la rangée la plus longue (31 jours en « moyenne » ≈ 31×29 + étiquette ≈ 950 px) tient sans scroll horizontal ni vertical — look heatmap.

**Wireframe écran principal v2 (desktop, densité compacte)** :
```
┌──────────────────────────────────────────────────────────────────┐
│ myPrivateLife · 2026   [●● Indigo ▾]  Densité [▪ ▪▪ ▪▪▪]   [☀][◐][☾]   │
├──────────────────────────────────────────────────────────────────┤
│ STATS │ 102 événements │ ★12  ★★40  ★★★50 │ 13 périodes │ Mai +actif (12) │
├──────────────────────────────────────────────────────────────────┤
│ JANV. ▪▪★▪▪★★▪▪★▪▪▪★★▪▪★▪                                  │
│ FÉVR. ▪★▪▪★★▪▪★▪▪▪★▪★▪▪★★▪                                    │
│ ... 12 rangées, cellules carrées, wrap seulement en mobile       │
├──────────────────────────────────────────────────────────────────┤
│ LÉGENDE  [★][★★][★★★] [poing]Toast L [main]Toast C [x]label [▒]période│
└──────────────────────────────────────────────────────────────────┘
```
Cellule (zoom 18 px, compacte) : `┌──┐ │★ │ └──┘` — icône centrée, fond période = `--accent-b` à 18 % en couche sous l'icône (inchangé), superposition native.

**Mobile v2** : header sur 2 lignes (titre + contrôles), stats en 2×2, légende repliable ▾ (inchangé).

---

## 3. Bande de statistiques (sous le header)

Bande full-width entre header et grille. **HTML vide**, tout calculé en JS au chargement depuis `data.json` :
```js
const evs = Object.entries(DATA[year].events);
total = evs.length;
byNote = {1:0,2:0,3:0}; byMonth = Array(12).fill(0);
for (const [k, e] of evs){ byNote[e.note]++; byMonth[+k.slice(0,2)-1]++; }
topMonth = byMonth.indexOf(Math.max(...byMonth)); // ex. 4 → "mai"
```
Rendu dans `#stats [data-stat]` :
```
┌────────────────────────────────────────────────────────────┐
│ 102 événements │ ★ 12 · ★★ 40 · ★★★ 50 │ 13 périodes │ 🗓 mai, mois le plus actif (12) │
└────────────────────────────────────────────────────────────┘
```
- Les ★ sont les mêmes SVG inline (1/2/3 étoiles), colorés `--accent-a`.
- Mobile : wrap 2×2. État chargement : 4 blocs skeleton shimmer. Erreur/année vide : la bande affiche « — » (rien de codé en dur).

---

## 4. Multi-palettes (10 palettes)

**Custom dropdown** dans le header, à gauche du sélecteur de densité :
```
[●● Indigo ▾]   ← bouton : 2 pastilles d'aperçu (accent A + B du thème courant) + nom + chevron
┌──────────────────────┐
│ ✓ Indigo · Ambre  ●● │  ← option sélectionnée (check + aria-selected)
│   Émeraude · Corail ●●│
│   … 10 entrées, liste scrollable max 280 px │
└──────────────────────┘
```
- Rôles : `button[aria-haspopup="listbox"][aria-expanded]` + `ul[role="listbox]` / `li[role="option"][aria-selected]`. Clavier : ↑/↓ naviguent, Entrée sélectionne, Échap ferme, clic extérieur ferme, focus rendu au bouton à la fermeture.
- Application : `PALETTES` (constante dans `app.js`) → pose `--accent-a` et `--accent-b` sur `:root` selon palette + thème résolu (clair/sombre). Persisté : `localStorage["myprivatelife-palette"]`, défaut = palette 1 (couleurs v1, donc v1 inchangée par défaut). Le switch thème re-applique la palette active.

**Les 10 palettes** (A = événements, B = périodes ; `[clair, sombre]`, harmonies complémentaires/analogues) :

| # | Nom | Accent A (clair/sombre) | Accent B (clair/sombre) |
|---|---|---|---|
| 1 | Indigo · Ambre (défaut v1) | `#6366F1` / `#818CF8` | `#F59E0B` / `#FBBF24` |
| 2 | Émeraude · Corail | `#059669` / `#34D399` | `#F43F5E` / `#FB7185` |
| 3 | Océan · Sable | `#0284C7` / `#38BDF8` | `#CA8A04` / `#EAB308` |
| 4 | Violette · Pêche | `#7C3AED` / `#A78BFA` | `#EA580C` / `#FB923C` |
| 5 | Rose · Sauge | `#DB2777` / `#F472B6` | `#65A30D` / `#A3E635` |
| 6 | Teal · Orange brûlé | `#0D9488` / `#2DD4BF` | `#C2410C` / `#FB923C` |
| 7 | Ardoise · Cuivre | `#475569` / `#94A3B8` | `#B45309` / `#D97706` |
| 8 | Fuchsia · Citron | `#C026D3` / `#E879F9` | `#4D7C0F` / `#84CC16` |
| 9 | Brique · Turquoise | `#DC2626` / `#F87171` | `#0891B2` / `#22D3EE` |
| 10 | Graphite (mono) | `#334155` / `#94A3B8` | `#94A3B8` / `#E2E8F0` |

Neutres (fonds, textes) : inchangés, définis par le thème clair/sombre existant.

---

## 5. Charte v2 (deltas uniquement)
- **Couleurs** : neutres inchangés ; accents A/B = palette active (défaut = v1, tableau §4).
- **Typographie** : inchangée (system stack ; mono pour les badges de labels, taille selon densité §2).
- **Ton** : inchangé — sobre, lisible, zéro fioriture.

## 6. États (deltas)
- **Chargement** : skeleton v1 + 4 blocs shimmer dans la bande stats + rangées de cellules grises à la densité active.
- **Erreur** : bandeau + « Réessayer » (inchangé) ; stats = « — ».
- **Année vide** : message v1 inchangé ; stats = 0.
- **Dropdown palette** : états ouvert/fermé, hover, focus-visible, selected (décrits §4).
- **Tooltip** : contenu v1 + note rendue en mini-icônes ★ (`★★ note 2/3`).

## 7. Impact tests
Aucun test à modifier : pas de fichier ajouté/renommé, pas de classe renommée, `data.json` intact. `test_fichiers_statiques_coherents` reste vert tel quel.

## Décisions retenues (confirmées par l'humain)
1. `tl` = poing, `tc` = main ouverte paume vers le haut (les deux « TL » du brief lus comme tl/tc) ; autres labels = badge texte inchangé.
2. Densité par défaut = **Compacte**, persistée en `localStorage` comme la palette.
3. Les 3 densités sont accessibles via le segmenté du header, sans numéro de jour.
4. Palette par défaut = n°1 (v1) ; persistance `localStorage`, aperçu par pastilles dans le dropdown.

## ✅ PRÊT