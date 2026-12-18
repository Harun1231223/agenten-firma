import { CheckCircle2, CircleDashed, ShieldCheck, XCircle } from "lucide-react";
import { lade } from "@/lib/data";
import { datumDe, prozent, zahlDe } from "@/lib/format";
import type { Trading } from "@/lib/schemas";
import { Badge, Fehler, Karte, KartenTitel, Kennzahl, Leer, Seite } from "@/components/ui";
import { DrawdownChart, KapitalkurveChart } from "@/components/charts";
import { HalalTabelle } from "@/components/halal-tabelle";
import { VariantenBereich } from "@/components/varianten";
import { PaperProbelauf } from "@/components/paper-konten";

export const metadata = { title: "Trading" };

const STUFEN = [
  { id: "T0", name: "Recherche" },
  { id: "T1", name: "Backtest" },
  { id: "T2", name: "Paper" },
  { id: "T3", name: "Live klein" },
  { id: "T4", name: "Erhöhung" },
];

const STATUS = {
  erfuellt: { Icon: CheckCircle2, farbe: "text-emerald-400", text: "erfüllt" },
  nicht_erfuellt: { Icon: XCircle, farbe: "text-red-400", text: "nicht erfüllt" },
  ungeprueft: { Icon: CircleDashed, farbe: "text-zinc-500", text: "ungeprüft" },
} as const;

function KennzahlBlock({ titel, k }: { titel: string; k: Trading["kennzahlen"]["backtest"] }) {
  if (!k) return null;
  const besser = k.rendite !== null && k.benchmarkRendite !== null ? k.rendite > k.benchmarkRendite : null;
  return (
    <div>
      <p className="mb-2 text-sm text-zinc-300">
        {titel} <span className="text-xs text-muted">{k.periode}</span>
      </p>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        <Kennzahl
          label="Rendite n. Kosten"
          wert={prozent(k.rendite)}
          unter={
            <span className={besser === null ? "" : besser ? "text-emerald-400" : "text-red-400"}>ETF: {prozent(k.benchmarkRendite)}</span>
          }
        />
        <Kennzahl label="Max. Drawdown" wert={prozent(k.maxDrawdown)} />
        <Kennzahl label="Trades" wert={zahlDe(k.trades)} unter={`Trefferquote ${prozent(k.trefferquote)}`} />
        <Kennzahl label="Sharpe / PF" wert={zahlDe(k.sharpe)} unter={`Profit-Faktor ${zahlDe(k.profitFaktor)}`} />
      </div>
    </div>
  );
}

