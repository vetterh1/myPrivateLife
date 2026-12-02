import json

import pytest

import parse_raw
from parse_raw import dump_data, parse_events_line
from parse_raw import parse_raw as parse


# ---------- parse_events_line : tokens ----------

def test_token_avec_label_sans_etoile_note_2():
    events = {}
    parse_events_line("29tl", 1, 2026, events)
    assert events == {"01-29": {"note": 2, "labels": ["tl"]}}


def test_token_etoiles_note_3():
    events = {}
    parse_events_line("13***", 1, 2026, events)
    assert events["01-13"] == {"note": 3, "labels": []}


def test_token_label_et_etoiles():
    events = {}
    parse_events_line("8nui***", 3, 2026, events)
    assert events["03-08"] == {"note": 3, "labels": ["nui"]}


def test_token_une_etoile_note_1():
    events = {}
    parse_events_line("3*", 2, 2026, events)
    assert events["02-03"]["note"] == 1


def test_casse_normalisee_en_minuscules():
    events = {}
    parse_events_line("23TL", 6, 2026, events)
    assert events["06-23"] == {"note": 2, "labels": ["tl"]}


def test_doublon_meme_jour_labels_agreges_note_max():
    events = {}
    parse_events_line("15", 5, 2026, events)
    parse_events_line("15tl***", 5, 2026, events)
    assert events["05-15"] == {"note": 3, "labels": ["tl"]}


def test_doublon_ne_reecrit_pas_le_label():
    events = {}
    parse_events_line("15tl", 5, 2026, events)
    parse_events_line("15tl", 5, 2026, events)
    assert events["05-15"]["labels"] == ["tl"]


def test_plusieurs_tokens_separes_par_virgules():
    events = {}
    parse_events_line("1, 2tc, 3*", 2, 2026, events)
    assert events["02-01"] == {"note": 2, "labels": []}
    assert events["02-02"] == {"note": 2, "labels": ["tc"]}
    assert events["02-03"] == {"note": 1, "labels": []}


def test_token_invalide_leve_erreur():
    with pytest.raises(ValueError):
        parse_events_line("abc", 1, 2026, {})


def test_date_invalide_leve_erreur():
    with pytest.raises(ValueError):
        parse_events_line("30", 2, 2026, {})  # 30 février n'existe pas


# ---------- parse_raw : structure complète ----------

def test_parse_raw_complet_avec_periods_triees():
    text = (
        "2026\n"
        "jan\n"
        "1, 29tl\n"
        "13***\n"
        "fev\n"
        "8nui***\n"
        "periods\n"
        "29/1 --> 5/2 : vacances\n"
        "10/3 --> 12/3 : autre\n"
    )
    data = parse(text)
    assert list(data.keys()) == ["2026"]
    y = data["2026"]
    assert y["labelDisplay"] == {"tl": "Toast L", "tc": "Toast C"}
    assert y["events"]["01-01"] == {"note": 2, "labels": []}
    assert y["events"]["01-29"] == {"note": 2, "labels": ["tl"]}
    assert y["events"]["01-13"] == {"note": 3, "labels": []}
    assert y["events"]["02-08"] == {"note": 3, "labels": ["nui"]}
    assert [p["start"] for p in y["periods"]] == ["2026-01-29", "2026-03-10"]
    assert y["periods"][0] == {
        "start": "2026-01-29",
        "end": "2026-02-05",
        "comment": "vacances",
    }


def test_parse_raw_annee_par_defaut_2026():
    data = parse("jan\n1\n")
    assert list(data.keys()) == ["2026"]


def test_parse_raw_ligne_inattendue_sans_mois():
    with pytest.raises(ValueError):
        parse("1\n")


def test_parse_raw_periode_invalide():
    with pytest.raises(ValueError):
        parse("2026\nperiods\npas une periode\n")


def test_parse_raw_date_periode_invalide():
    with pytest.raises(ValueError):
        parse("2026\nperiods\n30/2 --> 5/3 : x\n")


# ---------- dump_data ----------

def test_dump_data_round_trip_json_identique():
    data = parse("2026\njan\n1tl, 13***\nperiods\n29/1 --> 5/2 : vacances\n")
    dumped = dump_data(data)
    assert json.loads(dumped) == data


def test_dump_data_aucun_backslash_litteral():
    dumped = dump_data(parse("2026\njan\n1\n"))
    assert "\\n" not in dumped
    assert '\\"' not in dumped


def test_dump_data_un_event_par_ligne():
    dumped = dump_data(parse("2026\njan\n1, 2\n"))
    assert '"01-01"' in dumped
    assert '"01-02"' in dumped


# ---------- main ----------

def test_main_ecrit_un_data_json_valide(tmp_path):
    src = tmp_path / "raw.txt"
    dst = tmp_path / "data.json"
    src.write_text("2026\nmai\n3tc\n", encoding="utf-8")
    assert parse_raw.main([str(src), str(dst)]) == 0
    data = json.loads(dst.read_text(encoding="utf-8"))
    assert data["2026"]["events"]["05-03"] == {"note": 2, "labels": ["tc"]}
    assert data["2026"]["periods"] == []
