# -*- coding: utf-8 -*-
"""
Mini "dark factory" locale, avec portes de validation (gates).

Chaîne : brief -> analyste business -> analyste technique -> UX/UI ->
         chef de projet -> développeur -> testeur (boucle) -> devops -> déploiement.

L'usine (fichiers, exécution des tests, commandes) tourne sur TON Mac.
Les cerveaux tournent chez Mistral : chaque appel à l'agent est un appel à l'API.

Prérequis :  pip install mistralai-agents   (ou : uv pip install ...)
             export MISTRAL_API_KEY="..."   (dans CE terminal, sans # derrière)
Lancement :  python usine/run.py
Reprise  :   python usine/run.py --reprendre
Sans veille : caffeinate -i python usine/run.py
Itération :  python usine/run.py --iteration briefs/brief-v2.1.txt
             Le NOM DE VERSION est libre : c'est tout ce qui suit "brief-" dans le
             nom du fichier (brief-v2.1.txt -> v2.1, brief-test1.txt -> test1).
             Le dossier d'audit etapes/<nom>/ et la branche git <nom> sont créés
             automatiquement. PORTEE dans le brief : retouche | evolution

Modèle PAR AGENT (voir ouvriers.py) :
             export MODELE_DEV="mistral-large-4"        # développeur
             export MODELE_TESTEUR="mistral-small-latest"  # testeur
             export MODELE_UX="mistral-large-4"         # designer...
Autres réglages :
             export DUREE_MAX_APPEL="420"               # abandon d'un appel bloqué (s)
             export DUREE_MAX_DEV="900"                 # marge spéciale développeur (s)
             export MAX_TENTATIVES="5"                  # tours de correction dev/tests
"""

import asyncio
import contextlib
from datetime import datetime
import importlib.util
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    from mistralai import agents  # noqa: F401  (vérifie que le SDK est installé)
    import ouvriers
except ImportError:
    sys.exit("Il manque une dépendance : pip install mistralai-agents")


def notifier(titre):
    """Notification macOS + son : prévient que run.py attend une saisie humaine
    (gate ou question d'agent). Appelée juste avant chaque input() bloquant."""
    titre = titre.replace('"', "'")
    try:
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{titre}" with title "Dark Factory" sound name "Glass"'],
            capture_output=True, timeout=5)
    except Exception:
        pass

# ---------------------------------------------------------------------------
# La sonde de liaison : "api.mistral.ai répond-il toujours ?"
# Appel HTTPS direct (stdlib uniquement, aucune dépendance à la librairie
# mistralai) : liste des modèles, gratuit, ne consomme aucun token.
# ---------------------------------------------------------------------------
CLE_API = os.environ.get("MISTRAL_API_KEY")
RAISON_SONDE = None if CLE_API else "MISTRAL_API_KEY absent de CE terminal (refais l'export sans #)"

# ---------------------------------------------------------------------------
# Les dossiers de l'usine
# ---------------------------------------------------------------------------
BASE = Path(__file__).resolve().parent.parent   # la racine du projet (usine/ est un sous-dossier)
ETAPES = BASE / "etapes"   # l'audit : v1/ (chaîne fondatrice), puis v2/, v3/... (itérations)
V1 = ETAPES / "v1"         # la genèse : fichiers 01 à 07 de la chaîne complète
APP = BASE / "app"         # le code écrit par le développeur

MARQUEUR_QUESTIONS = "## ❓ QUESTIONS"
MAX_ESSAIS_AGENT = 3
BATTEMENT = 30                                              # secondes entre deux battements
DUREE_MAX_APPEL = int(os.environ.get("DUREE_MAX_APPEL", "420"))        # garde-fou anti-blocage
DUREE_MAX_DEV = int(os.environ.get("DUREE_MAX_DEV", "900"))           # le dev écrit beaucoup : plus de marge
DUREE_MAX_CORRECTION = int(os.environ.get("DUREE_MAX_CORRECTION", "600"))  # une correction tronquée ne produit aucun fichier : échouer vite et relancer
MAX_TENTATIVES_TESTS = int(os.environ.get("MAX_TENTATIVES", "3"))     # tours dev/tests au total

# `python usine/run.py --reprendre` : réutilise les étapes déjà validées dans etapes/
REPRENDRE = "--reprendre" in sys.argv
# `python usine/run.py --iteration [brief]` : itère (v2, v3...) sur le code livré
ITERATION = "--iteration" in sys.argv

BLOC_CODE = re.compile(r"```(\w+)(?:\s+title=\"([^\"]+)\")?\n(.*?)```", re.S)
BLOC_BASH = re.compile(r"```bash\n(.*?)```", re.S)
NUMERO_TENTATIVE = re.compile(r"tentative-(\d+)")
CHEMIN_DANS_TEXTE = re.compile(r"(?:\./)?(?:[\w.-]+/)*app/[\w./-]+")

EXTENSIONS_CODE = {".py", ".js", ".html", ".css", ".json", ".txt", ".md", ".toml", ".yaml", ".yml"}


# ---------------------------------------------------------------------------
# Petits utilitaires
# ---------------------------------------------------------------------------
def ecrire_etape(nom, texte, dossier=None):
    """Écrit une étape dans etapes/ — ou dans le sous-dossier d'audit d'une
    itération (etapes/v2/...), chaque version ayant son propre dossier."""
    cible = dossier if dossier is not None else ETAPES
    cible.mkdir(parents=True, exist_ok=True)
    entete = f"<!-- écrit le {datetime.now():%d/%m/%Y %H:%M:%S} -->\n"
    (cible / nom).write_text(entete + texte, encoding="utf-8")
    relatif = f"etapes/{dossier.name}/{nom}" if dossier is not None else f"etapes/{nom}"
    print(f"   → écrit : {relatif}")


def extraire_fichiers(texte):
    """Récupère les blocs ```lang title="chemin" et leur contenu."""
    return {
        chemin: contenu.lstrip("\n")
        for _, chemin, contenu in BLOC_CODE.findall(texte)
        if chemin
    }


def ecrire_app(fichiers):
    """Écrit les fichiers livrés. En correction, le développeur ne renvoie
    QUE les fichiers modifiés : les autres restent en l'état sur le disque."""
    if not fichiers:
        raise RuntimeError("Le développeur n'a livré aucun fichier avec title=\"...\"")
    for chemin, contenu in fichiers.items():
        cible = Path(chemin)
        if cible.is_absolute() or ".." in cible.parts:
            print(f"   ⚠ fichier ignoré (chemin suspect) : {chemin}")
            continue
        destination = BASE / cible
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(contenu, encoding="utf-8")
        print(f"   → écrit : {cible}")


def ouvrir_apercu(chemin):
    """Ouvre un fichier dans le navigateur par défaut (`open` sur macOS).
    Une gate humaine valide ce que l'HUMAIN VOIT, jamais du code : c'est
    le seul but de cette fonction. Si `open` est absent, on imprime le
    chemin : l'humain ouvre lui-même."""
    print(f"\n👀 À REGARDER dans ton navigateur AVANT de valider : {chemin}")
    import shutil
    if shutil.which("open"):
        try:
            subprocess.run(["open", str(chemin)], check=False)
            return
        except Exception:
            pass
    print("   (ouvre-le toi-même dans ton navigateur)")


def charger_inspiration():
    """Le dossier assets-inspiration/ s'il existe : le texte de
    INSPIRATION.md (le « brief qui va avec ») + les chemins des images à
    faire VOIR au designer. Les images partent en base64 au modèle
    (mistral-large-4 est vision) : c'est un moodboard, le brief dit quoi
    en prendre. Rend ("", []) si le dossier n'existe pas."""
    dossier = BASE / "assets-inspiration"
    if not dossier.is_dir():
        return "", []
    texte = ""
    p_brief = dossier / "INSPIRATION.md"
    if p_brief.is_file():
        texte = p_brief.read_text(encoding="utf-8")
    images = [
        p for p in sorted(dossier.iterdir())
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}
        and not p.name.startswith(".")
    ]
    return texte, images


def bloc_inspiration(texte):
    """Formate l'annonce d'inspiration pour le prompt du designer."""
    return ("\n\nIMAGES D'INSPIRATION jointes à ce message (moodboards, PAS des "
            "livrables) : inspire-toi du style, des couleurs, des proportions ; "
            "ne recopie rien pixel par pixel. Brief d'inspiration (ce qu'il faut "
            "en prendre) :\n" + (texte or "(aucun brief INSPIRATION.md fourni)"))


def copier_assets():
    """Recopie TEL QUEL le contenu de assets-input/ dans app/assets/.
    Ces fichiers ne passent JAMAIS par un agent : le canal de livraison de
    l'usine est du TEXTE (blocs ```title=...```), une image binaire ne le
    survit pas. L'orchestrateur les copie directement (zéro token) et le
    code de l'app les référence par chemin, sans les régénérer."""
    import shutil
    source = BASE / "assets-input"
    if not source.is_dir():
        return []
    destination = APP / "assets"
    destination.mkdir(parents=True, exist_ok=True)
    copies = []
    for p in sorted(source.iterdir()):
        if not p.is_file() or p.name.startswith("."):
            continue
        shutil.copy2(p, destination / p.name)
        copies.append(f"app/assets/{p.name}")
    if copies:
        print("   → assets copiés tels quels : " + ", ".join(copies))
    return copies


