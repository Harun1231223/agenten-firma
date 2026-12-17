"""Macht aus stufe0-ergebnis.json Markdown-Tabellen (stufe0-tabellen.md). Nur Zaehlwerte, keine Renditen."""
import json
from pathlib import Path

AUS = Path(r"D:\Firma\trading-daten\sp500\stufe0")
e = json.loads((AUS / "stufe0-ergebnis.json").read_text(encoding="utf-8"))
z = []
p = lambda x, n=1: "-" if x is None else f"{100 * x:.{n}f} %"  # noqa: E731
g = e["gesamt"]
z.append("### Tabelle 1: Auswahlmenge je Halbjahr (Termine ab 2018-07-19, Stand Schluss K-1)\n")
z.append("| Halbjahr | Termine | Median | Minimum | Datum des Minimums | < 25 | < 30 | Minimum K-2 |\n|---|---|---|---|---|---|---|---|")
for h, b in e["je_halbjahr"].items():
    z.append(f"| {h} | {b['termine']} | {b['median']:g} | {b['min']} | {b['min_datum']} | {b['unter_25']} | {b['unter_30']} | {b['n2_min']} |")
z.append(f"| **alle** | {g['termine']} | **{g['median']:g}** | **{g['min']}** | {g['min_datum']} | {g['unter_25']} | {g['unter_30']} | {g['n2_min']} |\n")
z.append("### Tabelle 2: Q-Abdeckung innerhalb der Auswahlmenge (Anteil der Aktien-Termin-Paare mit Q)\n")
z.append("| Halbjahr | Abdeckung | schlechtester Termin | Abdeckung, falls 460 Tage ab Periodenende gezaehlt |\n|---|---|---|---|")
for h, b in e["je_halbjahr"].items():
    z.append(f"| {h} | {p(b['q_abdeckung'])} | {p(b['q_abdeckung_termin_min'])} | {p(b['q_abdeckung_ab_periodenende'])} |")
z.append(f"| **alle** | **{p(g['q_abdeckung'])}** | {p(g['q_abdeckung_termin_min'])} | {p(g['q_abdeckung_ab_periodenende'])} |\n")
z.append("Gruende fuer fehlendes Q (alle Termine, Aktien-Termin-Paare): " + ", ".join(f"{k} {v}" for k, v in e["q_gruende_gesamt"].items()) + "\n")
z.append("### Tabelle 3: Bezahlbarkeit (Anteil der Auswahlmenge, mittlerer Termin; in Klammern der schlechteste Termin)\n")
z.append("Kurs = damaliger, unbereinigter Schluss von K-1. Grenze nach Konzept Abschnitt 4: Position = 13 % x 0,98 des Kapitals, halbiertes Risiko = halbe Position. Zusatzspalte: Hoechstposition 20 %.\n")
z.append("| Kapital | Grenze voll | Anteil voll | Grenze halbes Risiko | Anteil halbes Risiko | bei Hoechstposition 20 % | bei 20 %, halbes Risiko |\n|---|---|---|---|---|---|---|")
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tradingbot import stufe0 as S  # noqa: E402
for kap in ("2000", "5000", "10000", "25000"):
    b = g["bezahlbar"][kap]
    m = g["bezahlbar_min"][kap]
    gr = S.bezahlbar_grenzen(float(kap))
    z.append(f"| {int(kap):,} $ | {gr['voll']:.0f} $ | {p(b['voll'])} ({p(m['voll'])}) | {gr['halb']:.0f} $ | {p(b['halb'])} ({p(m['halb'])}) | {p(b['hoechstposition'])} | {p(b['hoechstposition_halb'])} |".replace(",", "."))
z.append("\n### Tabelle 4: Bezahlbarkeit je Halbjahr (mittlerer Anteil, voll / halbes Risiko)\n")
z.append("| Halbjahr | 2.000 $ | 5.000 $ | 10.000 $ | 25.000 $ |\n|---|---|---|---|---|")
for h, b in e["je_halbjahr"].items():
    z.append(f"| {h} | " + " | ".join(f"{p(b['bezahlbar'][k]['voll'], 0)} / {p(b['bezahlbar'][k]['halb'], 0)}" for k in ("2000", "5000", "10000", "25000")) + " |")
