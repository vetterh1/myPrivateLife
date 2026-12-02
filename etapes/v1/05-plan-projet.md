# Découpage des tâches — myPrivateLife (itération 1)

## 📁 Arborescence cible

```
/
├── index.html          # structure sémantique + états (skeleton / erreur / vide)
├── styles.css          # thèmes, grille, cellules, tooltip, responsive
├── app.js              # module ES : fetch, rendu, interactions
├── data.json           # seule source de vérité (2026 + futures années)
├── config.json         # déploiement + réglages (voir T1)
└── README.md           # procédure de déploiement / mise à jour < 5 min
```

---

## ✅ Liste des tâches

**T1 — Dépôt + `config.json` (fondation)**
- Quoi : initialiser le dépôt git, créer `config.json` avec toutes les décisions configurables : `deploy: { provider: "github-pages", repo, branch, basePath }`, `site: { title: "myPrivateLife", defaultYear: 2026 }`, éventuellement `theme` (couleurs d'accent) et `labelDisplay` (`tl` → « Toast L », `tc` → « Toast C »).
- Fichier : `config.json`, `.gitignore`.
- Dépend de : rien. **Démarre tout.**

**T2 — `data.json` depuis les données brutes 2026**
- Quoi : convertir les 12 mois + 13 périodes en JSON au format validé (clés `MM-DD`, `note` 1–3, `labels[]`, périodes `start`/`end`/`comment`). Règles de parsing : `29tl` → note 2 + `["tl"]` ; `13***` → note 3 ; `23TL` → casse normalisée ; `24j`, `21qui`, `20nui` → labels libres ; doublon même jour (`15` + `15tl`, `27` + `27tl`) → labels agrégés, note max.
- Fichier : `data.json`.
- Dépend de : rien (indépendant du code). **Peut tourner en parallèle de T1.**

**T3 — `index.html`**
- Quoi : page unique, header (titre depuis `config.json`, compteurs « X événements · Y périodes », switch thème ☀/◐/☾, sélecteur d'année), conteneur des 12 mois, légende fixe, états chargement (skeleton 12 rangées) / erreur (bandeau + « Réessayer ») / vide (année absente du JSON). Charge `styles.css` + `app.js` (type=module). Cible `?annee=2026`.
- Fichier : `index.html`.
- Dépend de : T1 (basePath / chemins relatifs).

**T4 — `styles.css`**
- Quoi : variables CSS pour les 2 thèmes (`data-theme="light|dark"`), grille 12 blocs-mois en rangées continues avec wrap, cellules 44×44, 2 couches natives (fond période accent B à 18 % + pastille accent A dont la taille dépend de la note · < ● < ◆), badges labels en `ui-monospace` 9–10 px, tooltip, responsive < 640 px, `prefers-reduced-motion`, contraste AA, focus visible.
- Fichier : `styles.css`.
- Dépend de : T3 (classes/structure HTML figées). **Parallélisable avec T5 une fois T3 fait.**

**T5 — `app.js`**
- Quoi : `fetch` de `config.json` puis `data.json` ; rendu de la carte (12 mois × jours réels, aucune cellule vide) ; tooltip hover/focus/tap mobile (3 s) avec date, note en étoiles, labels, commentaire de période ; switch thème 3 positions persisté en `localStorage` + `prefers-color-scheme` ; onglets d'années auto-générés depuis les clés du JSON + support `?annee=` ; états chargement/erreur/vide ; `aria-label` complet par cellule ; superposition période+événement gérée par les 2 couches.
- Fichier : `app.js`.
- Dépend de : T2 (format JSON) + T3 (cible DOM).

**T6 — Vérifications itération 1 (recette)**
- Quoi : checklist des critères de succès — 100 % des jours 2026 affichés, toutes les périodes en fond, tous les événements avec note/labels corrects, superpositions testées (15/10, 27/10), chargement < 2 s, `aria-label` présents, thème persisté, `?annee=2027` → état vide propre.
- Fichier : aucun (tests manuels sur preview locale `python -m http.server` ou équivalent).
- Dépend de : T2 + T4 + T5.

**T7 — `README.md` + déploiement GitHub Pages (configurable)**
- Quoi : documenter la procédure : activer Pages depuis `config.json` (`provider: "github-pages"`, `repo`, `branch`, `basePath` → serv물이 depuis la racine ou `/docs`), procédure de mise à jour < 5 min (éditer `data.json` → commit/push, ou upload du seul fichier), ajout d'une année 2027 = nouvelle clé dans le JSON, ajout d'un label = nouvelle entrée dans `data.json` (et `labelDisplay` si renommage).
- Fichier : `README.md`.
- Dépend de : T1–T6 terminés et validés.

---

## 🔀 Ordre d'exécution & parallélisme

```
T1 (config + dépôt) ──┬──► T2 (data.json) ──────────────┐
                      ├──► T3 (index.html) ─┬──► T4 (styles.css) ─┤
                      │                      └──► T5 (app.js) ─────┼──► T6 (recette) ──► T7 (README + Pages)
                      └──────────────────────────────────────────┘
```

- **Parallèle dès le départ** : T1 et T2 (indépendants).
- **Parallèle ensuite** : T4 et T5, dès T3 terminé.
- **Séquentiel** : T6 après T2+T4+T5 ; T7 en dernier (déploiement sur le code validé).
- **Chemin critique** : T1 → T3 → T5 → T6 → T7.

## ✅ PRÊT