def apercu_code(limite=12000):
    """L'état RÉEL du code sur le disque, tronqué à `limite` caractères.
    IMPORTANT : les fichiers de TEST passent EN PREMIER (le verdict du
    testeur porte sur eux), et les fichiers de données brutes (raw_*...)
    sont exclus : ils ne sont pas du code et gaspillaient tout le budget
    de caractères, si bien que le testeur ne voyait jamais les tests."""
    if not APP.exists():
        return "(dossier app/ vide)"
    fichiers = [
        f for f in APP.rglob("*")
        if f.is_file() and f.suffix in EXTENSIONS_CODE
        and not f.name.startswith("raw_") and f.name != ".gitignore"
    ]
    # tests d'abord, puis conftest, puis le reste (ordre alphabétique)
    def priorite(f):
        if f.name.startswith("test_") or f.name.endswith("_test.py"):
            return (0, str(f))
        if f.name == "conftest.py":
            return (1, str(f))
        return (2, str(f))
    fichiers.sort(key=priorite)
    morceaux = []
    total = 0
    for f in fichiers:
        contenu = f.read_text(encoding="utf-8", errors="replace")
        extrait = contenu[:3000]
        morceaux.append(f"### {f.relative_to(BASE)}\n```\n{extrait}\n```")
        total += len(extrait)
        if total >= limite:
            break
    return "\n\n".join(morceaux) if morceaux else "(aucun fichier de code)"


def tests_trouves():
    """Liste simple et INDISCUTABLE des fichiers de test présents sur le
    disque (nom + taille). Envoyée telle quelle au testeur pour qu'il ne
    puisse plus affirmer 'aucun test' alors qu'ils existent."""
    lignes = []
    for f in sorted(APP.rglob("test_*.py")):
        lignes.append(f"   - {f.relative_to(BASE)} ({f.stat().st_size} octets)")
    for f in sorted(APP.rglob("*_test.py")):
        lignes.append(f"   - {f.relative_to(BASE)} ({f.stat().st_size} octets)")
    return "\n".join(lignes) if lignes else "(AUCUN fichier test_*.py sur le disque)"


def tests_complets():
    """Contenu EN ENTIER de tous les fichiers de test (app/tests/ inclus, via
    rglob) : c'est SUR EUX que porte le verdict du testeur, ils ne doivent
    jamais lui être envoyés tronqués (un test vu à moitié ressemble à un test
    sans corps, le petit modèle conclut alors à tort)."""
    fichiers = sorted(
        f for f in APP.rglob("test_*.py") if f.is_file()
    ) + sorted(
        f for f in APP.rglob("*_test.py") if f.is_file()
    )
    if not fichiers:
        return "(AUCUN fichier test sur le disque)"
    return "\n\n".join(
        f"### {f.relative_to(BASE)} (COMPLET)\n```\n{f.read_text(encoding='utf-8', errors='replace')}\n```"
        for f in fichiers
    )


def outils_disponibles():
    """Vérifie quels outils de déploiement existent VRAIMENT sur ce Mac.
    Le devops ne doit proposer QUE des commandes exécutables : sans cette
    vérification, il propose 'gh ...' ou 'git ...' alors que rien n'est
    installé, et tout échoue à la gate finale."""
    import shutil
    lignes = []
    for outil in ("git", "gh", "brew", "curl", "rsync", "ssh", "node", "npx"):
        chemin = shutil.which(outil)
        lignes.append(f"   - {outil} : {'OUI (' + chemin + ')' if chemin else 'NON (absent)'}")
    return "\n".join(lignes)


def code_complet(limite=80000):
    """Tous les fichiers de code de app/ EN ENTIER (pas tronqués à 3000
    comme l'aperçu) : en mode itération, le développeur doit pouvoir
    réécrire n'importe quel fichier complet au lieu de le deviner.
    raw_* exclu (données brutes, pas du code)."""
    fichiers = sorted(
        f for f in APP.rglob("*")
        if f.is_file() and f.suffix in EXTENSIONS_CODE
        and not f.name.startswith("raw_")
    )
    morceaux, total = [], 0
    for f in fichiers:
        contenu = f.read_text(encoding="utf-8", errors="replace")
        morceaux.append(f"### {f.relative_to(BASE)}\n```\n{contenu}\n```")
        total += len(contenu)
        if total >= limite:
            print(f"   ⚠ contexte code coupé à {limite} caractères")
            break
    return "\n\n".join(morceaux) if morceaux else "(aucun fichier de code)"


def verifier_commandes(commandes):
    """Dernier filet AVANT la gate finale : placeholders non remplacés
    (<owner>, VOTRE-LOGIN...) et commandes BLOQUANTES (http.server... :
    elles ne rendent jamais la main ; Ctrl-C pour continuer la suite).
    Un simple avertissement : la décision reste à l'humain."""
    for c in commandes:
        if re.search(r"<[a-zA-Z][a-zA-Z-]*>", c) or "VOTRE-LOGIN" in c:
            print(f"   ⚠ placeholder non remplacé, la commande échouera probablement :\n     {c}")
        if re.search(r"http\.server|\bserve\b|\btail -f\b|\bwatch\b", c):
            print(f"   ⚠ commande BLOQUANTE (s'exécute sans fin) :\n     {c}")


def assurer_pytest():
    """Vérifie que pytest est disponible dans CE Python ; sinon l'installe.
    (Un venv créé par uv ne contient ni pip ni pytest : sans ça, chaque
    'python -m pytest' échoue en silence et le testeur croit qu'il n'y a
    pas de tests, alors qu'ils existent bel et bien.)"""
    if importlib.util.find_spec("pytest") is not None:
        return
    print("⚠ pytest est absent de l'environnement : installation en cours...")
    for cmd in (
        ["uv", "pip", "install", "pytest"],
        [sys.executable, "-m", "pip", "install", "pytest"],
    ):
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True)
        except FileNotFoundError:
            continue
        if proc.returncode == 0 and importlib.util.find_spec("pytest") is not None:
            print("✅ pytest installé.")
            return
    sys.exit("Impossible d'installer pytest automatiquement. Fais : uv pip install pytest, puis relance.")


def contexte_code(rapport_testeur, limite=12000):
    """Contexte CHIRURGICAL pour une correction : si le rapport du testeur
    nomme des fichiers (app/...), on ne lui fournit que ces fichiers, EN
    ENTIER (pas tronqués : il doit pouvoir les réécrire complets).
    Sinon, on retombe sur l'aperçu général."""
    chemins = set(CHEMIN_DANS_TEXTE.findall(rapport_testeur or ""))
    morceaux = []
    total = 0
    for chemin in sorted(chemins):
        cible = BASE / chemin
        if not cible.is_file():
            continue
        contenu = cible.read_text(encoding="utf-8", errors="replace")
        morceaux.append(f"### {chemin} (contenu COMPLET actuel)\n```\n{contenu}\n```")
        total += len(contenu)
        if total >= limite:
            break
    return "\n\n".join(morceaux) if morceaux else apercu_code(limite)


def lancer_tests():
    """Exécute pytest et rend un rapport COMPLET (sortie + erreurs), en
    distinguant clairement : tests qui échouent / erreur de collecte /
    pytest absent."""
    if not (any(APP.rglob("test_*.py")) or any(APP.rglob("*_test.py"))):
        return ("AUCUN TEST UNITAIRE TROUVÉ dans app/ (vérification disque). "
                "Le testeur doit le signaler comme un ÉCHEC (code non livrable sans tests).")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(APP)],
        capture_output=True, text=True,
    )
    if "No module named pytest" in (proc.stdout + proc.stderr):
        return ("pytest N'EST PAS INSTALLÉ dans l'environnement : les tests "
                "existent mais ne peuvent pas s'exécuter. (Bug d'environnement, "
                "pas du code.)")
    return (
        f"pytest (exit={proc.returncode})\n"
        f"--- stdout ---\n{proc.stdout[-3000:]}\n"
        f"--- stderr ---\n{proc.stderr[-800:]}"
    )


def extraire_commandes(texte):
    commandes = []
    for bloc in BLOC_BASH.findall(texte):
        for ligne in bloc.splitlines():
            ligne = ligne.strip()
            if ligne and not ligne.startswith("#"):
                commandes.append(ligne)
    return commandes


def carnet(historique, taille=700):
    """Le 'carnet de bord' des tentatives précédentes : c'est CE QUE L'AGENT
    REÇOIT qui constitue sa mémoire. Sans lui, chaque appel est amnésique."""
    if not historique:
        return ""
    entrees = []
    for numero, rapport in enumerate(historique, start=1):
        resume = rapport[:taille]
        if len(rapport) > taille:
            resume += "\n(...tronqué)"
        entrees.append(f"— Tentative {numero} —\n{resume}")
    return "\n\n".join(entrees)


def extrait_prose_dev(texte):
    """Le résumé PROSE d'une livraison/correction du développeur : la section
    '## ✅ ...' jusqu'au premier bloc de code. Le code, lui, sert à la
    reconstruction mécanique de app/ en cas de reprise ; la prose sert aux
    humains et aux agents (testeur/dev) des tours et itérations suivants."""
    if not texte:
        return ""
    i = texte.find("## ✅")
    if i == -1:
        return ""
    section = texte[i:]
    j = section.find("```")
    return (section if j == -1 else section[:j]).strip()


