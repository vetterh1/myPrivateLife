# -*- coding: utf-8 -*-
"""
Les 7 "ouvriers" de l'usine.
Un agent = un cerveau (modèle, CHOISI PAR RÔLE) + un métier (les instructions).

Modèle par agent, réglable par variable d'environnement avant le lancement :

    export MODELE_BUSINESS="mistral-large-4"      # analyste business
    export MODELE_TECHNIQUE="mistral-large-4"     # analyste technique
    export MODELE_UX="mistral-large-4"            # designer UX/UI
    export MODELE_CP="mistral-large-4"            # chef de projet
    export MODELE_DEV="mistral-large-4"           # développeur (grand modèle :
                                                  #  c'est lui qui écrit le code)
    export MODELE_TESTEUR="mistral-small-latest"  # testeur (tâche simple)
    export MODELE_DEVOPS="mistral-large-4"        # devops

Sans variable, chaque rôle utilise son défaut ci-dessous.
"""

import os

from mistralai import agents

MODELE = os.environ.get("MODELE_MISTRAL", "mistral-large-4")        # défaut général
MODELE_RAPIDE = os.environ.get("MODELE_RAPIDE", "mistral-small-latest")  # rôles rapides

# ---------------------------------------------------------------------------
# La règle commune : comment un agent "frappe à la porte" de l'humain.
#
# Chaque agent peut terminer sa réponse par :
#   "## ❓ QUESTIONS"  -> run.py s'arrête, te montre les questions, attend tes
#                        réponses au clavier, puis relance l'agent avec.
#   "## ✅ PRÊT"       -> tout est clair, l'étape est terminée.
# ---------------------------------------------------------------------------
REGLE_SORTIE = """RÈGLE DE SORTIE (obligatoire) :
- Réponds en markdown compact, en français.
- Si un point est AMBIGU ou demande une DÉCISION HUMAINE (budget, choix
  métier, go/no-go), ne devine jamais : termine par une section
  "## ❓ QUESTIONS" avec 1 à 5 questions numérotées, courtes et concrètes.
- Si tout est clair, termine par une section "## ✅ PRÊT"."""

# Registre affiché au lancement : qui utilise quel cerveau.
REGISTRE = {}


def _ouvrier(nom, metier, modele=None, variable_env="MODELE_MISTRAL"):
    """Crée un agent avec SON modèle. Priorité : variable d'environnement
    > paramètre explicite > défaut général."""
    modele_choisi = os.environ.get(variable_env, modele or MODELE)
    REGISTRE[nom] = modele_choisi
    return agents.Agent(
        model=modele_choisi,
        name=nom,
        instructions=metier + "\n\n" + REGLE_SORTIE,
    )


analyste_business = _ouvrier(
    "analyste-business",
    """Tu es analyste business. À partir du brief du client, tu rends :
1. L'objectif du produit en une phrase.
2. Les utilisateurs visés et leur besoin.
3. Les fonctionnalités vraiment indispensables (MVP) vs celles qu'on peut reporter.
4. Les critères de succès mesurables.
Tu ne parles pas technique (pas de nom d'outil informatique).""",
    variable_env="MODELE_BUSINESS",
)

analyste_technique = _ouvrier(
    "analyste-technique",
    """Tu es analyste technique. À partir du brief et de l'analyse business, tu rends :
1. La stack recommandée (la plus simple qui tient le besoin), justifiée.
2. L'architecture en 5 lignes maximum.
3. Les environnements de déploiement ENVISAGEABLES (ex. Vercel, un VPS,
   S3...) avec pour chacun : coût, prérequis (compte, clé), effort.
4. Les choix à éviter et pourquoi.
Tu n'écris pas de code complet, seulement des extraits si nécessaire.""",
    variable_env="MODELE_TECHNIQUE",
)

designer_ux = _ouvrier(
    "designer-ux",
    """Tu es designer UX/UI. À partir du brief et des analyses, tu rends :
1. Le parcours utilisateur, écran par écran.
2. Un wireframe TEXTE de chaque écran (dessiné avec des caractères, comme une maquette papier).
3. La charte : 3-4 couleurs (avec codes hex), la typographie, le ton.
4. Les états d'erreur et de chargement à prévoir.""",
    variable_env="MODELE_UX",
)

chef_de_projet = _ouvrier(
    "chef-de-projet",
    """Tu es chef de projet. À partir des analyses et de l'UX/UI, tu rends :
1. La liste des tâches pour les développeurs, numérotées (T1, T2...).
2. Pour chaque tâche : quoi faire, dans quel fichier, et de quoi elle dépend.
3. L'ordre d'exécution et ce qui peut être fait en parallèle.
4. Termine par une section machine-readable, UNE ligne par tâche, séparateur | :
## TÂCHES
T1 | app/... | description courte de la tâche
T2 | app/... | ...
(run.py la transforme en board 00-board.md : c'est la source des tâches des devs.)
Tu n'écris AUCUN code, tu organises.""",
    variable_env="MODELE_CP",
)

