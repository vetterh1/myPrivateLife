# UX/UI — Vue annuelle 2026 (itération 1)

## 1. Parcours utilisateur

**Un seul écran (SPA statique), 4 états :**

| # | Écran / état | Description |
|---|---|---|
| 1 | **Chargement** | Skeleton de la vue, affiché pendant le `fetch('data.json')` |
| 2 | **Vue annuelle 2026** (écran principal) | Header + 12 rangées continues de jours + légende fixe |
| 3 | **État erreur** | Si `data.json` illisible : bandeau + bouton « Réessayer » |
| 4 | **État vide** | Année présente dans l'URL mais absente du JSON (ex. 2027) |

**Interactions sur l'écran principal :**
- Survol / focus clavier d'une cellule → **tooltip** (date, note en étoiles, labels, commentaire de période)
- Tap mobile → tooltip en overlay temporaire (3 s)
- **Switch thème 3 positions** : ☀ Jour · ◐ Système · ☾ Nuit (persisté en `localStorage`, « Système » suit `prefers-color-scheme`)
- Sélecteur d'année (2026 actif ; les années futures du JSON génèrent automatiquement un onglet)

---

## 2. Wireframes texte

### Écran principal (desktop)

```
┌────────────────────────────────────────────────────────────────────┐
│  myPrivateLife  ·  2026                    68 événements · 13 périodes    │
│                                        ┌──────┬────────┬─────┐     │
│                                        │☀ Jour│◐ Syst.│☾ Nuit│     │
│                                        └──────┴────────┴─────┘     │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  JANV.  [ ][ ][ ][●][ ][ ][ ][●][ ][ ][ ][●][ ][●][ ][ ][ ][●][ ]  │
│  ↩      [ ][●][ ][ ][ ][ ][ ][●][ ][●][ ][Tl][ ][ ][ ][ ][ ][ ]   │
│                                                                    │
│  FÉVR.  [ ][ ][●][ ][ ][ ][●][ ][●][ ][ ][ ][ ][●][ ][ ][●][ ][ ]  │
│  ↩      [●][ ][ ][●][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][Tl][ ] │
│  ...                                                               │
│  DÉC.   (idem — 31 cellules max, rangée continue avec retour)      │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤
│  LÉGENDE   [ ] jour vide   (·) note *   (●) **   (◆) ***           │
│            [▒] fond période   [▒●] superposé   [Tl] label          │
└────────────────────────────────────────────────────────────────────┘
```

### Cellule (zoom — 44×44px)

```
 jour vide        événement **        période seule       superposé
┌──────┐        ┌──────┐            ┌──────┐            ┌──────┐
│ 7    │        │ 4    │            │ 3    │            │ 15   │
│      │        │ (●)  │            │▒▒▒▒▒▒│            │▒(●)▒▒│
│      │        │      │            │      │            │ Toast│
└──────┘        └──────┘            └──────┘            └──────┘
                                     ↑ fond = accent B à 18 %
```

Règles de rendu : pastille = accent A, **taille selon la note** (· < ● < ◆, `**` par défaut) ; le label se lit en badge mono sous la pastille (`tl` → **« Toast L »**, `tc` → **« Toast C »**, tout autre label affiché tel quel : `nui`, `qui`, `j`…) ; période et événement le même jour = deux couches natives, aucun défaut.

### Tooltip (hover / focus / tap)

```
┌──────────────────────────────┐
│ Jeu 13 mai 2026              │
│ ◆◆◆  note 3/3                │
│ Toast L · nui                │
│ ▒▒  période : « absent »     │
└──────────────────────────────┘
```

### Mobile (< 640 px)

```
┌────────────────────────┐
│ myPrivateLife · 2026    [☀◐☾]│
├────────────────────────┤
│ JANV. [ ][ ][●][ ][ ]  │   ← rangée continue,
│ ↩     [●][ ][ ][Tl][ ] │     wrap automatique
│ FÉVR. ...              │
├────────────────────────┤
│ LÉGENDE (repliable ▾)  │
└────────────────────────┘
```

---

## 3. Charte

**2 couleurs d'accent (décision humain) + neutres :**

| Rôle | Clair | Sombre |
|---|---|---|
| Accent A — événements | `#6366F1` | `#818CF8` |
| Accent B — périodes | `#F59E0B` (fond cellule à 18 %) | `#FBBF24` (à 18 %) |
| Fond page | `#FAFAF9` | `#131518` |
| Texte / cellule vide | `#1C1917` / `#EFEDEA` | `#E7E5E4` / `#1D2025` |

- **Typographie** : `Inter`, `system-ui` en fallback. Titres 600 ; labels en `ui-monospace`, 9–10 px, uppercase, letter-spacing (badges « Toast L »).
- **Ton** : sobre et chaleureux, « journal visuel » — microcopy minimaliste (« 68 événements · 13 périodes »), aucun emoji dans l'UI.
- **Thème** : switch segmenté 3 positions, persistance `localStorage`, `data-theme="system|light|dark"`, transitions douces (désactivées si `prefers-reduced-motion`).

**Impact sur `data.json`** (labels affichés sans dev) :
```json
"2026": {
  "labelDisplay": { "tl": "Toast L", "tc": "Toast C" },
  "events":  { "05-13": { "note": 3, "labels": [] }, "05-17": { "note": 2, "labels": ["tl"] } },
  "periods": [ { "start": "2026-05-17", "end": "2026-05-28", "comment": "absent" } ]
}
```
Règles de parsing : `29tl` → note 2 + `tl` ; `13***` → note 3 ; casse normalisée (`23TL` → `tl`) ; doublon le même jour (`15` + `15tl`) → labels agrégés, note max.

---

## 4. États d'erreur et de chargement

```
CHARGEANT                      ERREUR (fetch/JSON KO)              VIDE (année sans données)
┌──────────────────┐           ┌──────────────────────────┐     ┌──────────────────┐
│ 2026 …      ⟳    │           │ ⚠ data.json introuvable │     │  2027            │
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓   │           │ Le fichier doit être     │     │                  │
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓   │           │ publié avec le site.     │     │ Aucune donnée    │
│ (12 rangées      │           │ [ Réessayer ]            │     │ pour l'instant.  │
│  skeleton)       │           │ ▸ détail technique       │     │                  │
└──────────────────┘           └──────────────────────────┘     └──────────────────┘
```

- **Superposition période + événement** : gérée nativement (fond + pastille + label), testée sur le 15/10 et 27/10.
- **Accessibilité** : chaque cellule a un `aria-label` complet (« 13 mai 2026, note 3, Toast L, période absent »), focus visible, contraste AA, tooltip au focus clavier.
- **Multi-années** : `?annee=2026` supporté ; onglet auto-généré par clé du JSON.

## ✅ PRÊT