def historique_iterations(dossier_courant, taille=600):
    """Mémoire CROSS-itération : pour chaque dossier etapes/<version>/ (sauf
    le dossier courant), le dernier rapport du testeur et les résumés prose
    des corrections du dev. Le testeur de l'itération N peut ainsi montrer du
    doigt un problème déjà soulevé en vX et toujours présent."""
    if not ETAPES.is_dir():
        return ""
    entrees = []
    for d in sorted(ETAPES.iterdir()):
        if not d.is_dir() or d == dossier_courant:
            continue
        rapports = sorted(d.glob("06b-rapport-tests-tentative-*.md"))
        corrections = sorted(d.glob("06c-correction-*.md"))
        if not rapports and not corrections:
            continue
        bloc = [f"### itération {d.name}"]
        if rapports:
            dernier = rapports[-1].read_text(encoding="utf-8")
            bloc.append("Dernier verdict du testeur :\n" + dernier[:taille]
                        + ("\n(...tronqué)" if len(dernier) > taille else ""))
        for c in corrections:
            p = extrait_prose_dev(c.read_text(encoding="utf-8"))
            if p:
                bloc.append(f"Correction ({c.name}) :\n" + p[:taille]
                            + ("\n(...tronqué)" if len(p) > taille else ""))
        entrees.append("\n\n".join(bloc))
    return "\n\n---\n\n".join(entrees)


def historique_existant(motif="06b-rapport-tests-tentative-*.md", dossier=None):
    """Restaure le carnet de bord (reprise après interruption), par défaut
    celui de la chaîne fondatrice (etapes/v1/) :
    les rapports du testeur déjà joués sont relus et remis dans la mémoire,
    et la boucle reprend AU NUMÉRO SUIVANT au lieu d'écraser la tentative 1.
    `motif` et `dossier` paramétrables : en itération, chaque version relit
    SES rapports dans SON dossier (etapes/vN/), sans polluer la v1."""
    racine = dossier if dossier is not None else V1
    rapports = []
    fichiers = []
    for p in racine.glob(motif):
        m = NUMERO_TENTATIVE.search(p.name)
        if m:
            fichiers.append((int(m.group(1)), p))
    for _, p in sorted(fichiers):
        rapports.append(p.read_text(encoding="utf-8"))
    return rapports


# ---------------------------------------------------------------------------
# Le BOARD façon Jira : etapes/<version>/00-board.md
# Le fichier EST la vérité de l'avancement : à chaque action d'un dev ou d'un
# testeur, son statut y est réécrit. Au démarrage, run.py relit le board pour
# savoir où recommencer. Statuts : todo, questions needed, ready for dev,
# in dev, ready for test, in test, done.
# ---------------------------------------------------------------------------
STATUTS_BOARD = ["todo", "questions needed", "ready for dev", "in dev",
                "ready for test", "in test", "done"]
BOARD_FICHIER = "00-board.md"


def _cellule(texte):
    return (texte or "").replace("|", "/").replace("\n", " ").strip()


def taches_depuis_rapport(texte):
    """Extrait les tâches d'un plan (chef de projet) ou d'un rapport (testeur) :
    section '## TÂCHES' (lignes 'T1 | fichier | description'), sinon repli sur
    les lignes de tableau markdown dont la 1re cellule contient un chemin app/."""
    taches = []
    if texte and "## TÂCHES" in texte:
        section = texte.split("## TÂCHES", 1)[1]
        for ligne in section.splitlines():
            morceaux = [m.strip() for m in ligne.strip().split("|")]
            if len(morceaux) >= 3 and re.fullmatch(r"T\d+", morceaux[0]):
                taches.append({"id": morceaux[0], "fichier": morceaux[1],
                               "tache": " / ".join(morceaux[2:])})
        if taches:
            return taches
    for ligne in (texte or "").splitlines():
        if not ligne.strip().startswith("|"):
            continue
        cellules = [c.strip() for c in ligne.strip().strip("|").split("|")]
        if len(cellules) >= 2 and "app/" in cellules[0] and not set(cellules[0]) <= set("-: "):
            desc = " / ".join(c for c in cellules[1:] if c and not set(c) <= set("-: "))
            taches.append({"id": f"T{len(taches) + 1}",
                           "fichier": cellules[0].strip("*` "),
                           "tache": desc[:250]})
    return taches


def _maintenant():
    return datetime.now().strftime("%d/%m %H:%M:%S")


def _duree(debut, fin=None):
    """Durée lisible entre deux horodatages 'dd/mm HH:MM:SS' (fin = maintenant)."""
    try:
        d = datetime.strptime(debut, "%d/%m %H:%M:%S")
        f = datetime.strptime(fin, "%d/%m %H:%M:%S") if fin else datetime.now()
        s = int((f - d).total_seconds())
        return f"{s // 60} min {s % 60} s" if s >= 60 else f"{s} s"
    except Exception:
        return ""


def lire_board(dossier):
    """Relit le board -> liste de dicts {id, statut, fichier, tache, note, debut, fin}."""
    chemin = (dossier if dossier is not None else V1) / BOARD_FICHIER
    if not chemin.is_file():
        return []
    taches = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if not ligne.strip().startswith("|"):
            continue
        cellules = [c.strip() for c in ligne.strip().strip("|").split("|")]
        if len(cellules) < 4 or cellules[0] == "ID" or set(cellules[0]) <= set("-: "):
            continue
        taches.append({"id": cellules[0], "statut": cellules[1], "fichier": cellules[2],
                       "tache": cellules[3],
                       "note": cellules[4] if len(cellules) > 4 else "",
                       "debut": cellules[5] if len(cellules) > 5 else "",
                       "fin": cellules[6] if len(cellules) > 6 else ""})
    return taches


def ecrire_board(dossier, taches):
    racine = dossier if dossier is not None else V1
    lignes = ["# Board (horodaté)", "",
              "| ID | Statut | Fichier | Tâche | Note | Début | Fin | Durée |",
              "|----|--------|---------|-------|------|-------|-----|-------|"]
    for t in taches:
        duree = _duree(t["debut"], t.get("fin") or None) if t.get("debut") else ""
        lignes.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            _cellule(t["id"]), _cellule(t["statut"]), _cellule(t.get("fichier", "")),
            _cellule(t["tache"]), _cellule(t.get("note", "")),
            _cellule(t.get("debut", "")), _cellule(t.get("fin", "")), duree))
    (racine / BOARD_FICHIER).write_text("\n".join(lignes) + "\n", encoding="utf-8")


def changer_statut(dossier, id_tache, statut, note=None):
    """Met à jour UNE tâche dans le fichier board (appelé à chaque action) :
    horodatage le début au premier passage 'in dev', la fin au 'done'."""
    if statut not in STATUTS_BOARD:
        raise ValueError(f"statut inconnu : {statut}")
    taches = lire_board(dossier)
    for t in taches:
        if t["id"] == id_tache:
            if statut == "in dev" and not t.get("debut"):
                t["debut"] = _maintenant()
            if statut == "done":
                t["fin"] = _maintenant()
            t["statut"] = statut
            if note:
                t["note"] = (t["note"] + " ; " + note).strip(" ;") if t["note"] else note
    ecrire_board(dossier, taches)
    print(f"   📋 {id_tache} -> {statut}" + (f" ({note})" if note else ""))


# ---------------------------------------------------------------------------
# La sonde : "api.mistral.ai répond-il toujours ?"
# ---------------------------------------------------------------------------
def _ping():
    """Appel léger et gratuit (liste des modèles). Lève une exception si le
    réseau, le DNS ou la clé ont un problème. N'utilise QUE la stdlib."""
    requete = urllib.request.Request(
        "https://api.mistral.ai/v1/models",
        headers={"Authorization": f"Bearer {CLE_API}"},
    )
    with urllib.request.urlopen(requete, timeout=10) as reponse:
        if reponse.status != 200:
            raise RuntimeError(f"statut HTTP {reponse.status}")


async def etat_liaison():
    if RAISON_SONDE:
        return f"sonde inactive : {RAISON_SONDE}"
    try:
        await asyncio.to_thread(_ping)
        return "liaison OK"
    except urllib.error.HTTPError as e:
        return f"⚠ liaison HS : erreur HTTP {e.code}"
    except Exception as e:
        return f"⚠ liaison HS : {type(e).__name__}"


# ---------------------------------------------------------------------------
# Appeler un agent : battement de cœur + sonde + garde-fou anti-blocage
# ---------------------------------------------------------------------------
async def demander(agent, prompt, titre, essais=MAX_ESSAIS_AGENT, duree_max=None, images=None):
    """Appelle l'agent en affichant toutes les 30 s :
    - que l'agent travaille toujours (battement de cœur),
    - l'état de la liaison vers Mistral (sonde).
    Garde-fou : si l'appel dépasse duree_max (défaut DUREE_MAX_APPEL, plus
    généreux pour le développeur qui écrit beaucoup), on l'annule et on
    réessaie à neuf : mieux vaut couper un flux qui râmait et repartir
    propre que subir les relances internes du SDK ('mistral_stream_retry').
    `images` : chemins de fichiers à faire VOIR à l'agent (inspiration) —
    le prompt devient un message multimodal (blocs texte + image base64) ;
    sans images, un appel texte ordinaire."""
    limite_temps = duree_max or DUREE_MAX_APPEL
    contenu = prompt
    if images:
        from mistralai.vibe.harness.app_server.session import (
            ImageContentBlock, TextContentBlock)
        blocs = [TextContentBlock(text=prompt)]
        for p in images:
            try:
                blocs.append(ImageContentBlock.from_path(p, alt_text=p.stem))
            except Exception as e:
                print(f"   ⚠ image d'inspiration ignorée ({p.name}) : {type(e).__name__}")
        if len(blocs) > 1:
            contenu = blocs
    for essai in range(1, essais + 1):
        print(f"⏳ {titre} : au travail (réponse attendue dans 1 à 3 min en général)...")
        tache = asyncio.create_task(agent.run(contenu))
        secondes = 0
        annule = False
        try:
            while not tache.done():
                await asyncio.sleep(5)
                secondes += 5
                if secondes % BATTEMENT == 0:
                    liaison = await etat_liaison()
                    print(f"   ⏳ {titre} travaille toujours... {secondes} s ({liaison})")
                if secondes >= limite_temps:
                    annule = True
                    print(f"   ⚠ {titre} dépasse {limite_temps} s : appel annulé, nouvel essai...")
                    tache.cancel()
                    with contextlib.suppress(asyncio.CancelledError):
                        await tache
                    break
            if annule:
                continue
            texte = tache.result().text
        except Exception as e:
            print(f"   ⚠ appel interrompu : {type(e).__name__}. Nouvel essai ({essai + 1}/{essais})...")
            continue
        if texte and texte.strip():
            print(f"✅ {titre} : réponse reçue ({len(texte)} caractères, {secondes} s)")
            notifier(f"✅ {titre} a terminé ({secondes} s)")
            return texte
        print(f"   ⚠ réponse vide de {titre} (essai {essai}/{essais}), on réessaie...")
    raise RuntimeError(f"{titre} n'a pas répondu après {essais} essais. "
                       "Relance plus tard avec : python usine/run.py --reprendre")


