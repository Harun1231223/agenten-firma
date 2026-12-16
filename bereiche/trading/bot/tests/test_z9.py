"""Z9 (2026-12-16): weitere Schulden-Tags (Oracle, ADI) nur als Maximum, nie lockerer als vor Z9."""
import os

import pytest

from tradingbot import edgar
from tradingbot.edgar import _schulden_wert, hat_belastbare_langfrist_angabe, hat_langfrist_angabe

MRD = 1e9


def test_oracle_10k_2020_gesamt_tag_und_notes_payable():
    w = {"LongTermNotesPayable": 69.226 * MRD, "NotesPayableCurrent": 2.371 * MRD, "DebtCurrent": 2.371 * MRD,
         "DebtLongtermAndShorttermCombinedAmount": 71.597 * MRD}
    wert, lang = _schulden_wert(w)
    assert wert >= 71.5 * MRD
    assert wert == pytest.approx(71.597 * MRD)         # Maximum, nicht 71,6 + 71,6 oder 69,2 + 2,4 + 71,6
    assert lang is False                                # Langfrist-Flag bleibt nach den alten Tags (Z1)


def test_adi_unsecured_long_term_debt_plus_debt_current():
    wert, _ = _schulden_wert({"UnsecuredLongTermDebt": 4.745 * MRD, "DebtCurrent": 0.748 * MRD})
    assert wert == pytest.approx(5.493 * MRD)


def test_nie_addiert_und_nie_kleiner_als_vor_z9():
    alt = {"LongTermDebt": 10 * MRD, "DebtCurrent": 1 * MRD}
    wert_alt, _ = _schulden_wert(alt)
    mit = {**alt, "DebtLongtermAndShorttermCombinedAmount": 5 * MRD, "DebtInstrumentCarryingAmount": 3 * MRD}
    wert_neu, _ = _schulden_wert(mit)
    assert wert_neu == wert_alt == 11 * MRD             # kleinere Z9-Angaben aendern nichts, grosse nur als Maximum
    gross = {**alt, "DebtLongtermAndShorttermCombinedAmount": 40 * MRD}
    assert _schulden_wert(gross)[0] == 40 * MRD


def test_nur_z9_tags_ohne_alte_angabe_bleibt_unbekannt():
    """Nie lockerer: Was vor Z9 'keine Angabe' war, bleibt None (CDNS, TWLO)."""
    assert _schulden_wert({"UnsecuredLongTermDebt": 0.3 * MRD})[0] is None
    assert _schulden_wert({"DebtInstrumentCarryingAmount": 7 * MRD})[0] is None


def test_belastbare_langfrist_angabe_ohne_teilpapier_tag():
    assert not hat_belastbare_langfrist_angabe({"DebtInstrumentCarryingAmount": 7 * MRD, "NotesPayableCurrent": 1.0})
    assert hat_langfrist_angabe({"DebtInstrumentCarryingAmount": 7 * MRD})              # zaehlt nur fuer die Vorgeschichte
    assert hat_belastbare_langfrist_angabe({"LongTermNotesPayable": 1.0})
    assert hat_belastbare_langfrist_angabe({"DebtLongtermAndShorttermCombinedAmount": 1.0})


def _facts(einreichungen):
    """einreichungen: Liste (accn, filed, end, {tag: wert}). Umsatz ist immer dabei."""
    gaap = {"Revenues": {"units": {"USD": []}}}
    for accn, filed, end, tags in einreichungen:
        gaap["Revenues"]["units"]["USD"].append({"accn": accn, "filed": filed, "form": "10-K", "start": "2019-06-01",
                                                  "end": end, "val": 40 * MRD})
        for t, v in tags.items():
            gaap.setdefault(t, {"units": {"USD": []}})["units"]["USD"].append(
                {"accn": accn, "filed": filed, "form": "10-K", "end": end, "val": v})
    return {"facts": {"us-gaap": gaap}}


def test_teilpapier_tag_macht_spaetere_einreichung_nicht_bekannt():
    """ORCL-Fall 2022-12: eine fruehere Einreichung hatte Langfrist-Tags, die spaetere nur ein Teilpapier (7 Mrd. von ~90):
    die Schuld bleibt unbekannt (None), sie wird nicht mit 7 Mrd. 'erlaubt'."""
    j = _facts([("a1", "2019-06-21", "2019-05-31", {"LongTermDebt": 50 * MRD}),
                ("a2", "2022-12-13", "2022-11-30", {"DebtInstrumentCarryingAmount": 7 * MRD, "NotesPayableCurrent": 9 * MRD})])
    daten = edgar.parse_companyfacts("XXX", j)
    assert daten[0].zinsschulden == 50 * MRD
    assert daten[1].zinsschulden is None


def test_oracle_zehn_k_mit_z9_tags_wird_bekannt_und_gross():
    j = _facts([("a1", "2020-06-22", "2020-05-31",
                 {"LongTermNotesPayable": 69.226 * MRD, "NotesPayableCurrent": 2.371 * MRD, "DebtCurrent": 2.371 * MRD,
                  "DebtLongtermAndShorttermCombinedAmount": 71.597 * MRD})])
    d = edgar.parse_companyfacts("XXX", j)[0]
    assert d.zinsschulden == pytest.approx(71.597 * MRD)


# ---- Nachweis gegen die echten Dateien (nur wenn vorhanden; sonst uebersprungen)
from z9_nachweis import ALT, NEU, pruefe  # noqa: E402


@pytest.mark.skipif(not (os.path.exists(ALT) and os.path.exists(NEU)), reason="echte Halal-Dateien nicht vorhanden")
def test_nachweis_orcl_nicht_erlaubt_und_nichts_lockerer():
    r = pruefe(NEU, ALT)
    assert r["ok"], r["fehler"]
    assert r["einreichungen_lockerer"] == 0 and r["tage_lockerer"] == 0
    assert sum(r["orcl_erlaubte_tage_2019_2022"].values()) == 0
