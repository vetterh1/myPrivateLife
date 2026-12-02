Confirmé : les anciennes regex (double backslash) ne matchent jamais, les corrigées matchent. Je renvoie uniquement le fichier modifié, complet :

```python title="app/test_v2.py"
"""Tests pytest myPrivateLife v2 : deltas de l'itération 2 (icônes SVG, densités, stats, palettes).

Lancer :  pip install -r app/requirements.txt && python -m pytest app/ -q
"""
import json
import os
import re

APP = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(APP, "data.json"), encoding="utf-8") as f:
    DATA = json.load(f)
with open(os.path.join(APP, "index.html"), encoding="utf-8") as f:
    HTML = f.read()
with open(os.path.join(APP, "styles.css"), encoding="utf-8") as f:
    CSS = f.read()
with open(os.path.join(APP, "app.js"), encoding="utf-8") as f:
    JS = f.read()


# ---------- delta 1 : icônes SVG inline ----------

def test_symboles_svg_definis_dans_index():
    for sym in ("i-n1", "i-n2", "i-n3", "i-tl", "i-tc"):
        assert f'id="{sym}"' in HTML, sym
    assert 'id="star"' in HTML  # path étoile réutilisé par <use>


def test_aucune_dependance_externe_icone():
    low = HTML.lower()
    assert "font-awesome" not in low and "material-icons" not in low
    assert "<svg" in HTML and 'width="0"' in HTML  # bloc defs caché


def test_js_injecte_les_icones_et_garde_aria_label():
    assert "iconSvg" in JS and '<use href="#' in JS
    assert "setAttribute('aria-label'" in JS
    assert "note ${ev.note} sur 3" in JS  # note en toutes lettres pour l'accessibilité
    assert "LABEL_ICON = { tl:" in JS and "tc:" in JS  # poing tl / main ouverte tc


def test_legend_utilise_les_icones():
    for ref in ("#i-n1", "#i-n2", "#i-n3", "#i-tl", "#i-tc"):
        assert f'<use href="{ref}"/>' in HTML, ref


# ---------- delta 2 : les 3 densités ----------

def test_trois_densites_dans_css():
    for d in ("ultra", "compact", "medium"):
        assert f'main[data-density="{d}"]' in CSS, d
    assert "--cell:" in CSS and "--rad:" in CSS


def test_deux_premieres_densites_sans_bords_arrondis():
    assert re.search(r'main\[data-density="ultra"\]\s*\{[^}]*--rad:\s*0', CSS)
    assert re.search(r'main\[data-density="compact"\]\s*\{[^}]*--rad:\s*0', CSS)
    assert re.search(r'main\[data-density="medium"\]\s*\{[^}]*--rad:\s*3px', CSS)


def test_plus_de_numero_de_jour():
    assert "className = 'd'" not in JS
    assert not re.search(r"\.cell \.d\b", CSS)


def test_densite_persistee_et_defaut_compacte():
    assert "myprivatelife-density" in JS and "localStorage" in JS
    assert "DENSITIES = ['ultra', 'compact', 'medium']" in JS
    assert 'data-density="compact"' in HTML  # défaut aussi côté HTML


def test_boutons_densite_dans_header():
    for d in ("ultra", "compact", "medium"):
        assert f'data-density-value="{d}"' in HTML, d


# ---------- delta 3 : bande de statistiques ----------

def test_bande_stats_presente_et_vide_cote_html():
    m = re.search(r'<section id="stats"[^>]*>', HTML)
    assert m and 'aria-label="Statistiques' in m.group(0)
    # rien de codé en dur dans le HTML : la section est remplie par JS
    body = HTML.split('id="stats"', 1)[1].split("</section>", 1)[0]
    assert "<b>" not in body


def test_stats_calculees_depuis_data_json():
    assert "computeStats" in JS and "renderStats" in JS
    assert "state.data[year]" in JS


def test_valeurs_stats_2026_attendues():
    # même calcul que computeStats côté JS, rejoué ici en Python sur data.json
    events = DATA["2026"]["events"]
    notes = {1: 0, 2: 0, 3: 0}
    per_month = [0] * 12
    for k, ev in events.items():
        notes[ev["note"]] += 1
        per_month[int(k[:2]) - 1] += 1
    best = 0
    for i in range(1, 12):
        if per_month[i] > per_month[best]:
            best = i  # ex-aequo : premier mois
    assert len(events) == 102
    assert notes == {1: 0, 2: 90, 3: 12}
    assert len(DATA["2026"]["periods"]) == 13
    assert best == 4 and per_month[best] == 12  # mai (12), juillet aussi à 12 -> mai gagne


# ---------- delta 4 : les 10 palettes ----------

def test_10_palettes_dans_js():
    m = re.search(r"const PALETTES = \[(.*?)\];", JS, re.S)
    assert m
    assert len(re.findall(r"name: '", m.group(1))) == 10
    # chaque palette a un accent A et un accent B, chacun en clair + sombre
    assert len(re.findall(r"a: \{ light: '(#[0-9A-Fa-f]{6})', dark: '(#[0-9A-Fa-f]{6})' \}", m.group(1))) == 10
    assert len(re.findall(r"b: \{ light: '(#[0-9A-Fa-f]{6})', dark: '(#[0-9A-Fa-f]{6})' \}", m.group(1))) == 10


def test_palette_1_identique_couleurs_v1():
    assert "'#6366F1', dark: '#818CF8'" in JS  # accent A v1
    assert "'#F59E0B', dark: '#FBBF24'" in JS  # accent B v1


def test_dropdown_palette_accessible():
    assert 'aria-haspopup="listbox"' in HTML
    assert 'role="listbox"' in HTML
    assert "setAttribute('role', 'option')" in JS
    assert "aria-selected" in JS
    assert "ArrowDown" in JS and "ArrowUp" in JS and "Enter" in JS and "Escape" in JS


def test_palette_persistee_localstorage():
    assert "myprivatelife-palette" in JS and "localStorage" in JS
    assert "--accent-a" in JS and "--accent-b" in JS  # posés sur :root selon thème résolu


# ---------- contrats v1 préservés ----------

def test_contrats_v1_toujours_la():
    for token in ('id="skeleton"', 'id="state-error"', 'id="state-empty"', 'id="year-view"',
                  'id="tooltip"', 'aria-label="Légende"', 'id="year-tabs"', 'id="counters"',
                  'data-theme-value="light"', 'data-theme-value="system"', 'data-theme-value="dark"',
                  'href="styles.css"', 'src="app.js"', 'type="module"'):
        assert token in HTML, token
    assert "loadJson('config.json')" in JS and "loadJson('data.json')" in JS
    assert "annee" in JS and "localStorage" in JS and "aria-label" in JS
    assert '[data-theme="dark"]' in CSS and "prefers-reduced-motion" in CSS and ".cell.in-period" in CSS
```

**Cause racine corrigée** : dans `test_deux_premieres_densites_sans_bords_arrondis`, `test_plus_de_numero_de_jour` et `test_10_palettes_dans_js`, les raw strings contenaient `\\[`, `\\s`, `\\{`… — un double backslash en raw string fait chercher un backslash **littéral**, donc les regex ne pouvaient jamais matcher le CSS/JS (pourtant conformes, comme confirmé). Remplacement par des backslashes simples (`\[`, `\s`, `\{`, `\b`). Aucun autre fichier touché : `styles.css` et `app.js` étaient déjà corrects.

## ✅ PRÊT