# ---------------------------------------------------------------------------
# Les DEUX mécanismes humains
# ---------------------------------------------------------------------------
async def tourner_avec_questions(agent, prompt, titre, duree_max=None, images=None):
    """Mécanisme 1 : l'agent peut POSER DES QUESTIONS.
    S'il termine par '## ❓ QUESTIONS', on s'arrête, l'humain répond
    au clavier, et l'agent est relancé avec les réponses. `duree_max` :
    marge spéciale pour les agents qui écrivent beaucoup (développeur,
    designer avec aperçu). SANS elle, DUREE_MAX_APPEL (420 s) coupe une
    génération longue à chaque essai : l'appel échoue 3 fois de suite
    et rien n'est jamais écrit — c'est le bug qui avait coincé le dev
    de l'itération v2 (420 s < temps d'écriture des fichiers complets).
    `images` : chemins d'images d'inspiration (message multimodal)."""
    while True:
        texte = await demander(agent, prompt, titre, duree_max=duree_max, images=images)
        if MARQUEUR_QUESTIONS not in texte:
            return texte
        questions = texte.split(MARQUEUR_QUESTIONS)[1].split("##")[0].strip()
        print("\n" + "=" * 60)
        print("L'AGENT A DES QUESTIONS POUR TOI :")
        print("=" * 60)
        print(questions)
        notifier("L'agent a des questions pour toi")
        reponses = input(
            "\nTes réponses (une par question, séparées par ' ; ') "
            "ou 'r' pour relancer sans rien changer : "
        ).strip()
        if reponses.lower() != "r":
            prompt += "\n\nPRÉCISIONS DE L'HUMAIN (décision finale, ne redemande pas) :\n" + reponses


def questions_si_presentes(texte):
    """Même mécanisme que tourner_avec_questions, mais pour un RAPPORT
    (celui du testeur) : si le texte contient '## ❓ QUESTIONS', les affiche
    à l'humain et rend ses réponses. Sans ça, les questions du testeur
    restaient sans réponse et le développeur devinait la marche à suivre."""
    if MARQUEUR_QUESTIONS not in texte:
        return None
    questions = texte.split(MARQUEUR_QUESTIONS)[1].split("##")[0].strip()
    if not questions:
        return None
    print("\n" + "=" * 60)
    print("LE TESTEUR A DES QUESTIONS POUR TOI :")
    print("=" * 60)
    print(questions)
    notifier("Le testeur a des questions pour toi")
    reponses = input(
        "\nTes réponses (une par question, séparées par ' ; ') "
        "ou 'r' pour lancer la correction sans précision : "
    ).strip()
    if not reponses or reponses.lower() == "r":
        return None
    return reponses


def extraire_questions(texte):
    """Le bloc '## ❓ QUESTIONS' d'un texte, SANS interroger l'humain.
    Sert à transmettre les questions du testeur au développeur."""
    if not texte or MARQUEUR_QUESTIONS not in texte:
        return ""
    return texte.split(MARQUEUR_QUESTIONS, 1)[1].split("##")[0].strip()


def gate(titre, texte):
    """Mécanisme 2 : la GATE. L'humain valide chaque étape avant de continuer.
    Entrée = valider | n = faire corriger | q = tout arrêter."""
    print("\n" + "=" * 60)
    print(f"[GATE] {titre}")
    print("=" * 60)
    apercu = texte if len(texte) <= 2500 else texte[:2500] + "\n\n(tronqué, tout est dans etapes/)"
    print(apercu)
    notifier(f"GATE : {titre}")
    while True:
        rep = input("\nEntrée = valider | 'n' = faire corriger | 'q' = arrêter : ").strip().lower()
        if rep == "q":
            sys.exit("Usine arrêtée par l'humain.")
        if rep == "n":
            return input("Qu'est-ce qui doit être corrigé ? ").strip()
        return None


async def etape(agent, prompt, fichier, titre, dossier=None, reprendre=None, avant_gate=None,
               duree_max=None, images=None):
    """Une étape complète : annonce, questions éventuelles, puis gate.
    En reprise : si le fichier existe déjà, on le réutilise tel quel —
    soit via --reprendre (chaîne v1), soit forcé par l'appelant (en
    itération, relancer = reprendre). `dossier` : sous-dossier d'audit
    de l'itération (etapes/v2/...). `avant_gate` : fonction optionnelle
    appelée avec le texte produit JUSTE AVANT la gate — l'occasion de
    montrer à l'humain un APERÇU VISUEL de ce qu'il va valider : on ne
    valide jamais du code ou des couleurs en hexadécimal, on valide
    ce que l'œil voit dans le navigateur. `duree_max` : marge spéciale
    pour les étapes qui écrivent beaucoup (designer avec aperçu)."""
    reprise = REPRENDRE if reprendre is None else reprendre
    cible = dossier if dossier is not None else ETAPES
    if reprise and (cible / fichier).exists():
        relatif = f"etapes/{dossier.name}/{fichier}" if dossier is not None else f"etapes/{fichier}"
        print(f"\n[REPRISE] {titre} : {relatif} réutilisé (déjà validé).")
        return (cible / fichier).read_text(encoding="utf-8")

    while True:
        print("\n" + "▓" * 60)
        print(f"▓ ÉTAPE : {titre}")
        print("▓" * 60)
        texte = await tourner_avec_questions(agent, prompt, titre, duree_max=duree_max,
                                             images=images)
        ecrire_etape(fichier, texte, dossier)
        if avant_gate:
            avant_gate(texte)
        retour = gate(titre, texte)
        if retour is None:
            return texte
        prompt += "\n\nRETOUR DE L'HUMAIN (corrige et reproduis une version complète) :\n" + retour