z.append("\n### Tabelle 5: Mechanik Variante A, Abschnitt A (2018-07-19 bis 2019-12-31), Kapitalansatz 5.000 $, Tagesbasis\n")
M = e["mechanik_abschnitt_a"]


def tab(mit_q, regel, titel):
    z.append(f"**{titel}**\n")
    z.append("| k | Risiko | Trades | Stop | Rang | Halal nicht erlaubt | Halal unbekannt | Ende | Kein Kurs | Wechsel je weiterem Termin | Quote im Mittel (alle Tage) | Quote ab erstem Kauf |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in M:
        if r["mit_q"] == mit_q and r["unbekannt_regel"] == regel:
            a = r["ausstiege"]
            z.append(f"| {r['k']:g} | {'1 %' if r['risiko'] == 0.01 else '0,5 % (dauerhaft)'} | {r['trades']} | {a['Stop']} | {a['Rang']} | {a['Halal nicht erlaubt']} | {a['Halal unbekannt']} | {a['Ende']} | {a['Kein Kurs']} | {r['wechsel_je_termin']:.2f} | {p(r['quote_mittel_alle_tage'])} | {p(r['quote_mittel_ab_erstem_kauf'])} |".replace(".", ","))
    z.append("")


tab(True, "termin", "5a: mit Q, 'unbekannt' = Verkauf am naechsten Termin (Vorschlag, Hauptrechnung)")
tab(True, "sofort", "5b: mit Q, 'unbekannt' = Verkauf am naechsten Handelstag")
tab(False, "termin", "5c: ohne Q (Rest gleich gewichtet), 'unbekannt' am Termin")
tab(False, "sofort", "5d: ohne Q, 'unbekannt' sofort")
z.append("### Tabelle 6: Vergleich mit den Mindestzahlen (mit Q, 'unbekannt' am Termin)\n")
z.append("| k | Risiko | Trades | F1 >= 59 | linear auf 36 Monate (x 36/17,45) | 5 + 71 x Wechsel | Z8 120 | je 6 Monate (5 + 11 x Wechsel) | 1.4 je Fenster >= 15 |\n|---|---|---|---|---|---|---|---|---|")
for r in M:
    if r["mit_q"] and r["unbekannt_regel"] == "termin":
        w = r["wechsel_je_termin"]
        lin = r["trades"] * 36 / 17.45
        formel = 5 + 71 * w
        fenster = 5 + 11 * w
        z.append(f"| {r['k']:g} | {'1 %' if r['risiko'] == 0.01 else '0,5 %'} | {r['trades']} | {'ja' if r['trades'] >= 59 else 'nein'} | {lin:.0f} | {formel:.0f} | {'ja' if min(lin, formel) >= 120 else 'knapp/nein'} | {fenster:.1f} | {'ja' if fenster >= 15 else 'nein'} |".replace(".", ","))
z.append("")
h = e["halal_uebergaenge"]
z.append("### Tabelle 7: Wie oft tritt 'unbekannt' bzw. 'nicht erlaubt' bei erlaubten Mitgliedern auf (Datenzaehlung 2018-07-19 bis 2024-12-31)\n")
z.append("| Jahr | erlaubte Aktien-Handelstage | erlaubt nach unbekannt | erlaubt nach nicht erlaubt | unbekannt wieder erlaubt |\n|---|---|---|---|---|")
for j, v in h["je_jahr"].items():
    z.append(f"| {j} | {h['erlaubte_aktientage_je_jahr'].get(j, 0):,} | {v['erlaubt_nach_unbekannt']} | {v['erlaubt_nach_nicht_erlaubt']} | {v['unbekannt_wieder_erlaubt']} |".replace(",", "."))
d = h["dauer_unbekannt_episoden_die_endeten"]
z.append(f"\nDauer der beendeten Unbekannt-Episoden (Handelstage): bis 15: {d['bis_15_handelstage']}, 16 bis 60: {d['16_bis_60']}, ueber 60: {d['ueber_60']} (zusammen {h['episoden_die_endeten']}).\n")
(AUS / "stufe0-tabellen.md").write_text("\n".join(z), encoding="utf-8")
print("\n".join(z))
