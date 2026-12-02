# myPrivateLife v2 — deltas UX/UI (par-dessus la v1)

**Périmètre** : uniquement les 4 deltas du brief. Tout le reste de la v1 (parcours 4 états, tooltip hover/focus/tap 3 s, switch thème ☀◐☾ persisté, sélecteur d'année, légende fixe, `data.json` intact, site 100 % statique, aucun build) est **inchangé**. Aucun fichier ni classe CSS renommé → **les 42 tests restent verts sans modification**. Git : tag/branche `v1` sur l'état livré, puis branche `v2` pour ces deltas.

## 1. Parcours utilisateur (écran par écran)

Un seul écran SPA, 4 états (structure v1 inchangée), 2 contrôles nouveaux sur l'écran principal :

| # | Écran / état | Delta v2 |
|---|---|---|
| 1 | **Chargement** | skeleton v1 + 4 blocs shimmer dans la bande stats + rangées de cellules grises à la densité active |
| 2 | **Vue annuelle 2026** (principal) | + bande stats sous le header ; header = dropdown palette + segmenté densité + switch thème ; cellules = icônes SVG, **sans n° de jour** |
| 3 | **Erreur** (`data.json` illisible) | bandeau + « Réessayer » (inchangé) ; stats = « — » |
| 4 | **Année vide** (ex. 2027) | message v1 inchangé ; stats à 0 |

Interactions nouvelles : **dropdown palette** (bouton `aria-haspopup="listbox"`, ↑/↓/Entrée/Échap, clic extérieur ferme, focus rendu au bouton, persistance `localStorage["myprivatelife-palette"]`) et **segmenté densité** (3 options, `aria-label` explicites, persistance `localStorage["myprivatelife-density"]`, défaut **compacte**).

## 2. Wireframes texte

### Écran principal desktop v2 (densité compacte, conteneur max 1080 px)

```
┌───────────────────────────────────────────────────────────────────────┐
│ myPrivateLife · 2026   [●● Indigo·Ambre ▾]   Densité [▪][▪▪][▪▪▪]   [☀][◐][☾] │
├───────────────────────────────────────────────────────────────────────┤
│ STATS  102 événements │ ★ 12 · ★★ 40 · ★★★ 50 │ 13 périodes │ 🗓 mai (12)│
├───────────────────────────────────────────────────────────────────────┤
│ JANV.  ▪▪★▪▪★★▪▪★▪▪★★▪                                            │
│ FÉVR.  ▪★▪▪★★▪▪★▪▪▪★▪★▪▪★★▪                                          │
│  … 12 rangées, cellules carrées, wrap UNIQUEMENT en mobile < 640 px   │
├───────────────────────────────────────────────────────────────────────┤
│ LÉGENDE [★][★★][★★★] [✊]Toast L [✋]Toast C [x]label [▒]période [▒★]   │
└───────────────────────────────────────────────────────────────────────┘
```

### Cellule (zoom) selon densité — le n° de jour est supprimé partout

| densité | cellule desktop | mobile | gap | radius | icône (68 % cellule) |
|---|---|---|---|---|---|
| Ultra compacte | 14 px | 10 px | 2 px | **0** | 9,5 px |
| **Compacte (défaut)** | 18 px | 13 px | 2 px | **0** | 12 px |
| Moyenne | 26 px | 18 px | 3 px | 3 px | 18 px |

```
ultra / compacte (radius 0)      moyenne (radius 3px)
┌──┐ ┌──┐                        ┌────┐
│★ │ │▒★│  ← ★ = accent A,        │ ★  │
└──┘ └──┘    ▒ = accent B à 18 %  └────┘
             en couche interne (box-shadow inset)
```
Règles de rendu : événement = icônes étoiles (1–3 dans le même SVG) centrées ; `tl`/`tc` = icône en **badge coin bas-droit** (46 % de la cellule, fond page, liseré) ; autre label = pilule mono en bas de cellule (méthode v1 inchangée) ; période + événement = deux couches natives. **Taille max d'une rangée** : 31 j × 26 + 30 × 3 + étiquette ≈ **948 px** → tient dans 1080 px sans scroll horizontal ; 12 rangées ≈ 390 px → **pas de scroll vertical non plus en desktop 1024×768**. Look heatmap.

### Tooltip v2 (structure v1, note en mini-icônes)

```
┌──────────────────────────────┐
│ Jeu 15 octobre 2026          │
│ ★★  note 2/3                 │
│ ✊ Toast L · nui              │
│ ▒▒  période : « absent »     │
└──────────────────────────────┘
```

### Dropdown palette (ouvert) — aperçu des couleurs dans chaque option

```
[●● Indigo · Ambre ▾]   ← 2 pastilles A+B du thème courant + nom + chevron
┌────────────────────────┐
│ ✓ Indigo · Ambre   ●●  │  ← aria-selected="true"
│   Émeraude · Corail ●● │
│   … 10 options, liste scrollable (max 280 px) │
└────────────────────────┘
```

### Mobile v2 (< 640 px)

Header sur 2 lignes (titre + ☀◐☾ / palette + densité), stats en 2×2, légende repliable ▾, cellules selon la table ci-dessus avec wrap autorisé.

## 3. Charte v2

**Couleurs** — neutres v1 inchangés ; accents A/B pilotés par la palette active (défaut = n°1 = couleurs v1) :

| Rôle | Clair | Sombre |
|---|---|---|
| Accent A — événements, icônes | `#6366F1` | `#818CF8` |
| Accent B — périodes (fond cellule à 18 %) | `#F59E0B` | `#FBBF24` |
| Fond page | `#FFFFFF` | `#0F172A` |
| Texte / cellule vide | `#0F172A` / `#EEF2F7` | `#E2E8F0` / `#1E293B` |

**10 palettes** (A clair/sombre · B clair/sombre) : 1 Indigo·Ambre `#6366F1/#818CF8 · #F59E0B/#FBBF24` (défaut) · 2 Émeraude·Corail `059669/34D399 · F43F5E/FB7185` · 3 Océan·Sable `0284C7/38BDF8 · CA8A04/EAB308` · 4 Violette·Pêche `7C3AED/A78BFA · EA580C/FB923C` · 5 Rose·Sauge `DB2777/F472B6 · 65A30D/A3E635` · 6 Teal·Orange brûlé `0D9488/2DD4BF · C2410C/FB923C` · 7 Ardoise·Cuivre `475569/94A3B8 · B45309/D97706` · 8 Fuchsia·Citron `C026D3/E879F9 · 4D7C0F/84CC16` · 9 Brique·Turquoise `DC2626/F87171 · 0891B2/22D3EE` · 10 Graphite `334155/94A3B8 · 94A3B8/E2E8F0`.

**Typographie** : inchangée — system stack ; `ui-monospace` pour les badges de label. **Ton** : sobre, lisible, zéro fioriture.

## 4. États d'erreur et de chargement

- **Chargement** : skeleton v1 + 4 blocs shimmer dans la bande stats + cellules grises à la densité active.
- **Erreur** : bandeau + « Réessayer » (inchangé) ; stats = « — ».
- **Année vide** : message v1 ; stats = 0.
- **Dropdown palette** : ouvert/fermé, hover, focus-visible, selected (✓), navigation ↑/↓, Entrée, Échap, clic extérieur.
- **Tooltip mobile** : overlay temporaire 3 s (inchangé).

## 5. Notes d'implémentation (pour le dev)

- **Icônes** : SVG inline injectés en JS, `fill`/`stroke = currentColor` → `var(--accent-a)`, `aria-hidden="true"` ; un seul `<svg viewBox="0 0 24 24">` pour les 3 étoiles. La cellule garde `tabindex="0"` + `aria-label` complet avec la note en toutes lettres : *« jeudi 15 octobre 2026, note 2 sur 3, Toast L, période « absent » »*.
  ```js
  const STAR = "M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21 12 17.27z";
  const TR = {1:["translate(1.2 1.65) scale(0.9)"],2:["translate(-0.06 6.48) scale(0.48)","translate(12.54 6.48) scale(0.48)"],3:["translate(0.22 8.09) scale(0.34)","translate(7.92 8.09) scale(0.34)","translate(15.62 8.09) scale(0.34)"]};
  const starSvg = n => `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">${TR[n].map(t=>`<path d="${STAR}" transform="${t}"/>`).join("")}</svg>`;
  // FIST (tl) et HAND (tc) : symboles i-tl / i-tc du fichier d'aperçu ci-dessous, copiés en template strings
  ```
- **Densités** : `data-density="ultra|compact|medium"` sur la grille + CSS vars `--cell/--gap/--rad` (table §2), override mobile en media query, persistance `myprivatelife-density`.
- **Stats** : calculées au chargement depuis `data.json` (total, répartition notes 1/2/3, nb périodes, mois le plus actif — ex-aequo : premier mois) ; **rien de codé en dur dans le HTML**.
- **Palettes** : `PALETTES[10]` en constante ; pose `--accent-a/--accent-b` sur `:root` selon palette + thème résolu ; persistance `myprivatelife-palette` ; le switch thème réapplique la palette active.
- **Tests** : aucun à modifier (`test_fichiers_statiques_coherents` reste vert : mêmes fichiers, `styles.css`/`app.js`/`data.json`/`config.json` toujours référencés).

## 6. Aperçu visuel à valider (taille réelle)

```html title="etapes/v2/00-apercu-design.html"
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>myPrivateLife v2 — aperçu design des deltas</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:#f1f5f9;color:#0f172a;padding:24px 16px 48px}
.light{--bg:#fff;--panel:#f8fafc;--fg:#0f172a;--muted:#64748b;--border:#e2e8f0;--accent-a:#6366F1;--accent-b:#F59E0B;--period:rgba(245,158,11,.18);--cell:#eef2f7}
.dark{--bg:#0f172a;--panel:#1e293b;--fg:#e2e8f0;--muted:#94a3b8;--border:#334155;--accent-a:#818CF8;--accent-b:#FBBF24;--period:rgba(251,191,36,.16);--cell:#243147}
h1{font-size:20px}.sub{color:#64748b;font-size:12px;margin:4px 0 0}
h2{font-size:15px;margin:30px 0 4px;padding-bottom:4px;border-bottom:2px solid #cbd5e1}
.wrap{max-width:1060px;margin:0 auto}
.box{background:var(--bg);color:var(--fg);border:1px solid var(--border);border-radius:10px;padding:14px;margin-top:8px}
.tagname{font-size:11px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px}
.icrow{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end}
figure{display:flex;flex-direction:column;align-items:center;gap:3px;font-size:10px;color:var(--muted)}
.tile{width:58px;height:58px;display:flex;align-items:center;justify-content:center;background:var(--panel);border:1px solid var(--border);border-radius:8px}
.tile.s30{width:44px;height:44px}
.tile svg{display:block;fill:currentColor;color:var(--accent-a)}
.gdemo{--cell:18px;--gap:2px;--rad:0px}
.gdemo.ultra{--cell:14px}
.gdemo.medium{--cell:26px;--gap:3px;--rad:3px}
.mrow{display:flex;align-items:flex-start;gap:8px;margin:8px 0}
.mrow .m{width:56px;flex:none;font-size:10px;font-weight:700;letter-spacing:.08em;color:var(--muted);padding-top:calc(var(--cell)/2 - 5px)}
.cells{display:flex;flex-wrap:wrap;gap:var(--gap)}
.c{width:var(--cell);height:var(--cell);border-radius:var(--rad);background:var(--cell);position:relative;display:flex;align-items:center;justify-content:center;color:var(--accent-a)}
.c.p{box-shadow:inset 0 0 0 99px var(--period)}
.c .main{width:68%;height:68%;fill:currentColor}
.c .tag{position:absolute;right:-3px;bottom:-3px;width:48%;height:48%;background:var(--bg);border:1px solid var(--border);border-radius:3px;display:flex;align-items:center;justify-content:center}
.c .tag svg{width:82%;height:82%;fill:currentColor}
.c .lb{position:absolute;left:-1px;right:-1px;bottom:-1px;font:700 7px/1.2 ui-monospace,Menlo,monospace;font-style:normal;text-align:center;color:var(--fg);background:var(--bg);border-radius:2px;overflow:hidden;white-space:nowrap}
.stats{display:flex;flex-wrap:wrap;gap:8px 26px;align-items:center}
.stats .it{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted)}
.stats b{font-size:17px;color:var(--fg)}
.stats svg{width:15px;height:15px;fill:var(--accent-a);color:var(--accent-a)}
.pals{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin-top:8px}
.pal{background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:9px;color:#0f172a}
.pal .nm{font-size:12px;font-weight:700;display:flex;justify-content:space-between;align-items:center}
.pal .nm .ck{color:#6366F1}
.swrow{display:flex;align-items:center;gap:6px;margin-top:5px;padding:4px 7px;border-radius:6px;font-size:10px}
.swrow.l{background:#fff;color:#0f172a;border:1px solid #e2e8f0}
.swrow.d{background:#0f172a;color:#e2e8f0}
.sw{width:15px;height:15px;border-radius:50%;flex:none;box-shadow:inset 0 0 0 1px rgba(0,0,0,.15)}
.hdr{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.brand{font-weight:800;letter-spacing:.05em}.yr{color:var(--muted);font-size:13px}
.btn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--border);background:var(--panel);color:var(--fg);border-radius:8px;padding:5px 10px;font-size:12px}
.seg{display:inline-flex;border:1px solid var(--border);border-radius:8px;overflow:hidden}
.seg span{padding:5px 9px;font-size:12px;color:var(--muted)}
.seg span.on{background:var(--accent-a);color:#fff}
.dd{width:260px;border:1px solid var(--border);border-radius:0 0 10px 10px;background:var(--bg);max-height:190px;overflow:auto;margin-top:2px}
.opt{display:flex;align-items:center;gap:8px;padding:6px 10px;font-size:12px;color:var(--fg)}
.opt.sel{background:var(--panel);font-weight:700}
.opt .ck{width:14px;color:var(--accent-a);font-weight:800}
.opt .nm2{flex:1}
.legend{display:flex;gap:16px;flex-wrap:wrap;align-items:center;font-size:11px;margin-top:12px}
.legend svg{width:14px;height:14px;fill:var(--accent-a);color:var(--accent-a);vertical-align:-2px}
.pchip{display:inline-block;width:12px;height:12px;background:var(--period);box-shadow:inset 0 0 0 1px var(--accent-b);border-radius:2px;vertical-align:-2px}
.tip{display:inline-block;background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:8px 12px;font-size:12px;margin-top:12px;box-shadow:0 4px 14px rgba(0,0,0,.12)}
.tip svg{width:13px;height:13px;fill:var(--accent-a);color:var(--accent-a);vertical-align:-2px}
.tip .pchip{width:18px;height:9px;vertical-align:-1px}
</style>
</head>
<body class="light">
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <path id="star" d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21 12 17.27z"/>
    <symbol id="i-n1" viewBox="0 0 24 24"><use href="#star" transform="translate(1.2 1.65) scale(0.9)"/></symbol>
    <symbol id="i-n2" viewBox="0 0 24 24"><use href="#star" transform="translate(-0.06 6.48) scale(0.48)"/><use href="#star" transform="translate(12.54 6.48) scale(0.48)"/></symbol>
    <symbol id="i-n3" viewBox="0 0 24 24"><use href="#star" transform="translate(0.22 8.09) scale(0.34)"/><use href="#star" transform="translate(7.92 8.09) scale(0.34)"/><use href="#star" transform="translate(15.62 8.09) scale(0.34)"/></symbol>
    <symbol id="i-tl" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 17v-6.5a1.75 2.6 0 0 1 3.5 0 1.75 2.6 0 0 1 3.5 0 1.75 2.6 0 0 1 3.5 0 1.75 2.6 0 0 1 3.5 0V17a3.2 3.2 0 0 1-3.2 3.2H8.2A3.2 3.2 0 0 1 5 17Z"/><path d="M5 13.6c2 .9 4.1.9 6.1 0"/></g></symbol>
    <symbol id="i-tc" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" transform="translate(12 11.5) scale(0.85) translate(-12 -12)"><path d="M18 11V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2"/><path d="M14 10V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v2"/><path d="M10 10.5V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></g><path d="M5.5 22.8c2.2-1 4.3-1 6.5 0 2.2 1 4.3 1 6.5 0" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity=".55"/></symbol>
  </defs>
</svg>

<div class="wrap">
<h1>myPrivateLife v2 — aperçu des deltas (taille réelle)</h1>
<p class="sub">Fichier statique autonome (aucun JS, aucune dépendance). Palette par défaut n°1 « Indigo · Ambre » = couleurs v1.</p>

<h2>1 · Icônes SVG inline — 44 px et 30 px, thème clair et sombre</h2>
<div class="box light">
  <div class="tagname">Thème clair</div>
  <div class="icrow">
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-n1"/></svg></div><figcaption>★ 1 — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-n2"/></svg></div><figcaption>★★ 2 — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-n3"/></svg></div><figcaption>★★★ 3 — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-tl"/></svg></div><figcaption>✊ Toast L — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-tc"/></svg></div><figcaption>✋ Toast C — 44px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-n1"/></svg></div><figcaption>★ 1 — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-n2"/></svg></div><figcaption>★★ 2 — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-n3"/></svg></div><figcaption>★★★ 3 — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-tl"/></svg></div><figcaption>✊ Toast L — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-tc"/></svg></div><figcaption>✋ Toast C — 30px</figcaption></figure>
  </div>
</div>
<div class="box dark">
  <div class="tagname">Thème sombre</div>
  <div class="icrow">
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-n1"/></svg></div><figcaption>★ 1 — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-n2"/></svg></div><figcaption>★★ 2 — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-n3"/></svg></div><figcaption>★★★ 3 — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-tl"/></svg></div><figcaption>✊ Toast L — 44px</figcaption></figure>
    <figure><div class="tile"><svg width="44" height="44"><use href="#i-tc"/></svg></div><figcaption>✋ Toast C — 44px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-n1"/></svg></div><figcaption>★ 1 — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-n2"/></svg></div><figcaption>★★ 2 — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-n3"/></svg></div><figcaption>★★★ 3 — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-tl"/></svg></div><figcaption>✊ Toast L — 30px</figcaption></figure>
    <figure><div class="tile s30"><svg width="30" height="30"><use href="#i-tc"/></svg></div><figcaption>✋ Toast C — 30px</figcaption></figure>
  </div>
</div>

<h2>2 · Grille — les 3 densités (extrait d'octobre 2026, cellules illustratives)</h2>
<div class="box light gdemo ultra">
  <div class="tagname">Ultra compacte — cellule 14px, gap 2px, radius 0</div>
  <div class="mrow"><span class="m">OCT.</span><div class="cells">
    <b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n3"/></svg><i class="lb">nui</i></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c p"></b><b class="c p"></b><b class="c p"></b><b class="c p"><svg class="main"><use href="#i-n2"/></svg><span class="tag"><svg><use href="#i-tl"/></svg></span></b><b class="c p"></b><b class="c p"></b><b class="c p"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n2"/></svg><i class="lb">nui</i></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n1"/></svg><span class="tag"><svg><use href="#i-tl"/></svg></span></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b>
  </div></div>
</div>
<div class="box light gdemo compact">
  <div class="tagname">Compacte (défaut) — cellule 18px, gap 2px, radius 0</div>
  <div class="mrow"><span class="m">OCT.</span><div class="cells">
    <b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n3"/></svg><i class="lb">nui</i></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c p"></b><b class="c p"></b><b class="c p"></b><b class="c p"><svg class="main"><use href="#i-n2"/></svg><span class="tag"><svg><use href="#i-tl"/></svg></span></b><b class="c p"></b><b class="c p"></b><b class="c p"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n2"/></svg><i class="lb">nui</i></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n1"/></svg><span class="tag"><svg><use href="#i-tl"/></svg></span></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b>
  </div></div>
</div>
<div class="box light gdemo medium">
  <div class="tagname">Moyenne — cellule 26px, gap 3px, radius 3px</div>
  <div class="mrow"><span class="m">OCT.</span><div class="cells">
    <b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n3"/></svg><i class="lb">nui</i></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c p"></b><b class="c p"></b><b class="c p"></b><b class="c p"><svg class="main"><use href="#i-n2"/></svg><span class="tag"><svg><use href="#i-tl"/></svg></span></b><b class="c p"></b><b class="c p"></b><b class="c p"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n2"/></svg><i class="lb">nui</i></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"><svg class="main"><use href="#i-n1"/></svg><span class="tag"><svg><use href="#i-tl"/></svg></span></b><b class="c"></b><b class="c"></b><b class="c"></b><b class="c"></b>
  </div></div>
</div>

<h2>3 · Bande de statistiques (maquette — calculée en JS depuis data.json au chargement)</h2>
<div class="box light">
  <div class="tagname">Maquette : 102 événements et 13 périodes sont les vrais totaux 2026 ; la répartition et le mois actif sont illustratifs</div>
  <div class="stats">
    <span class="it"><b>102</b> événements</span>
    <span class="it"><svg><use href="#i-n1"/></svg> 12</span>
    <span class="it"><svg><use href="#i-n2"/></svg> 40</span>
    <span class="it"><svg><use href="#i-n3"/></svg> 50</span>
    <span class="it"><b>13</b> périodes</span>
    <span class="it">mois le plus actif : <b>mai</b>&nbsp;(12)</span>
  </div>
</div>

<h2>4 · Les 10 palettes — swatches nommés, aperçu clair / sombre</h2>
<div class="pals">
  <div class="pal"><div class="nm">1 · Indigo · Ambre <span class="ck">✓</span></div><div class="swrow l"><span class="sw" style="background:#6366F1"></span><span class="sw" style="background:#F59E0B"></span> clair</div><div class="swrow d"><span class="sw" style="background:#818CF8"></span><span class="sw" style="background:#FBBF24"></span> sombre</div></div>
  <div class="pal"><div class="nm">2 · Émeraude · Corail</div><div class="swrow l"><span class="sw" style="background:#059669"></span><span class="sw" style="background:#F43F5E"></span> clair</div><div class="swrow d"><span class="sw" style="background:#34D399"></span><span class="sw" style="background:#FB7185"></span> sombre</div></div>
  <div class="pal"><div class="nm">3 · Océan · Sable</div><div class="swrow l"><span class="sw" style="background:#0284C7"></span><span class="sw" style="background:#CA8A04"></span> clair</div><div class="swrow d"><span class="sw" style="background:#38BDF8"></span><span class="sw" style="background:#EAB308"></span> sombre</div></div>
  <div class="pal"><div class="nm">4 · Violette · Pêche</div><div class="swrow l"><span class="sw" style="background:#7C3AED"></span><span class="sw" style="background:#EA580C"></span> clair</div><div class="swrow d"><span class="sw" style="background:#A78BFA"></span><span class="sw" style="background:#FB923C"></span> sombre</div></div>
  <div class="pal"><div class="nm">5 · Rose · Sauge</div><div class="swrow l"><span class="sw" style="background:#DB2777"></span><span class="sw" style="background:#65A30D"></span> clair</div><div class="swrow d"><span class="sw" style="background:#F472B6"></span><span class="sw" style="background:#A3E635"></span> sombre</div></div>
  <div class="pal"><div class="nm">6 · Teal · Orange brûlé</div><div class="swrow l"><span class="sw" style="background:#0D9488"></span><span class="sw" style="background:#C2410C"></span> clair</div><div class="swrow d"><span class="sw" style="background:#2DD4BF"></span><span class="sw" style="background:#FB923C"></span> sombre</div></div>
  <div class="pal"><div class="nm">7 · Ardoise · Cuivre</div><div class="swrow l"><span class="sw" style="background:#475569"></span><span class="sw" style="background:#B45309"></span> clair</div><div class="swrow d"><span class="sw" style="background:#94A3B8"></span><span class="sw" style="background:#D97706"></span> sombre</div></div>
  <div class="pal"><div class="nm">8 · Fuchsia · Citron</div><div class="swrow l"><span class="sw" style="background:#C026D3"></span><span class="sw" style="background:#4D7C0F"></span> clair</div><div class="swrow d"><span class="sw" style="background:#E879F9"></span><span class="sw" style="background:#84CC16"></span> sombre</div></div>
  <div class="pal"><div class="nm">9 · Brique · Turquoise</div><div class="swrow l"><span class="sw" style="background:#DC2626"></span><span class="sw" style="background:#0891B2"></span> clair</div><div class="swrow d"><span class="sw" style="background:#F87171"></span><span class="sw" style="background:#22D3EE"></span> sombre</div></div>
  <div class="pal"><div class="nm">10 · Graphite (mono)</div><div class="swrow l"><span class="sw" style="background:#334155"></span><span class="sw" style="background:#94A3B8"></span> clair</div><div class="swrow d"><span class="sw" style="background:#94A3B8"></span><span class="sw" style="background:#E2E8F0"></span> sombre</div></div>
</div>

<h2>5 · Header v2, dropdown ouvert, légende et tooltip (maquette)</h2>
<div class="box light">
  <div class="tagname">Header + contrôles</div>
  <div class="hdr">
    <span class="brand">myPrivateLife</span><span class="yr">· 2026</span>
    <span class="btn"><span class="sw" style="background:#6366F1"></span><span class="sw" style="background:#F59E0B"></span> Indigo · Ambre ▾</span>
    <span class="seg"><span title="ultra">▪</span><span class="on" title="compacte">▪▪</span><span title="moyenne">▪▪▪</span></span>
    <span class="seg"><span>☀</span><span class="on">◐</span><span>☾</span></span>
  </div>
  <div class="dd">
    <div class="opt sel"><span class="ck">✓</span><span class="nm2">Indigo · Ambre</span><span class="sw" style="background:#6366F1"></span><span class="sw" style="background:#F59E0B"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Émeraude · Corail</span><span class="sw" style="background:#059669"></span><span class="sw" style="background:#F43F5E"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Océan · Sable</span><span class="sw" style="background:#0284C7"></span><span class="sw" style="background:#CA8A04"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Violette · Pêche</span><span class="sw" style="background:#7C3AED"></span><span class="sw" style="background:#EA580C"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Rose · Sauge</span><span class="sw" style="background:#DB2777"></span><span class="sw" style="background:#65A30D"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Teal · Orange brûlé</span><span class="sw" style="background:#0D9488"></span><span class="sw" style="background:#C2410C"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Ardoise · Cuivre</span><span class="sw" style="background:#475569"></span><span class="sw" style="background:#B45309"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Fuchsia · Citron</span><span class="sw" style="background:#C026D3"></span><span class="sw" style="background:#4D7C0F"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Brique · Turquoise</span><span class="sw" style="background:#DC2626"></span><span class="sw" style="background:#0891B2"></span></div>
    <div class="opt"><span class="ck"></span><span class="nm2">Graphite</span><span class="sw" style="background:#334155"></span><span class="sw" style="background:#94A3B8"></span></div>
  </div>
  <div class="legend">
    <span><svg><use href="#i-n1"/></svg> note 1</span>
    <span><svg><use href="#i-n2"/></svg> note 2</span>
    <span><svg><use href="#i-n3"/></svg> note 3</span>
    <span><svg><use href="#i-tl"/></svg> Toast L</span>
    <span><svg><use href="#i-tc"/></svg> Toast C</span>
    <span>[x] autre label (texte)</span>
    <span><span class="pchip"></span> fond période</span>
  </div>
  <div class="tip">
    Jeu 15 octobre 2026<br>
    <svg><use href="#i-n2"/></svg> note 2/3 &nbsp; <svg><use href="#i-tl"/></svg> Toast L<br>
    <span class="pchip"></span> période : « absent »
  </div>
</div>
</div>
</body>
</html>
```

**Décisions actées** (reprises de la proposition validée) : `tl` = poing, `tc` = main ouverte paume vers le haut (les deux « TL » du brief), autres labels = badge texte ; densité par défaut = compacte, persistée ; 3 densités sans n° de jour ; palette par défaut = n°1 (v1), persistée dans `localStorage`.

## ✅ PRÊT