# ---------------------------------------------------------------------------
# La boucle de tests, extraite de main() pour être réutilisée telle quelle
# par le mode itération. Rend True si le testeur rend un verdict ✅.
# ---------------------------------------------------------------------------
async def cycle_tests(historique, deja_jouees, dossier=None):
    """Testeur -> correction, tant que le verdict n'est pas ✅ (quota
    MAX_TENTATIVES_TESTS). `dossier` : en itération, chaque version écrit
    SES rapports dans SON dossier d'audit (etapes/vN/) et repart avec un
    carnet NEUF, sans polluer le cycle de la précédente."""
    verdict_ok = False
    for tentative in range(deja_jouees + 1, MAX_TENTATIVES_TESTS + 1):
        print(f"\n--- Exécution des tests (tentative {tentative}) ---")
        resultat_tests = lancer_tests()
        # Affiche le DÉBUT (contexte) et surtout la FIN (message d'erreur réel,
        # résumé court) : le milieu des tracebacks pytest n'apporte rien.
        if len(resultat_tests) > 1800:
            print(resultat_tests[:600])
            print("   [... milieu tronqué ; le testeur, lui, reçoit la fin complète ...]")
            print(resultat_tests[-1100:])
        else:
            print(resultat_tests)

        memoire = carnet(historique)
        contexte_memoire = (
            "\n\nHISTORIQUE DES TOURS PRÉCÉDENTS (ce qui a déjà été testé, "
            "validé ou corrigé ; ne repasse pas en revue ce qui est réglé) :\n" + memoire
            if memoire else ""
        )
        histo_cross = historique_iterations(dossier) if dossier is not None else ""
        contexte_cross = (
            "\n\nHISTORIQUE DES ITÉRATIONS PRÉCÉDENTES (problèmes déjà soulevés par les "
            "testeurs, corrections déjà faites par le dev ; si un problème persiste, "
            "écris explicitement 'DÉJÀ SIGNALÉ en <version> et toujours présent') :\n" + histo_cross
            if histo_cross else ""
        )

        texte_testeur = await demander(
            ouvriers.testeur,
            f"CODE SUR LE DISQUE (état réel ; fichiers de test montrés en premier) :\n{apercu_code()}\n\n"
            f"FICHIERS DE TEST PRÉSENTS SUR LE DISQUE (vérification disque, indiscutable) :\n"
            f"{tests_trouves()}\n\n"
            f"CONTENU COMPLET DES FICHIERS DE TEST (ne conclus JAMAIS à un test 'sans corps' "
            f"ou 'incomplet' sans les avoir vus entiers ici) :\n{tests_complets()}\n\n"
            f"RÉSULTAT DE L'EXÉCUTION DES TESTS :\n{resultat_tests}\n"
            f"{contexte_memoire}"
            f"{contexte_cross}\n\n"
            "Dans ton verdict, signale aussi les tests qui te semblent OBSOLÈTES "
            "(qui valident un comportement supprimé ou remplacé par une itération "
            "précédente) : liste-les explicitement pour que le dev les retire.\n\n"
            "Quel est ton verdict ?",
            "le testeur",
        )
        ecrire_etape(f"06b-rapport-tests-tentative-{tentative}.md", texte_testeur, dossier)
        historique.append(texte_testeur)

        if "✅" in texte_testeur:
            verdict_ok = True
            break
        print("\nÉchec : correction ciblée (contexte chirurgical, sans re-sending du plan)...")
        # Si le testeur a posé des questions dans son rapport, elles remontent
        # à l'humain AVANT la correction (comme pour les étapes d'analyse).
        reponses_humain = questions_si_presentes(texte_testeur)
        # Contexte MINIMAL : seulement les fichiers nommés dans le rapport,
        # en entier, + le carnet de bord + le rapport. On NE renvoie PAS le
        # brief, les analyses, le plan : c'était la principale cause de lenteur.
        texte_correction = await demander(
            ouvriers.developpeur,
            "Voici le code COMPLET de app/ (état actuel du disque ; l'app fait ~55 000 car., "
            "le renvoyer en entier coûte moins cher que de deviner à l'aveugle) :\n"
            f"{code_complet()}\n\n"
            + (f"CARNET DE BORD (déjà essayé, propose autre chose) :\n{memoire}\n\n" if memoire else "")
            + "RAPPORT DU TESTEUR :\n" + texte_testeur + "\n\n"
            + (f"PRÉCISIONS DE L'HUMAIN (décision finale, ne redemande pas) :\n{reponses_humain}\n\n"
               if reponses_humain else "")
            + "Si le rapport du testeur liste des tests OBSOLÈTES, retire-les ou adapte-les "
            "et dis-le dans ta section ## ✅ CHANGEMENTS ('tests retirés/modifiés et pourquoi').\n"
            + "Applique ta règle de correction : corrige UNIQUEMENT les 2 ou 3 problèmes "
            "les plus BLOQUANTS du rapport (les points cosmétiques attendront), et "
            "renvoie uniquement les fichiers que tu modifies, chacun complet dans "
            "son bloc ```title=...```.\n\n"
            "EN PLUS DU CODE, commence ta réponse par une section PROSE COURTE (3 puces "
            "maximum ; elle sert de mémoire aux testeurs et développeurs des tours et "
            "itérations suivants, le code seul ne suffit pas) :\n"
            "## ✅ CHANGEMENTS\n"
            "- app/... : quoi exactement, et pourquoi (quel point du rapport cela adresse)\n"
            "## POURQUOI JE PENSE QUE C'EST BON\n"
            "- quels tests ou quelle vérification te font dire que c'est réglé maintenant.",
            "le développeur (correction)",
            essais=2,
            duree_max=DUREE_MAX_CORRECTION,
        )
        ecrire_etape(f"06c-correction-tentative-{tentative}.md", texte_correction, dossier)
        # Le résumé prose de la correction rejoint le carnet de bord : le testeur
        # du tour suivant saura ce que le dev a déjà tenté.
        resume_dev = extrait_prose_dev(texte_correction)
        if resume_dev:
            historique.append("Correction du développeur (résumé) :\n" + resume_dev)
        fichiers = extraire_fichiers(texte_correction)
        if fichiers:
            ecrire_app(fichiers)   # fichiers non renvoyés = inchangés
        else:
            print("   ⚠ le développeur n'a livré aucun fichier ce tour-ci "
                  "(peut-être jugeait-il qu'il n'y avait rien à corriger).")
    return verdict_ok


async def cycle_tests_board(historique, deja_jouees, dossier):
    """Boucle tests/corrections PILOTÉE PAR LE BOARD (itérations v2+) :
    le rapport du testeur est découpé en tâches dans 00-board.md ; chaque
    tâche est pickée par un appel dev dédié (in dev), vérifiée individuellement
    par le testeur (in test), puis done. Chaque action réécrit le statut dans
    le fichier. En reprise, le board indique où recommencer."""
    racine = dossier if dossier is not None else V1
    board = lire_board(racine)
    if board:
        # une interruption laisse des tâches "in dev"/"in test" : on les remet en amont
        for t in board:
            if t["statut"] == "in dev":
                t["statut"] = "ready for dev"
            elif t["statut"] == "in test":
                t["statut"] = "ready for test"
        ecrire_board(racine, board)
        fait = sum(1 for t in board if t["statut"] == "done")
        print(f"📋 Board repris : {fait}/{len(board)} tâches done, {len(board) - fait} restantes")
    # Le quota compte les NOUVELLES tentatives de CE lancement : une reprise
    # après interruption repart avec MAX_TENTATIVES_TESTS essais frais, même si
    # l'historique contient déjà plus de tentatives que le quota.
    for tentative in range(deja_jouees + 1, deja_jouees + 1 + MAX_TENTATIVES_TESTS):
        board = lire_board(racine)
        print(f"\n--- Exécution des tests (tentative {tentative}) ---")
        resultat_tests = lancer_tests()
        if len(resultat_tests) > 1800:
            print(resultat_tests[:600])
            print("   [... milieu tronqué ; le testeur, lui, reçoit la fin complète ...]")
            print(resultat_tests[-1100:])
        else:
            print(resultat_tests)

        memoire = carnet(historique)
        contexte_memoire = (
            "\n\nHISTORIQUE DES TOURS PRÉCÉDENTS (déjà testé/corrigé ; ne pas y revenir) :\n" + memoire
            if memoire else ""
        )
        histo_cross = historique_iterations(dossier)
        contexte_cross = (
            "\n\nHISTORIQUE DES ITÉRATIONS PRÉCÉDENTES :\n" + histo_cross
            if histo_cross else ""
        )

        texte_testeur = await demander(
            ouvriers.testeur,
            f"CODE SUR LE DISQUE (état réel ; fichiers de test montrés en premier) :\n{apercu_code()}\n\n"
            f"FICHIERS DE TEST PRÉSENTS SUR LE DISQUE (vérification disque, indiscutable) :\n"
            f"{tests_trouves()}\n\n"
            f"CONTENU COMPLET DES FICHIERS DE TEST :\n{tests_complets()}\n\n"
            f"RÉSULTAT DE L'EXÉCUTION DES TESTS :\n{resultat_tests}\n"
            f"{contexte_memoire}"
            f"{contexte_cross}\n\n"
            "Découpe ton verdict en TÂCHES unitaires pour les devs, en terminant par une section "
            "machine-readable, UNE ligne par tâche, séparateur | :\n"
            "## TÂCHES\nT1 | app/... | problème + correction attendue\nT2 | ...\n"
            "Quel est ton verdict ?",
            "le testeur",
        )
        ecrire_etape(f"06b-rapport-tests-tentative-{tentative}.md", texte_testeur, dossier)
        historique.append(texte_testeur)

        if "✅" in texte_testeur:
            for t in lire_board(racine):
                if t["statut"] != "done":
                    changer_statut(racine, t["id"], "done")
            return True

        # Les questions du testeur ne partent PAS à l'humain : elles sont
        # transmises au développeur dans le prompt de chaque tâche.
        questions_testeur = extraire_questions(texte_testeur)

        # Créer / rafraîchir le board depuis le rapport du testeur
        nouvelles = taches_depuis_rapport(texte_testeur)
        if not board and nouvelles:
            ecrire_board(racine, [{**n, "statut": "ready for dev"} for n in nouvelles])
            print(f"📋 Board créé depuis le rapport : {len(nouvelles)} tâches")
        elif nouvelles:
            ids = {t["id"] for t in board}
            for n in nouvelles:
                if n["id"] not in ids:
                    board.append({**n, "statut": "ready for dev"})
            for t in board:
                if t["statut"] in ("in dev", "in test"):
                    t["statut"] = "ready for dev"
            ecrire_board(racine, board)

        # Passe DEV : une tâche = un appel dev dédié (pickup façon Jira)
        for t in lire_board(racine):
            if t["statut"] != "ready for dev":
                continue
            changer_statut(racine, t["id"], "in dev")
            texte_correction = await demander(
                ouvriers.developpeur_rapide,  # corrections unitaires : petit modèle, latence faible
                "CODE COMPLET de app/ (état actuel du disque) :\n"
                f"{code_complet()}\n\n"
                + (f"CARNET DE BORD (déjà essayé, propose autre chose) :\n{memoire}\n\n" if memoire else "")
                + f"RAPPORT DU TESTEUR :\n{texte_testeur}\n\n"
                + (f"QUESTIONS DU TESTEUR (tranche-les dans ta correction, réponds dans ta prose) :\n"
                   f"{questions_testeur}\n\n" if questions_testeur else "")
                + f"## TÂCHE À RÉALISER (UNE SEULE) : {t['id']} | fichier : {t['fichier']} | {t['tache']}\n"
                "Corrige UNIQUEMENT cette tâche. Renvoie uniquement les fichiers modifiés, "
                "chacun COMPLET dans son bloc ```title=...```, précédés d'une section prose "
                "de 3 puces max (## ✅ CHANGEMENTS).",
                f"le développeur (correction {t['id']})",
                essais=2,
                duree_max=DUREE_MAX_CORRECTION,
            )
            ecrire_etape(f"06c-correction-{t['id']}-tentative-{tentative}.md", texte_correction, dossier)
            fichiers = extraire_fichiers(texte_correction)
            if fichiers:
                ecrire_app(fichiers)
            else:
                print(f"   ⚠ aucun fichier livré pour {t['id']}")
            resume_dev = extrait_prose_dev(texte_correction)
            if resume_dev:
                historique.append(f"Correction {t['id']} (résumé) :\n" + resume_dev)
            changer_statut(racine, t["id"], "ready for test")

        # Passe TEST : vérification individuelle de chaque tâche livrée
        for t in lire_board(racine):
            if t["statut"] != "ready for test":
                continue
            changer_statut(racine, t["id"], "in test")
            resultat = lancer_tests()
            verdict = await demander(
                ouvriers.testeur,
                f"Vérifie UNIQUEMENT la tâche {t['id']} : {t['tache']} "
                f"(fichier concerné : {t['fichier']}).\n"
                f"Résultat de l'exécution des tests :\n{resultat[-1500:]}\n\n"
                "La tâche est-elle corrigée ? Termine par ✅ TÂCHE OK ou ❌ TÂCHE KO + la raison en une ligne.",
                f"le testeur (vérif {t['id']})",
            )
            if "✅" in verdict:
                changer_statut(racine, t["id"], "done", f"OK tentative {tentative}")
            else:
                changer_statut(racine, t["id"], "ready for dev",
                               f"KO tentative {tentative} : " + verdict[:120].replace("\n", " "))

        board = lire_board(racine)
        if board and all(t["statut"] == "done" for t in board):
            return True
    return False