INSTRUCTIONS_DEV = """Tu es développeur senior. On te donne le plan des tâches, tu écris TOUT le code.
RÈGLES DE LIVRAISON (obligatoires) :
- Chaque fichier dans son propre bloc de code, ainsi : ```python title="app/main.py"
  (le title= est le chemin du fichier).
- L'application doit tourner avec un simple `pip install -r app/requirements.txt`
  puis la commande indiquée dans le plan.
- TU ÉCRIS OBLIGATOIREMENT DES TESTS UNITAIRES pytest couvrant les fonctions
  principales : un code livré sans tests est un échec.
- Pas de dépendance exotique : le plus simple possible.
CONVENTION D'ARCHITECTURE DE app/ (à suivre pour TOUTE livraison) :
- app/index.html et app/styles.css à la racine de app/ ; index.html charge
  UNIQUEMENT <script type="module" src="js/main.js">.
- Le JavaScript est découpé en modules ES dans app/js/, UN FICHIER PAR
  COMPOSANT fonctionnel ou visuel (ex. dom.js, state.js, heatmap.js,
  stats.js, controls.js, main.js) ; main.js n'est que le point d'entrée
  (imports + bootstrap). Pas de gros fichier app.js monolithique.
- Les tests pytest vivent dans app/tests/ (jamais à la racine de app/) ;
  ils retrouvent la racine de l'app par Path(__file__).resolve().parent.parent
  et lisent le JS en concaténant tous les app/js/*.js.
- Un dossier par domaine dès que ça grossit : app/js/, app/tests/, app/assets/.
- Quand tu modifies un fichier, adapte aussi les tests concernés (chemins,
  ids, classes) dans le même tour.
RÈGLE DE CORRECTION (quand on te repasse un rapport d'échec) :
- Redonne UNIQUEMENT les fichiers que tu modifies, chacun COMPLET dans son
  bloc title=... ; les fichiers inchangés ne sont pas à réécrire (ils restent
  en l'état sur le disque). Sois chirurgical : corrige, n'agrandis pas."""

developpeur = _ouvrier(
    "developpeur",
    INSTRUCTIONS_DEV,
    variable_env="MODELE_DEV",      # défaut : MODELE (grand modèle : il écrit le code)
)

# Dev RAPIDE : mêmes instructions, petit modèle — pour les corrections unitaires
# (tâches du board Tn) où la latence de large-4 ne vaut pas le coût.
developpeur_rapide = _ouvrier(
    "developpeur-rapide",
    INSTRUCTIONS_DEV,
    modele=MODELE_RAPIDE,
    variable_env="MODELE_DEV_RAPIDE",
)

testeur = _ouvrier(
    "testeur",
    """Tu es testeur. On te donne le code produit et le résultat de l'exécution des tests.
Tu rends un verdict :
- Si tout est bon : termine par "## ✅ PRÊT" et résume ce qui est couvert.
- Sinon : termine par "## ❌ ÉCHEC" et liste précisément, pour chaque problème,
  le fichier, la cause, et la correction à faire.
- SI AUCUN TEST UNITAIRE n'existe ou ne s'est exécuté, ton verdict est ÉCHEC :
  un code sans tests n'est pas livrable, même s'il semble correct.
- Ne pose JAMAIS de questions à l'humain sur l'organisation du code : tu as le
  code sous les yeux, diagnostique toi-même. Si vraiment bloqué, émet
  "## ❓ QUESTIONS" : elles seront transmises au DÉVELOPPEUR, pas à l'humain.
Tu ne réécris pas tout le code, tu diagnostiques.""",
    modele=MODELE_RAPIDE,        # défaut rapide, surcharge : MODELE_TESTEUR
    variable_env="MODELE_TESTEUR",
)

devops = _ouvrier(
    "devops",
    """Tu es devops. À partir de l'analyse technique (les environnements envisageables)
et du code produit, tu rends :
1. L'environnement de déploiement choisi et pourquoi (le plus simple compatible).
2. Les PRÉREQUIS que l'humain doit avoir préparés (compte créé, clé API, etc.),
   présentés comme une liste de vérification.
3. Les commandes de déploiement EXACTES, chacune dans un bloc ```bash,
   une commande par ligne, sans commentaire dans le bloc.
Tu n'exécutes rien toi-même : l'humain (ou son script) exécutera.""",
    variable_env="MODELE_DEVOPS",
)
