## 1. Environnement de déploiement choisi

**GitHub Pages** (hébergement statique, branche `main`, racine `/`).

Pourquoi :
- 100 % statique (HTML/CSS/JS + `data.json`) → aucun backend, Pages suffit.
- Gratuit, HTTPS automatique, déploiement en < 1 min après chaque `git push`.
- Le JSON est versionné avec le site : chaque itération d'affichage = modifier `styles.css`/`app.js`/`data.json` + push → mise à jour en moins de 5 min, zéro build.
- Zéro dépendance npm → rien à maintenir.

Alternative équivalente si pas de git : **Netlify Drop** (glisser-déposer le dossier `app/` sur app.netlify.com, mise à jour par re-drop du dossier).

⚠️ Note : en gratuit, le site est servi sur une **URL publique** (`https://<user>.github.io/myprivatelife/`) — c'est inhérent au brief « déployée gratuitement sur le web ».

## 2. Prérequis (checklist)

- [ ] Compte GitHub créé et connecté localement (`git config --global user.name` / `user.email` renseignés)
- [ ] Git installé (`git --version`)
- [ ] GitHub CLI (`gh`) installé et authentifié (`gh auth login`) — sinon créer le dépôt via l'interface web
- [ ] Dossier `app/` complet : `index.html`, `styles.css`, `app.js`, `data.json`, `config.json` (avec `"provider": "github-pages"`), `raw_2026.txt`, `parse_raw.py`, tests
- [ ] Tests verts en local (voir commandes ci-dessous)
- [ ] Dépôt **public** (obligatoire pour GitHub Pages gratuit)
- [ ] Navigateur récent (ES modules requis)

## 3. Commandes de déploiement

Vérification locale avant déploiement :
```bash
pip install -r app/requirements.txt
python -m pytest app/test_myprivatelife.py app/test_data_json.py -q
python -m http.server 8000 --directory app
```

Initialisation du dépôt et premier commit :
```bash
cd app
git init
git add .
git commit -m "v1 - vue annuelle 2026"
```

Création du dépôt GitHub et push (voie CLI) :
```bash
gh repo create myPrivateLife --public --source=. --push
```

Activation de GitHub Pages via l'API (branche `main`, racine) :
```bash
gh api -X POST repos/<owner>/myprivatelife/pages -H "Accept: application/vnd.github+json" -f 'source[branch]=main' -f 'source[path]=/'
```

Ou, sans CLI, en interface web : dépôt → **Settings → Pages → Source : Deploy from a branch → `main` / `(root)` → Save**, puis :
```bash
git remote add origin https://github.com/<owner>/myprivatelife.git
git branch -M main
git push -u origin main
```

Mise à jour lors des itérations (affichage ou données) :
```bash
git add .
git commit -m "itération affichage"
git push
```

## ✅ PRÊT

URL de production : `https://<owner>.github.io/myprivatelife/` — active ~1 min après l'activation de Pages. Chaque prochain retour client se déploie avec le bloc « Mise à jour » ci-dessus.