# ---------------------------------------------------------------------------
# Mode --iteration : itérer (v2, v3...) sur un code déjà livré et testé
# ---------------------------------------------------------------------------
def assurer_branche(label):
    """Pose la branche git de la version : si elle existe, on s'y met ;
    sinon on la crée automatiquement. Si git est absent ou si le checkout
    échoue (working tree sale, pas un dépôt...), on affiche les commandes
    à taper à la main. Nécessaire parce que run.py pousse la branche
    COURANTE à la gate finale (git push -u origin HEAD)."""
    import shutil
    if shutil.which("git") is None or not (BASE / ".git").exists():
        print(f"\n⚠ git non utilisable ici : crée la branche à la main AVANT la gate finale :")
        print(f'   git -C "{BASE}" checkout -b {label}')
        return

    def git(*args):
        return subprocess.run(["git", "-C", str(BASE), *args],
                              capture_output=True, text=True)

    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        print(f"\n⚠ {BASE} n'est pas un dépôt git : commandes à faire à la main :")
        print(f'   git -C "{BASE}" init')
        print(f'   git -C "{BASE}" checkout -b {label}')
        return
    courante = git("branch", "--show-current").stdout.strip()
    if courante == label:
        print(f"\n[BRANCHE] branche courante = {label} (rien à faire).")
        return
    existe = git("rev-parse", "--verify", "--quiet", f"refs/heads/{label}").returncode == 0
    if existe:
        print(f"\n[BRANCHE] la branche {label} existe déjà : on s'y met (git checkout {label}).")
        r = git("checkout", label)
    else:
        print(f"\n[BRANCHE] création de la branche {label} (git checkout -b {label}).")
        r = git("checkout", "-b", label)
    if r.returncode != 0:
        print("⚠ le checkout a échoué (working tree sale ?) : commandes à faire à la main :")
        if r.stderr.strip():
            print(r.stderr.strip())
        print(f'   git -C "{BASE}" checkout {"-b " if not existe else ""}{label}')
    else:
        print(f"[BRANCHE] OK : branche courante = {git('branch', '--show-current').stdout.strip()}")


