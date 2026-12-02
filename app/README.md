# myPrivateLife — vue annuelle d'activités (itération 2)

Site 100 % statique (HTML + CSS + JS vanilla, aucun build, aucune base de données) :
`index.html`, `styles.css`, `app.js`, `data.json` (seule source de vérité — sortie exacte
de `parse_raw.py`, jamais modifié à la main), `config.json`.

## Lancer en local

    cd app
    python -m http.server 8000
    # ouvrir http://localhost:8000

## Tests

    pip install -r app/requirements.txt
    python -m pytest app/ -q

## Itération 2 (deltas au-dessus de la v1, tout le reste inchangé)

- **Icônes SVG inline** (aucune dépendance externe) : 1–3 étoiles pour les notes, poing
  pour `tl` (Toast L), main ouverte pour `tc` (Toast C) ; autres labels en pilule texte.
  La note reste en toutes lettres dans l'`aria-label` de chaque cellule.
- **3 densités de grille** : ultra compacte / compacte (défaut) / moyenne — cellules sans
  n° de jour, sans bords arrondis pour les deux premières ; persistées via
  `localStorage["myprivatelife-density"]`.
- **Bande de statistiques** sous le header : total événements, répartition des notes
  1/2/3, nombre de périodes, mois le plus actif — calculés en JS depuis `data.json`
  au chargement (rien de codé en dur dans le HTML).
- **10 palettes de couleurs** : dropdown accessible (`listbox`, ↑/↓/Entrée/Échap, clic
  extérieur) avec aperçu des deux accents ; persisté via `localStorage["myprivatelife-palette"]`.
  Palette n°1 = couleurs v1 (Indigo · Ambre), donc rendu par défaut inchangé.

## Branches git

- `v1` : état livré de l'itération 1 (42 tests verts).
- `v2` : les deltas ci-dessus.
