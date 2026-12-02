"""Tests v2.1 — correctifs : heatmap affichée, légende réparée, couverture classes HTML -> CSS.

Lancer :  pip install -r app/requirements.txt && python -m pytest app/ -q
"""
import os
import re

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # racine de app/ (tests/ est un sous-dossier)
with open(os.path.join(APP, "index.html"), encoding="utf-8") as f:
    HTML = f.read()
with open(os.path.join(APP, "styles.css"), encoding="utf-8") as f:
    CSS = f.read()
_js_dir = os.path.join(APP, "js")
JS = "\n".join(open(os.path.join(_js_dir, f), encoding="utf-8").read()
               for f in sorted(os.listdir(_js_dir)) if f.endswith(".js"))


def _classes_html():
    """Toutes les classes utilisées dans un attribut class="..." de index.html."""
    out = set()
    for attr in re.findall(r'class="([^"]*)"', HTML):
        out.update(attr.split())
    return out


def _classes_css():
    """Tous les sélecteurs de classe définis dans styles.css (commentaires exclus)."""
    css = re.sub(r"/\\*.*?\\*/", "", CSS, flags=re.S)
    return set(re.findall(r"\.([A-Za-z_][A-Za-z0-9_-]*)", css))


# ---------- delta 2 : légende (icônes SVG géantes) ----------

def test_classe_licon_uniformisee():
    # cause racine : <svg class="licon"> n'avait aucune règle CSS -> SVG à la taille par défaut
    assert "licon" not in HTML
    assert 'class="icon"' in HTML


def test_regles_legende_presentes_dans_le_css():
    css = re.sub(r"/\\*.*?\\*/", "", CSS, flags=re.S)
    assert re.search(r"\.legend\s*\{", css)
    assert re.search(r"\.legend \.item", css)
    assert re.search(r"\.legend \.icon\s*\{", css)  # taille des SVG de la légende


def test_toutes_les_classes_du_html_ont_une_regle_dans_le_css():
    manquantes = sorted(_classes_html() - _classes_css())
    assert not manquantes, (
        "classes utilisées dans index.html sans aucune règle dans styles.css : "
        + ", ".join(manquantes)
    )


def test_legende_utilise_les_icones_svg_dimensionnes():
    for ref in ("#i-n1", "#i-n2", "#i-n3", "#i-tl", "#i-tc"):
        assert f'<svg class="icon" aria-hidden="true"><use href="{ref}"/></svg>' in HTML, ref


# ---------- delta 1 : la heatmap s'affiche (le script fonctionne) ----------

def test_year_view_debloquee_par_le_js():
    # v2.1 : #year-view gardait l'attribut hidden -> aucune heatmap (display:none !important)
    assert re.search(r"view\.hidden\s*=\s*false", JS)


def test_section_chargement_pilotee_par_showskeleton():
    assert "$('#state-loading')" in JS  # toute la section, pas seulement #skeleton


def test_erreur_ne_ecrase_pas_le_bouton_reessayer():
    m = re.search(r"function showError\(err\) \{(.*?)\n\}", JS, re.S)
    assert m, "showError introuvable"
    assert "textContent" not in m.group(1)  # ne remplace plus le contenu de la section
    assert "$('#error-detail')" in JS
    assert 'id="btn-retry"' in HTML
    assert "$('#btn-retry')" in JS  # bouton « Réessayer » câblé


def test_tous_les_ids_references_par_le_js_existent_dans_le_html():
    # v2.1 : #palette-btn / #palette-label n'existaient pas (vrais ids : #palette-button / #palette-name)
    ids_js = set(re.findall(r"\$\('#([A-Za-z0-9_-]+)'", JS))
    ids_html = set(re.findall(r'id="([^"]+)"', HTML))
    manquants = sorted(ids_js - ids_html)
    assert not manquants, f"ids dans js/ absents de index.html : {manquants}"


def test_annee_de_l_url_et_etat_vide():
    assert "URLSearchParams" in JS and "location.search" in JS
    assert "showEmpty(true, urlYear)" in JS
    assert 'id="state-empty"' in HTML and 'id="empty-year"' in HTML