async def iteration():
    """Le brief d'itération décrit UNIQUEMENT les deltas par rapport à la
    version livrée ; les analyses v1 restent validées. La PORTÉE déclarée
    dans le brief route le travail : retouche = dev direct, evolution =
    le designer passe AVANT le dev. Chaque version a SON dossier d'audit
    (etapes/v2/...). Relancer la même commande = reprendre (même brief =
    même dossier), comme --reprendre mais implicite."""
    i = sys.argv.index("--iteration")
    chemin = BASE / (sys.argv[i + 1] if len(sys.argv) > i + 1 else "briefs/brief-v2.txt")
    if not chemin.is_file():
        sys.exit(f"Brief d'itération introuvable : {chemin}  (ex. : python usine/run.py --iteration briefs/brief-v2.txt)")
    brief_iter = chemin.read_text(encoding="utf-8")

    # La PORTÉE : déclarée dans le brief (l'acte de réflexion au moment de
    # l'écrire : tu déclares la gravité du changement), demandée à l'humain
    # si absente. Elle route le travail : retouche = dev direct, evolution =
    # le designer passe avant le dev.
    m_portee = re.search(r"PORTEE\s*:\s*(retouche|evolution|évolution)", brief_iter, re.IGNORECASE)
    if m_portee:
        portee = "evolution" if m_portee.group(1).lower().startswith("e") else "retouche"
        print(f"Portée déclarée dans le brief : {portee}")
    else:
        notifier("Le brief ne déclare pas de PORTEE")
        rep = input(
            "\nLe brief ne déclare pas de PORTEE.\n"
            "'e' = evolution (le designer passe avant le dev), "
            "autre chose = retouche (dev direct) : "
        ).strip().lower()
        portee = "evolution" if rep == "e" else "retouche"

    # Le NOM DE VERSION est libre : c'est tout ce qui suit "brief-" dans le
    # nom du fichier de brief (brief-v2.1.txt -> v2.1, brief-test1.txt ->
    # test1). Le dossier d'audit etapes/<nom>/ porte ce nom. SAUF si CE
    # brief a déjà été démarré : on reprend SON dossier (une simple relance
    # ne doit pas recréer un dossier par erreur). Si le nom ne correspond pas
    # au motif brief-*.txt, on retombe sur la numérotation v2, v3...
    m_nom = re.match(r"brief-(.+?)\.txt$", chemin.name)
    if m_nom:
        label = m_nom.group(1)
        dossier = ETAPES / label
        if dossier.exists():
            p_brief = dossier / "brief.txt"
            if p_brief.is_file() and p_brief.read_text(encoding="utf-8") == brief_iter:
                print(f"\n[REPRISE] Ce brief est déjà démarré : on reprend la version {label}.")
            else:
                sys.exit(f"etapes/{label}/ existe déjà avec un AUTRE brief : renomme le fichier "
                         f"(ex. brief-{label}b.txt) pour ne pas écraser l'audit existant.")
        else:
            ecrire_etape("brief.txt", brief_iter, dossier)
    else:
        num = 1
        while True:
            label = f"v{num + 1}"
            dossier = ETAPES / label
            if not dossier.exists():
                ecrire_etape("brief.txt", brief_iter, dossier)
                break
            p_brief = dossier / "brief.txt"
            if p_brief.is_file() and p_brief.read_text(encoding="utf-8") == brief_iter:
                print(f"\n[REPRISE] Ce brief est déjà démarré : on reprend la {label}.")
                break
            num += 1
    print(f"\n[ITÉRATION {label}] portée {portee} | brief : {chemin.name} | audit : etapes/{label}/")

    # La BRANCHE git de la version est posée automatiquement (créée si elle
    # n'existe pas) : run.py pousse la branche courante à la gate finale.
    assurer_branche(label)

    # L'UX validée en v1 (audit fondateur), pour garder la cohérence visuelle
    p_ux = V1 / "04-ux-ui.md"
    ux = p_ux.read_text(encoding="utf-8")[:4000] if p_ux.is_file() else ""

    # Lane EVOLUTION : le designer propose les deltas visuels, AVEC gate
    # humaine. Une décision de design ouverte (icônes, nouvelle section...)
    # se ferme AVANT que le dev code, pas après le push.
    # ET : l'humain valide un RENDU, pas du code. Le designer produit en plus
    # un fichier d'aperçu auto-contenu (00-apercu-design.html) qui est écrit
    # et ouvert dans le navigateur AVANT la gate : c'est CE QU'IL VOIT qui
    # est validé, jamais des paths SVG ni des couleurs en hexadécimal.
    ux_delta = ""
    if portee == "evolution":
        apercu_ouvert = []

        def montrer_apercu(texte):
            """Écrit le(s) fichier(s) d'aperçu livrés sous etapes/ et ouvre
            le principal dans le navigateur juste avant la gate."""
            blocs = {c: t for c, t in extraire_fichiers(texte).items()
                     if c.startswith("etapes/")}
            if not blocs:
                print("\n⚠ Le designer n'a livré aucun fichier d'aperçu : à la gate, "
                      "réponds 'n' et exige-le (un humain ne valide pas du code).")
                return
            ecrire_app(blocs)
            cible = dossier / "00-apercu-design.html"
            if not cible.is_file():
                cible = next((BASE / c for c in blocs if c.endswith(".html")), cible)
            if cible.is_file():
                ouvrir_apercu(cible)
                apercu_ouvert.append(True)

        # Une proposition antérieure (déplacée à la main après un refus ou un
        # arrêt avant la gate) sert de BASE DE TRAVAIL : on ne repart pas
        # d'une page blanche et le design ne dérive pas.
        propositions = sorted(dossier.glob("01-ux-delta-proposition-*.md"))
        anciennes = ""
        if propositions:
            anciennes = ("\n\nPROPOSITION(S) UX DÉJÀ RÉDIGÉE(S) pour CE brief (reprends ce qui "
                         "est bon, corrige le reste, et produis le fichier d'aperçu visuel) :\n"
                         + "\n\n---\n\n".join(p.read_text(encoding="utf-8") for p in propositions))

        # L'inspiration visuelle (assets-inspiration/) : images jointes en
        # base64 au designer + le brief qui va avec (INSPIRATION.md).
        insp_txt, images_insp = charger_inspiration()
        if images_insp:
            print(f"🎨 {len(images_insp)} image(s) d'inspiration jointes au designer.")
            insp_txt = bloc_inspiration(insp_txt)

        ux_delta = await etape(
            ouvriers.designer_ux,
            f"BRIEF DE MODIFICATION (itération {label}) :\n{brief_iter}\n\n"
            + (f"UX/UI VALIDÉE EN V1 (extraits, cohérence à respecter) :\n{ux}\n\n" if ux else "")
            + f"APERÇU DU CODE ACTUEL :\n{apercu_code(6000)}\n\n"
            + anciennes
            + insp_txt
            + "\nVALIDATION VISUELLE OBLIGATOIRE : en plus de ta spécification, produis un\n"
              "FICHIER D'APERÇU autonome dans un bloc\n"
              f"```html title=\"etapes/{label}/00-apercu-design.html\"```\n"
              "(HTML unique, sans dépendance ni JS requis) qui MONTRE tes choix en\n"
              "taille réelle : chaque icône en 44px ET 30px sur fond clair ET sombre,\n"
              "la grille à chaque densité avec de vraies cellules remplies, les palettes\n"
              "en swatches nommés côte à côte, la bande de statistiques maquettée. Ce\n"
              "fichier sera ouvert dans le navigateur de l'humain avant la gate : c'est\n"
              "CE QU'IL VOIT qui sera validé, jamais du code ni des couleurs en\n"
              "hexadécimal.\n\n"
            "Propose UNIQUEMENT les deltas visuels/UX demandés par le brief (pas de refonte "
            "générale) : concept, structure, couleurs, tailles, comportements, assez précis "
            "pour que le développeur code sans ambiguïté. Questions éventuelles : ## ❓ QUESTIONS.",
            "01-ux-delta.md", f"Designer UX ({label})", dossier=dossier, reprendre=True,
            avant_gate=montrer_apercu, duree_max=DUREE_MAX_DEV, images=images_insp,
        )
        # En reprise (01-ux-delta.md réutilisé sans gate), l'aperçu déjà
        # produit est quand même ouvert : l'humain garde sous les yeux ce
        # qu'il a validé pendant que le reste de l'usine avance.
        p_apercu = dossier / "00-apercu-design.html"
        if p_apercu.is_file() and not apercu_ouvert:
            ouvrir_apercu(p_apercu)

    prompt_iter = (
        f"BRIEF DE MODIFICATION (itération {label}) : applique UNIQUEMENT ces deltas, "
        f"ne réécris pas ce qui fonctionne déjà :\n{brief_iter}\n\n"
        + (f"UX/UI VALIDÉE EN V1 (extraits, pour cohérence) :\n{ux}\n\n" if ux else "")
        + (f"DELTAS UX PROPOSÉS PAR LE DESIGNER POUR CE BRIEF (déjà validés par la gate "
           f"humaine) :\n{ux_delta}\n\n" if ux_delta else "")
        + f"CODE ACTUEL COMPLET SUR LE DISQUE :\n{code_complet()}\n\n"
        "Règles : renvoie UNIQUEMENT les fichiers que tu modifies, complets, chacun dans "
        "son bloc ```title=\"app/...\"``` ; les tests existants doivent rester VERTS "
        "(mets-les à jour seulement si un comportement change, en expliquant pourquoi) ; "
        "si cette itération SUPPRIME ou REMPLACE volontairement un comportement, supprime "
        "ou adapte ses tests et liste-les dans ta section ## ✅ CHANGEMENTS sous "
        "'tests retirés/modifiés et pourquoi' (pas de nettoyage de tests en silence) ; "
        "data.json reste la sortie EXACTE de parse_raw ; si tu as des questions : "
        "## ❓ QUESTIONS.\n\n"
        "EN PLUS DU CODE, commence ta réponse par une section PROSE (mémoire pour les "
        "testeurs et développeurs des tours et itérations suivants) :\n"
        "## ✅ CHANGEMENTS\n"
        "- app/... : quoi exactement, et pourquoi (quel delta du brief cela applique)\n"
        "## POURQUOI JE PENSE QUE C'EST BON\n"
        "- quels tests ou quelle vérification te font dire que c'est conforme maintenant."
    )

    # Les assets fournis (assets-input/) : copiés TELS QUELS par
    # l'orchestrateur dans app/assets/, jamais par un agent (le canal de
    # livraison est du texte, une image binaire ne le survit pas).
    assets = copier_assets()
    if assets:
        prompt_iter += ("\n\nASSETS FOURNIS, déjà présents sur le disque (référence-les "
                        "par chemin tel quel, ne les régénère pas en code) : "
                        + ", ".join(assets))

    # Développement. En reprise (relance du même brief), la livraison
    # précédente est RÉUTILISÉE et seuls les fichiers MANQUANTS sont
    # reconstruits à leur dernier état (livraison + corrections 06c-*
    # empilées) : jamais d'écrasement du disque.
    dev_fichier = dossier / "02-developpement.md"
    if dev_fichier.is_file() and len(dev_fichier.read_text(encoding="utf-8")) > 100:
        texte_dev = dev_fichier.read_text(encoding="utf-8")
        print(f"\n[REPRISE] etapes/{label}/02-developpement.md réutilisé.")
        etat_final = extraire_fichiers(texte_dev)
        for p in dossier.glob("06c-correction-*.md"):
            m = NUMERO_TENTATIVE.search(p.name)
            if m:
                etat_final.update(extraire_fichiers(p.read_text(encoding="utf-8")))
        manquants = {c: etat_final[c] for c in etat_final
                     if not (BASE / c).is_file()}
        if manquants:
            print("[REPRISE] fichiers manquants reconstruits à leur dernier état :")
            ecrire_app(manquants)
        else:
            print("[REPRISE] app/ est complet sur le disque : rien n'est écrasé.")
    else:
        texte_dev = await tourner_avec_questions(
            ouvriers.developpeur, prompt_iter, f"le développeur (itération {label})",
            duree_max=DUREE_MAX_DEV)
        ecrire_etape("02-developpement.md", texte_dev, dossier)
        fichiers = extraire_fichiers(texte_dev)
        if not fichiers:
            sys.exit("Le développeur n'a livré aucun fichier (bloc ```title=...) : rien à installer.")
        ecrire_app(fichiers)

    # Boucle de tests FRAÎCHE : rapports et carnet propres à cette itération
    historique_iter = historique_existant("06b-rapport-tests-tentative-*.md", dossier)
    deja = len(historique_iter)
    if deja and "✅" in historique_iter[-1]:
        print("\n[REPRISE] Les tests de cette itération étaient déjà ✅ : boucle sautée.")
        verdict = True
    else:
        if deja:
            print(f"\n[REPRISE] {deja} tentative(s) de cette itération déjà jouée(s) : carnet restauré.")
        # Les résumés prose des corrections 06c déjà jouées rejoignent le carnet :
        # à la relance, le testeur revoit ce que le dev a déjà tenté dans CETTE itération.
        for p in sorted(dossier.glob("06c-correction-*.md")):
            resume = extrait_prose_dev(p.read_text(encoding="utf-8"))
            if resume:
                historique_iter.append(f"Correction du développeur (résumé, {p.name}) :\n" + resume)
        verdict = await cycle_tests_board(historique_iter, deja, dossier)
    if not verdict:
        sys.exit(f"Itération {label} : tests non verts après {MAX_TENTATIVES_TESTS} nouvelles tentatives. "
                 f"Relance pour continuer (chaque relance repart avec {MAX_TENTATIVES_TESTS} essais frais) : "
                 f"python usine/run.py --iteration briefs/{chemin.name}")

    # Gate finale de mise à jour : commit + push chaînés en UNE seule ligne
    # (chaque commande s'exécute dans un shell NEUF : un cd isolé ne persiste
    # pas ; c'est ce piège qui avait créé le dépôt au mauvais endroit en v1).
    # -u origin HEAD : pousse la branche COURANTE, qu'elle s'appelle main,
    # v2.1 ou test1 (la branche de la version est posée automatiquement au
    # lancement de l'itération par assurer_branche()).
    commandes = [f'git -C "{BASE}" add -A && git -C "{BASE}" commit -m "itération {label}" && git -C "{BASE}" push -u origin HEAD']
    verifier_commandes(commandes)
    print("\n" + "=" * 60)
    print(f"[GATE FINALE {label}] Commandes qui vont être exécutées sur TON Mac :")
    print("=" * 60)
    for c in commandes:
        print("  $", c)
    print("\n  💡 Pour VOIR le vrai site avant de pousser (dans un AUTRE terminal) :")
    print("     cd app && python3 -m http.server 8000   →  http://localhost:8000")
    print("     (ouvrir index.html en direct ne marche pas à cause de fetch(data.json) ;")
    print("      Ctrl-C pour arrêter le serveur, puis valide ici)")
    notifier("GATE FINALE itération : commandes à exécuter")
    if input("\n'y' pour exécuter, autre chose pour ne rien exécuter : ").strip().lower() != "y":
        print("Rien n'a été exécuté : le code modifié est dans app/ (committe à la main si besoin).")
        return
    for c in commandes:
        print(f"\n> {c}")
        subprocess.run(c, shell=True)
    print(f"\n🎉 Itération {label} poussée. GitHub Pages redéploiera tout seul (~1 min).")