export default async function TradingSeite() {
  const [t, h] = await Promise.all([lade("trading.json"), lade("halal-liste.json")]);
  const d = t.data;
  const aktuell = STUFEN.findIndex((s) => s.id === d?.stufe);
  // Leere Kapitalkurve nicht neben den Varianten-Ergebnissen zeigen
  const zeigeKurve = !d?.varianten || d.kurven.backtest.length > 0 || d.kurven.paper.length > 0;

  return (
    <Seite titel="Trading" untertitel="Daytrading-Bot mit Halal-Filter. Live schaltet nur Harun.">
      <Fehler fehler={[t.fehler, h.fehler]} />
      {d && (
        <>
          {/* Stufen */}
          <Karte akzent="#34d399">
            <div className="grid grid-cols-5 gap-1.5">
              {STUFEN.map((s, i) => (
                <div key={s.id} className="text-center">
                  <div
                    className={`h-1.5 rounded-full ${i < aktuell ? "bg-emerald-500/60" : i === aktuell ? "bg-emerald-400 shadow-[0_0_12px_#34d39980]" : "bg-zinc-800"}`}
                  />
                  <p className={`mt-2 font-mono text-xs ${i === aktuell ? "text-emerald-300" : "text-zinc-500"}`}>{s.id}</p>
                  <p className={`text-[11px] ${i === aktuell ? "text-zinc-200" : "text-zinc-600"}`}>{s.name}</p>
                </div>
              ))}
            </div>
            {d.hinweis && <p className="mt-4 text-sm text-zinc-400">{d.hinweis}</p>}
          </Karte>

          {/* Ergebnisse zuerst, Einzelkriterien darunter */}
          <PaperProbelauf konten={d.paperKonten} trades={d.trades} benchmarkName={d.benchmark.name} />

          {d.varianten && <VariantenBereich v={d.varianten} />}

          <div className="grid gap-4 lg:grid-cols-5">
            {/* Kriterien */}
            <Karte className={zeigeKurve ? "lg:col-span-2" : "lg:col-span-5"}>
              <KartenTitel rechts={<Badge farbe={d.kriterienBestaetigt ? "#34d399" : "#facc15"}>{d.kriterienBestaetigt ? "von Harun bestätigt" : "noch nicht bestätigt"}</Badge>}>
                Live-Kriterien
              </KartenTitel>
              <ul className="space-y-2">
                {d.kriterien.map((k, i) => {
                  const s = STATUS[k.status];
                  return (
                    <li key={i} className="flex gap-2.5 text-sm">
                      <s.Icon className={`mt-0.5 h-4 w-4 shrink-0 ${s.farbe}`} aria-label={s.text} />
                      <div className="min-w-0">
                        <p className="text-zinc-200">
                          <span className="mr-1.5 font-mono text-xs text-muted">{k.stufe}</span>
                          {k.kriterium}
                        </p>
                        <p className="text-xs text-muted">
                          Ziel: {k.ziel}
                          {k.wert && ` · Ist: ${k.wert}`} · {s.text}
                        </p>
                      </div>
                    </li>
                  );
                })}
              </ul>
            </Karte>

            {/* Kurve */}
            {zeigeKurve && <Karte className="lg:col-span-3">
              <KartenTitel>Kapitalkurve gegen {d.benchmark.name}</KartenTitel>
              <KapitalkurveChart backtest={d.kurven.backtest} paper={d.kurven.paper} benchmarkName={d.benchmark.name} />
              {(d.kurven.paper.length > 0 || d.kurven.backtest.length > 0) && (
                <div className="mt-4">
                  <KartenTitel>Drawdown {d.kurven.paper.length ? "(Paper)" : "(Backtest)"}</KartenTitel>
                  <DrawdownChart kurve={d.kurven.paper.length ? d.kurven.paper : d.kurven.backtest} />
                </div>
              )}
            </Karte>}
          </div>

          {(d.kennzahlen.backtest || d.kennzahlen.paper || d.kennzahlen.live) && (
            <Karte>
              <KartenTitel>Kennzahlen</KartenTitel>
              <div className="space-y-4">
                <KennzahlBlock titel="Backtest" k={d.kennzahlen.backtest} />
                <KennzahlBlock titel="Paper-Trading" k={d.kennzahlen.paper} />
                <KennzahlBlock titel="Live" k={d.kennzahlen.live} />
              </div>
            </Karte>
          )}

          {/* Trade-Log */}
          <Karte>
            <KartenTitel rechts={<span className="text-xs text-muted">{d.trades.length} Trades, neueste zuerst</span>}>Trade-Log</KartenTitel>
            {d.trades.length ? (
              <div className="max-h-96 overflow-auto rounded-xl border border-line">
                <table className="w-full text-sm">
                  <thead className="sticky top-0 bg-panel-2 text-left text-[11px] uppercase tracking-wider text-muted">
                    <tr>
                      <th className="px-3 py-2 font-normal">Zeit</th>
                      <th className="px-3 py-2 font-normal">Quelle</th>
                      <th className="px-3 py-2 font-normal">Symbol</th>
                      <th className="px-3 py-2 text-right font-normal">Menge × Preis</th>
                      <th className="px-3 py-2 text-right font-normal">Ergebnis</th>
                      <th className="px-3 py-2 font-normal">Begründung</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {[...d.trades]
                      .sort((a, b) => b.zeit.localeCompare(a.zeit))
                      .slice(0, 200)
                      .map((tr, i) => (
                        <tr key={i}>
                          <td className="whitespace-nowrap px-3 py-1.5 font-mono text-xs text-zinc-400">{tr.zeit.replace("T", " ").slice(0, 16)}</td>
                          <td className="px-3 py-1.5">
                            <Badge farbe={tr.quelle === "live" ? "#f87171" : tr.quelle === "paper" ? "#22d3ee" : "#a1a1aa"}>{tr.quelle}</Badge>
                          </td>
                          <td className="px-3 py-1.5">
                            <span className={tr.richtung === "kauf" ? "text-emerald-300" : "text-red-300"}>{tr.richtung}</span>{" "}
                            <span className="font-mono">{tr.symbol}</span>
                          </td>
                          <td className="whitespace-nowrap px-3 py-1.5 text-right tabular-nums">
                            {tr.menge} × {tr.preis.toLocaleString("de-DE")}
                          </td>
                          <td
                            className={`px-3 py-1.5 text-right tabular-nums ${tr.ergebnis == null ? "text-zinc-600" : tr.ergebnis >= 0 ? "text-emerald-400" : "text-red-400"}`}
                          >
                            {tr.ergebnis == null ? "–" : tr.ergebnis.toLocaleString("de-DE")}
                          </td>
                          <td className="px-3 py-1.5 text-xs text-zinc-400">{tr.begruendung}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <Leer titel="Noch keine Trades" text="Jeder Trade aus Backtest, Paper und Live erscheint hier mit Begründung." />
            )}
          </Karte>
        </>
      )}

      {/* Halal-Liste */}
      {h.data && (
        <Karte akzent="#34d399">
          <KartenTitel rechts={<ShieldCheck className="h-4 w-4 text-emerald-400" aria-hidden />}>Halal-Liste</KartenTitel>
          <div className="mb-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
            <Kennzahl label="Standard" wert={<span className="text-sm">{h.data.standard ?? "offen"}</span>} unter={h.data.bestaetigt ? "von Harun bestätigt" : "nicht bestätigt"} />
            <Kennzahl label="Aktualisiert" wert={<span className="text-sm">{datumDe(h.data.letzteAktualisierung)}</span>} unter={h.data.quelle ?? "Quelle offen"} />
            <Kennzahl label="Erlaubt" wert={h.data.aktien.filter((a) => a.status === "erlaubt").length} />
            <Kennzahl
              label="Ausgeschlossen / Zweifel"
              wert={`${h.data.aktien.filter((a) => a.status === "ausgeschlossen").length} / ${h.data.aktien.filter((a) => a.status === "zweifel").length}`}
            />
          </div>
          <HalalTabelle aktien={h.data.aktien} />
        </Karte>
      )}
      <p className="text-xs text-zinc-600">Dieses Dashboard zeigt keine API-Schlüssel, Kontonummern oder Kontostände.</p>
    </Seite>
  );
}
