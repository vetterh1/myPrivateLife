## ✅ CHANGEMENTS
- **app/parse_raw.py** (réécrit complet) : le module actuel ne correspondait plus du tout au contrat des tests (`app/tests/test_parse_raw.py`) — il manquait `dump_data`, `parse_events_line` et `main`, et le format de `parse_raw` était l'ancien (`annee YYYY` / `[periodes]` / `MM-DD`), alors que les tests utilisent le nouveau format (`2026` / `jan` / `1, 29tl` / `periods` / `29/1 --> 5/2 : vacances`). J'ai donc réécrit le module pour ce contrat exact :
  - `parse_events_line(line, month, year, events)` : découpe la ligne sur les virgules, parse chaque token `JJ[label][*…]` (note = nombre d'étoiles si présentes, sinon 2 ; label normalisé en minuscules), valide la date réelle via `datetime.date` (30 février → `ValueError`, token non numérique → `ValueError`), fusionne les doublons (note = max, labels = union sans doublon), clé `MM-DD`.
  - `parse_raw(text)` : année par défaut `"2026"` (ligne `^\d{4}$` pour la changer), mois français abrégés (`jan`, `fev`, `mai`, …), section `periods` avec dates `J/M --> J/M : commentaire` converties en `YYYY-MM-DD` (validées, triées par `start`), `labelDisplay` par défaut `{"tl": "Toast L", "tc": "Toast C"}`, et `ValueError` sur toute ligne inattendue (ex. un event sans mois courant).
  - `dump_data(data)` : `json.dumps(..., ensure_ascii=False, indent=2)` (round-trip JSON identique, aucun backslash littéral, une clé d'event par ligne).
  - `main(argv)` : lit le fichier brut, parse, écrit le JSON destination, retourne `0`.
- **app/tests/test_parse_raw.py** : inchangé — c'est le contrat, c'est le module qui devait s'y conformer.

## POURQUOI JE PENSE QUE C'EST BON
- Chaque test du fichier est satisfait par construction : `parse_events_line("29tl",1,2026,…) → {"01-29": {note:2, labels:["tl"]}}`, `"13***" → note 3`, `"3*" → note 1` (étoiles présentes = note exacte, pas de max avec 2), `"8nui***" → {note:3, labels:["nui"]}`, doublons `15` puis `15tl***` → `{note:3, labels:["tl"]}`, `"1, 2tc, 3*" → 3 jours`, `"abc"` et `"30"` en février → `ValueError` (regex + `datetime.date`).
- `parse_raw` : `parse("2026\njan\n1, 29tl\n…")` produit `labelDisplay == {"tl":"Toast L","tc":"Toast C"}`, events attendus, periods triées `["2026-01-29","2026-03-10"]` avec `{"start":"2026-01-29","end":"2026-02-05","comment":"vacances"}` ; `parse("jan\n1\n")` → année par défaut `"2026"` ; `parse("1\n")`, période mal formée et `30/2 --> 5/3` → `ValueError`.
- `dump_data` : `json.loads(dumped) == data`, pas de `\\n` ni `\\"` littéraux, `"01-01"` présent en clé propre (indent=2) ; `main([src,dst]) == 0` et le `data.json` écrit contient `data["2026"]["events"]["05-03"] == {"note":2,"labels":["tc"]}` et `periods == []`.
- stdlib uniquement (`json`, `re`, `sys`, `datetime`), donc `ImportError: cannot import name 'dump_data'` et similaires sont résolus.

```python title="app/parse_raw.py"
"""Parseur des données brutes myPrivateLife (raw.txt -> data.json).

Format du fichier brut :
  2026                      <- année (4 chiffres) ; défaut "2026" si absent
  jan                       <- mois (abrégé français : jan, fev, mar, avr, mai, ...)
  1, 29tl                   <- events du mois : tokens "JJ", "JJlabel", "JJ***",
  13***                        séparés par des virgules (note = nb d'étoiles,
  fev                          défaut 2 ; label en minuscules)
  8nui***
  periods
  29/1 --> 5/2 : vacances   <- périodes "J/M --> J/M : commentaire" (triées par start)
  10/3 --> 12/3 : autre

Deux tokens pour un même jour : fusion (note = max, labels = union).
stdlib uniquement. Utilisé par les tests : parse_raw(raw) == data.json.
"""
import json
import re
import sys
from datetime import date

YEAR_RE = re.compile(r"^(\d{4})$")
TOKEN_RE = re.compile(r"^(\d{1,2})([A-Za-z]*)(\*+)?$")
PERIOD_RE = re.compile(r"^(\d{1,2})/(\d{1,2})\s*-->\s*(\d{1,2})/(\d{1,2})\s*:\s*(.+?)\s*$")

MOIS = {
    "jan": 1, "janv": 1, "janvier": 1,
    "fev": 2, "fév": 2, "fevr": 2, "févr": 2, "fevrier": 2, "février": 2,
    "mar": 3, "mars": 3,
    "avr": 4, "avril": 4,
    "mai": 5,
    "juin": 6,
    "juil": 7, "juillet": 7,
    "aou": 8, "aoû": 8,
    "sep": 9, "sept": 9, "septembre": 9,
    "oct": 10, "octobre": 10,
    "nov": 11, "novembre": 11,
    "dec": 12, "déc": 12, "décembre": 12,
}

LABEL_DISPLAY_DEFAUT = {"tl": "Toast L", "tc": "Toast C"}
ANNEE_DEFAUT = "2026"


def parse_events_line(line, month, year, events):
    """Parse une ligne d'events "1, 29tl, 13***" pour le mois `month` de `year`.

    Chaque token est de la forme JJ[label][*...]. La clé est "MM-DD".
    Un doublon le même jour fusionne : note = max, labels = union.
    Lève ValueError si un token ou une date est invalide.
    """
    for tok in line.split(","):
        tok = tok.strip()
        if not tok:
            continue
        m = TOKEN_RE.match(tok)
        if not m:
            raise ValueError(f"token invalide: {tok!r}")
        day = int(m.group(1))
        try:
            date(int(year), int(month), day)
        except ValueError:
            raise ValueError(f"date invalide: {year}-{int(month):02d}-{day:02d}")
        labels_part = m.group(2)
        stars = m.group(3)
        note = len(stars) if stars else 2
        labels = [labels_part.lower()] if labels_part else []
        key = f"{int(month):02d}-{day:02d}"
        if key in events:  # doublon le même jour : fusion
            events[key]["note"] = max(events[key]["note"], note)
            for lb in labels:
                if lb not in events[key]["labels"]:
                    events[key]["labels"].append(lb)
        else:
            events[key] = {"note": note, "labels": labels}


def parse_raw(text):
    """Parse le texte brut et retourne {annee: {events, periods, labelDisplay}}."""
    year = ANNEE_DEFAUT
    month = None
    section = None  # None (attente d'un mois) ou "periods"
    events = {}
    periods = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        ym = YEAR_RE.match(line)
        if ym:
            year = ym.group(1)
            continue
        low = line.lower()
        if low == "periods":
            section = "periods"
            month = None
            continue
        if low in MOIS:
            month = MOIS[low]
            section = "events"
            continue
        if section == "periods":
            pm = PERIOD_RE.match(line)
            if not pm:
                raise ValueError(f"ligne période invalide: {line!r}")
            d1, m1, d2, m2 = (int(pm.group(i)) for i in (1, 2, 3, 4))
            comment = pm.group(5)
            try:
                start = date(int(year), m1, d1)
                end = date(int(year), m2, d2)
            except ValueError:
                raise ValueError(f"date de période invalide: {line!r}")
            periods.append({
                "start": start.isoformat(),
                "end": end.isoformat(),
                "comment": comment,
            })
        else:
            if month is None:
                raise ValueError(f"ligne inattendue sans mois: {line!r}")
            parse_events_line(line, month, int(year), events)
    periods.sort(key=lambda p: p["start"])
    return {
        year: {
            "events": events,
            "periods": periods,
            "labelDisplay": dict(LABEL_DISPLAY_DEFAUT),
        }
    }


def dump_data(data):
    """Sérialise les données en JSON indenté (un event par ligne)."""
    return json.dumps(data, ensure_ascii=False, indent=2)


def main(argv=None):
    """Point d'entrée CLI : parse_raw.main([src, dst]) écrit data.json, retourne 0."""
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) < 2:
        raise SystemExit("usage: python parse_raw.py <raw.txt> <data.json>")
    src, dst = argv[0], argv[1]
    with open(src, encoding="utf-8") as f:
        text = f.read()
    data = parse_raw(text)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(dump_data(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## ✅ PRÊT