# ---------------------------------------------------------------------------
# La chaîne de production
# ---------------------------------------------------------------------------
async def main():
    ETAPES.mkdir(exist_ok=True)
    APP.mkdir(exist_ok=True)
    assurer_pytest()

    if RAISON_SONDE:
        print(f"\n⚠ Sonde de liaison inactive : {RAISON_SONDE}")
        print("  (les appels agents fonctionnent quand même si le SDK a la clé ;)")
        print("  Astuce : un export ne vit que dans le terminal où tu l'as tapé.\n")

    # Affiche qui utilise quel cerveau (registre tenu par ouvriers.py)
    print("Cerveaux de l'usine :")
    for nom, modele in ouvriers.REGISTRE.items():
        print(f"   {nom:<20} → {modele}")

    if ITERATION:
        # Mode itération : les analyses v1 sont déjà validées, on va droit
        # au développeur avec le brief de modification + le code complet.
        await iteration()
        return

    brief = (BASE / "briefs" / "brief.txt").read_text(encoding="utf-8")
    ecrire_etape("01-brief.md", brief, V1)
    if REPRENDRE:
        print("\n[REPRISE] Mode reprise : les étapes déjà validées sont réutilisées.")

    # --- ÉTAPE 2 : analyste business ---------------------------------------
    analyse_b = await etape(
        ouvriers.analyste_business,
        f"BRIEF DU CLIENT :\n{brief}\n\nFais l'analyse business.",
        "02-analyse-business.md", "Analyse business", dossier=V1,
    )

    # --- ÉTAPE 3 : analyste technique ---------------------------------------
    analyse_t = await etape(
        ouvriers.analyste_technique,
        f"BRIEF :\n{brief}\n\nANALYSE BUSINESS :\n{analyse_b}\n\n"
        "Fais l'analyse technique.",
        "03-analyse-technique.md", "Analyse technique", dossier=V1,
    )

    # --- ÉTAPE 4 : UX / UI (validation humaine du design) ------------------
    # L'inspiration visuelle (assets-inspiration/) : images jointes en
    # base64 au designer + le brief qui va avec (INSPIRATION.md).
    insp_txt, images_insp = charger_inspiration()
    if images_insp:
        print(f"🎨 {len(images_insp)} image(s) d'inspiration jointes au designer.")
        insp_txt = bloc_inspiration(insp_txt)
    ux = await etape(
        ouvriers.designer_ux,
        f"BRIEF :\n{brief}\n\nANALYSE BUSINESS :\n{analyse_b}\n\n"
        f"ANALYSE TECHNIQUE :\n{analyse_t}\n\n"
        + (insp_txt + "\n\n" if insp_txt else "")
        + "Propose l'UX/UI.",
        "04-ux-ui.md", "UX / UI", dossier=V1, images=images_insp,
    )

    # --- ÉTAPE 5 : chef de projet ------------------------------------------
    plan = await etape(
        ouvriers.chef_de_projet,
        f"BRIEF :\n{brief}\n\nANALYSE BUSINESS :\n{analyse_b}\n\n"
        f"ANALYSE TECHNIQUE :\n{analyse_t}\n\nUX/UI :\n{ux}\n\n"
        "Découpe le travail en tâches pour les développeurs.",
        "05-plan-projet.md", "Plan projet", dossier=V1,
    )
    # Le plan du chef de projet est transformé en board (source des tâches des devs)
    taches_plan = taches_depuis_rapport(plan)
    if taches_plan:
        ecrire_board(V1, [{**t, "statut": "todo"} for t in taches_plan])
        print(f"📋 Board créé depuis le plan : {len(taches_plan)} tâches dans {V1 / BOARD_FICHIER}")

    # --- ÉTAPE 6 : développement, puis boucle de tests ---------------------
    prompt_dev = (
        f"BRIEF :\n{brief}\n\nANALYSE TECHNIQUE :\n{analyse_t}\n\n"
        f"UX/UI :\n{ux}\n\nPLAN :\n{plan}\n\n"
        "Écris tout le code et les tests, selon tes règles de livraison."
    )
    # Les assets fournis (assets-input/) : copiés TELS QUELS par
    # l'orchestrateur dans app/assets/, jamais par un agent (le canal de
    # livraison est du texte, une image binaire ne le survit pas).
    assets = copier_assets()
    if assets:
        prompt_dev += ("\n\nASSETS FOURNIS, déjà présents sur le disque (référence-les "
                       "par chemin tel quel, ne les régénère pas en code) : "
                       + ", ".join(assets))
    texte_dev = None
    if REPRENDRE and (V1 / "06-developpement.md").exists():
        contenu = (V1 / "06-developpement.md").read_text(encoding="utf-8")
        if len(contenu) > 100:
            texte_dev = contenu
            print("\n[REPRISE] etapes/06-developpement.md réutilisé.")
            # ⚠ L'état du DISQUE est la vérité : il contient déjà toutes les
            # corrections livrées pendant les tours précédents. La reprise ne
            # reconstruit que les fichiers MANQUANTS, à leur dernier état
            # connu (livraison d'origine + corrections 06c-* empilées dans
            # l'ordre). Jamais d'écrasement : sinon la reprise remettrait en
            # place les bugs d'origine déjà corrigés.
            etat_final = extraire_fichiers(contenu)
            corrections = []
            for p in V1.glob("06c-correction-*.md"):
                m = NUMERO_TENTATIVE.search(p.name)
                if m:
                    corrections.append((int(m.group(1)), p))
            for _, p in sorted(corrections):
                etat_final.update(extraire_fichiers(p.read_text(encoding="utf-8")))
            manquants = {chemin: etat_final[chemin] for chemin in etat_final
                         if not (BASE / chemin).is_file()}
            if manquants:
                print("[REPRISE] fichiers manquants reconstruits à leur dernier état :")
                ecrire_app(manquants)
            else:
                print("[REPRISE] app/ est complet sur le disque : rien n'est écrasé.")
    if texte_dev is None:
        print("\n" + "▓" * 60 + "\n▓ ÉTAPE : Développement (le plus long)\n" + "▓" * 60)
        texte_dev = await demander(ouvriers.developpeur, prompt_dev, "le développeur",
                                   duree_max=DUREE_MAX_DEV)
        ecrire_etape("06-developpement.md", texte_dev)
        ecrire_app(extraire_fichiers(texte_dev))

    # Le CARNET DE BORD : mémoire des tentatives précédentes.
    # En reprise, on le RESTAURE depuis etapes/ (rapports déjà joués) et la
    # boucle reprend au numéro suivant : plus d'écrasement de la tentative 1.
    historique = historique_existant() if REPRENDRE else []
    deja_jouees = len(historique)
    if deja_jouees:
        print(f"\n[REPRISE] {deja_jouees} tentative(s) de tests déjà jouée(s) : carnet de bord restauré.")

    # Si le dernier rapport restauré dit déjà ✅, la boucle est SAUTÉE :
    # fini les re-exécutions superflues de tentatives déjà vertes.
    if deja_jouees and "✅" in historique[-1]:
        print("\n[REPRISE] Le dernier rapport du testeur était déjà ✅ : boucle de tests sautée.")
        verdict_ok = True
    else:
        # Même mémoire de corrections pour la chaîne v1 : les résumés prose des
        # 06c déjà joués rejoignent le carnet restauré.
        for p in sorted(V1.glob("06c-correction-*.md")):
            resume = extrait_prose_dev(p.read_text(encoding="utf-8"))
            if resume:
                historique.append(f"Correction du développeur (résumé, {p.name}) :\n" + resume)
        verdict_ok = await cycle_tests(historique, deja_jouees, V1)

    if not verdict_ok:
        sys.exit(
            f"Les tests échouent encore après {MAX_TENTATIVES_TESTS} tentatives. Arrêt avant "
            "le déploiement. Pour un cycle neuf : supprime etapes/v1/06b-rapport-tests-tentative-*.md "
            "puis relance python usine/run.py --reprendre, ou élargis le quota avec "
            "export MAX_TENTATIVES=\"5\"."
        )

    # --- ÉTAPE 7 : devops + GATE FINALE ------------------------------------
    plan_deploiement = await etape(
        ouvriers.devops,
        f"BRIEF :\n{brief}\n\nANALYSE TECHNIQUE (environnements envisageables) :\n{analyse_t}\n\n"
        f"CODE SUR LE DISQUE (aperçu) :\n{apercu_code(4000)}\n\n"
        f"OUTILS RÉELLEMENT INSTALLÉS SUR CE MAC (vérification automatique à cet instant) :\n"
        f"{outils_disponibles()}\n\n"
        "IMPORTANT : ne propose QUE des commandes exécutables avec les outils listés OUI. "
        "Pour un outil NON, donne soit son étape d'installation, soit l'alternative en "
        "navigateur web (créer le dépôt sur github.com et déposer les fichiers par "
        "glisser-déposer, par exemple), sans supposer qu'il existe.\n\n"
        "Format de sortie OBLIGATOIRE : TOUTES les commandes à exécuter sur le Mac, dans "
        "l'ordre d'exécution, dans UN SEUL bloc bash ; quand des commandes dépendent d'un "
        "même dossier, chaîne-les avec && sur la MÊME ligne (un cd ne persiste PAS entre "
        "deux lignes : chaque ligne s'exécute dans un shell neuf). Les étapes "
        "d'installation, alternatives navigateur et itérations futures : en TEXTE hors "
        "du bloc bash, jamais en commandes.\n\n"
        "Prépare le plan de déploiement.",
        "07-plan-deploiement.md", "Plan de déploiement", dossier=V1,
    )

    commandes = extraire_commandes(plan_deploiement)
    verifier_commandes(commandes)
    print("\n" + "=" * 60)
    print("[GATE FINALE] Commandes qui vont être exécutées sur TON Mac :")
    print("=" * 60)
    for c in commandes:
        print("  $", c)
    notifier("GATE FINALE : commandes à exécuter")
    if input("\n'y' pour exécuter, autre chose pour ne rien exécuter : ").strip().lower() != "y":
        print("Rien n'a été exécuté. Le plan est dans etapes/07-plan-deploiement.md")
        return

    for c in commandes:
        print(f"\n> {c}")
        subprocess.run(c, shell=True)

    print("\n🎉 Chaîne terminée. Tous les artefacts sont dans etapes/ et app/.")


if __name__ == "__main__":
    asyncio.run(main())
