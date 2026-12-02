## 1. Stack recommandée

**100 % statique : HTML + CSS + JavaScript vanilla (ES modules), aucun build, aucun framework.**

Justification :
- Site public, lecture seule, une seule page → aucun backend, aucun SSR.
- Les itérations vont porter sur l'affichage : en vanilla, un retour client = modifier `styles.css` / `app.js` et re-uploader, sans étape de build ni dépendance.
- Un seul `fetch('data.json')` + rendu DOM en grille CSS → chargement < 2 s trivial sur n'importe quel hébergement gratuit.
- Zéro dépendance npm = zéro faille, zéro maintenance.

## 2. Architecture (5 lignes)

1. `index.html` charge `styles.css` + `app.js` (module ES) ; structure par année (`?annee=2026` ou clé active dans `data.json`).
2. `app.js` fait un `fetch('data.json')`, construit la carte de chaleur : 12 blocs-mois, chacun en grille CSS de cellules-jour (jours du mois réel, 28–31 cellules, aucune cellule vide).
3. Rendu à 2 couches : **périodes en fond** de cellule (classe dédiée + `title`/tooltip avec le commentaire) ; **événements en premier plan** (pastille dont taille/couleur = note `*`→`***`, `**` par défaut).
4. Labels = tableau de chaînes libres affiché tel quel (`tl`, `tc`, `nui`, `qui`, `j`…) → tout nouveau label dans le JSON s'affiche sans aucun développement.
5. `data.json` est la seule source de vérité, versionné avec le site : mise à jour = éditer le JSON + push (moins de 5 min).

Extrait du format de données visé :

```json
{
  "2026": {
    "events": {
      "01-04": { "note": 2, "labels": [] },
      "05-13": { "note": 3, "labels": [] },
      "01-29": { "note": 2, "labels": ["tl"] },
      "10-08": { "note": 3, "labels": ["nui"] }
    },
    "periods": [
      { "start": "2026-02-28", "end": "2026-03-07", "comment": "mauvaise période" }
    ]
  }
}
```

Règles de parsing des données brutes : `29tl` → jour 29, note 2, label `tl` ; `13***` → note 3 ; `24j`, `21qui` → labels libres ; `15` et `15tl` le même jour → deux entrées fusionnables en une cellule (fond période + pastille + labels agrégés) : la superposition période/événement est gérée nativement par les 2 couches de rendu.

## 3. Environnements de déploiement envisageables

| Solution | Coût | Prérequis | Effort |
|---|---|---|---|
| **GitHub Pages** ⭐ recommandé | Gratuit (dépôt public) | Compte GitHub + `git push` (ou upload zip via l'interface) | Très faible |
| **Netlify** (drop ou git) | Gratuit (100 Go BP/mois) | Compte Netlify ; drag & drop du dossier ou connexion git | Très faible — le drop direct rend la mise à jour du JSON quasi instantanée |
| **Vercel** | Gratuit (100 Go BP) | Compte + git | Très faible |
| **Cloudflare Pages** | Gratuit (illimité en BP) | Compte + git ou upload direct | Très faible |
| GitLab Pages | Gratuit | Compte GitLab + git | Très faible |
| VPS (OVH, etc.) | ~3–5 €/mois | Compte, config serveur, certificat TLS | Moyen — surdimensionné |
| AWS S3 + CloudFront | Gratuit 12 mois puis payant | Compte AWS, clés IAM, config bucket | Moyen — inutile ici |

Recommandation : **GitHub Pages** (si vous versionnez déjà le JSON dans git) ou **Netlify drop** (si la mise à jour doit se faire par simple upload de fichiers, sans git).

## 4. Choix à éviter

- **Toute base de données ou backend** (Firebase, Supabase, API REST) : le brief impose un JSON statique ; une DB casserait le critère « mise à jour < 5 min » et ajouterait des clés/coûts.
- **Framework avec étape de build** (React/Vue/Angular, Next.js, Astro, Vite) : complexité inutile pour une page statique ; ralentit les itérations d'affichage. (Migration possible plus tard si l'app grossit.)
- **Google Sheets / CMS headless comme source de données** : dépendance externe, clés API, latence, risque de quota — le JSON local est plus rapide et plus fiable.
- **Authentification / espace privé** : explicitement reporté dans l'analyse ; à ne pas introduire maintenant.
- **VPS ou hébergement payant** : coût et maintenance sans bénéfice pour un site statique read-only.
- **Rendu canvas/SVG complexe** : une grille DOM/CSS suffit, reste accessible, imprimable et facile à restyler à chaque itération.

Note : le fichier `ex_map.png` n'est pas accessible depuis mon environnement, mais l'analyse business décrit précisément la vue visée (carte de chaleur 12 mois × jours, périodes en fond, événements notés en premier plan) — suffisant pour cadrer l'itération 1.

## ✅ PRÊT