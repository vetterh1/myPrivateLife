# myPrivateLife

Projet "usine" (dark factory) : un orchestrateur Python local enchaîne des agents
Mistral, du brief client jusqu'au déploiement, avec gates humaines à chaque étape.
L'app produite est **myPrivateLife** (alias *mavieprivee*) : une vue annuelle
d'activités personnelles, site 100 % statique publié sur GitHub Pages
(myprivatelife.eu · mavieprivee.fr).

## Structure

- `usine/run.py` — orchestrateur : chaîne d'agents (business → technique → UX →
  chef de projet → développeur → boucle testeur/dev → devops), gates humaines,
  reprise `--reprendre`, quota de tentatives, sonde de liaison API.
- `usine/ouvriers.py` — les 7 agents et leurs instructions.
- `briefs/brief.txt`, `briefs/brief-v2.txt` — les briefs des itérations v1 et v2.
- `etapes/` — l'audit complet : un fichier par étape validée, y compris les
  rapports de tests et corrections de chaque tentative.
- `app/` — le site livré : `index.html`, `styles.css`, `app.js`, `data.json`
  (source de vérité, sortie exacte de `parse_raw.py`), `config.json`.
- `assets-input/`, `assets-inspiration/` (dont `ex_map.png`, la référence visuelle
  de la v1, envoyée au designer comme moodboard) — ressources des briefs.

## Lancer l'orchestrateur

    export MISTRAL_API_KEY="..."   # dans CE terminal, sans # derrière
    python3 usine/run.py

## Lancer le site en local

    cd app
    python3 -m http.server 8000
    # ouvrir http://localhost:8000

## Tests

    pip install -r app/requirements.txt
    python3 -m pytest app/ -q

## Déploiement

GitHub Pages via workflow Actions (`.github/workflows/pages.yml`) : le contenu de
`app/` est publié à chaque push sur `main`. Domaines personnalisés configurés dans
`app/config.json` (myprivatelife.eu, mavieprivee.fr).

Voir `app/README.md` pour le détail de l'itération 2 du site.
