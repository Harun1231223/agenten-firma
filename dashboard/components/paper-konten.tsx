import { CheckCircle2, CircleDashed, OctagonAlert, PauseCircle } from "lucide-react";
import type { Trading } from "@/lib/schemas";
import { datumDe, prozent } from "@/lib/format";
import { Badge, Karte, KartenTitel, Kennzahl, Leer } from "@/components/ui";
import { PaperKontoChart } from "@/components/charts";

type Konto = NonNullable<Trading["paperKonten"]>[number];
type Trade = Trading["trades"][number];

const ST = {
  laeuft: { Icon: CheckCircle2, farbe: "text-emerald-400", text: "läuft" },
  notstopp: { Icon: OctagonAlert, farbe: "text-red-400", text: "Not-Stopp" },
  gesperrt: { Icon: PauseCircle, farbe: "text-amber-400", text: "gesperrt" },
  offen: { Icon: CircleDashed, farbe: "text-zinc-400", text: "Status nicht gemeldet" },
} as const;

const vz = (n: number) => `${n > 0 ? "+" : n < 0 ? "−" : ""}${Math.abs(n).toLocaleString("de-DE", { maximumFractionDigits: 2 })}`;
const farbeVz = (n: number) => (n > 0 ? "text-emerald-400" : n < 0 ? "text-red-400" : "text-zinc-300");

function KontoKarte({ k, trades, benchmarkName }: { k: Konto; trades: Trade[]; benchmarkName: string }) {
  const st = ST[k.status ?? "offen"];
  const verarbeitet = k.kurve.length > 0 && !!k.letzterLauf;
  const rendite = k.kennzahlen?.rendite ?? (k.kurve.length ? k.kurve[k.kurve.length - 1].bot - 100 : null);
  const eigene = trades.filter((t) => t.quelle === "paper" && t.variante === k.id).sort((a, b) => b.zeit.localeCompare(a.zeit)).slice(0, 8);
  const pos = k.offenePositionen ?? [];
  return (
    <div className="min-w-0 rounded-2xl border border-line bg-panel-2/40 p-3 sm:p-4">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <p className="text-base font-semibold text-zinc-100">
          Konto {k.id} <span className="text-xs font-normal text-muted">Spielgeld</span>
        </p>
        <span className={`inline-flex items-center gap-1.5 text-sm ${st.farbe}`}>
          <st.Icon className="h-4 w-4" aria-hidden />
          {st.text}
        </span>
      </div>
      {k.statusGrund && <p className="mb-2 text-xs text-amber-300">{k.statusGrund}</p>}
      <div className="grid grid-cols-2 gap-2">
        <Kennzahl label="Seit Start" wert={rendite === null ? "–" : <span className={farbeVz(rendite)}>{vz(rendite)} %</span>} unter={`${benchmarkName}: ${prozent(k.kennzahlen?.benchmarkRendite)}`} />
        <Kennzahl label="Letzter Tag" wert={<span className="text-sm">{verarbeitet ? datumDe(k.letzterLauf) : "–"}</span>} unter={`Start ${datumDe(k.start)}`} />
      </div>

      {verarbeitet ? (
        <>
          <div className="mt-3">
            <PaperKontoChart kurve={k.kurve} benchmarkName={benchmarkName} />
          </div>
          {k.kennzahlen && (
            <p className="mt-1 text-xs text-muted">
              Max. Drawdown {prozent(k.kennzahlen.maxDrawdown)} · {k.kennzahlen.trades ?? 0} geschlossene Trades
            </p>
          )}
        </>
      ) : (
        <div className="mt-3">
          <Leer titel="Noch kein Handelstag verarbeitet" text="Die Kurve erscheint nach dem ersten gerechneten Handelstag." />
        </div>
      )}

      <p className="mb-1.5 mt-4 text-xs uppercase tracking-wider text-muted">Offene Positionen ({pos.length})</p>
      {pos.length ? (
        <ul className="divide-y divide-line rounded-xl border border-line text-sm">
          {pos.map((p) => (
            <li key={p.symbol} className="flex items-center justify-between gap-2 px-3 py-1.5">
              <span>
                <span className="font-mono">{p.symbol}</span> <span className="text-xs text-muted">seit {datumDe(p.seit)}</span>
              </span>
              <span className="text-right tabular-nums">
                <span className={farbeVz(p.ergebnisProzent)}>{vz(p.ergebnisProzent)} %</span>
                <span className="block text-[11px] text-muted">Stop {p.stopAbstandProzent === null ? "–" : `${p.stopAbstandProzent.toLocaleString("de-DE", { maximumFractionDigits: 1 })} %`} entfernt</span>
              </span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-zinc-500">keine</p>
      )}

      <p className="mb-1.5 mt-4 text-xs uppercase tracking-wider text-muted">Letzte Trades</p>
      {eigene.length ? (
        <ul className="divide-y divide-line rounded-xl border border-line text-sm">
          {eigene.map((t, i) => (
            <li key={i} className="px-3 py-1.5">
              <div className="flex items-center justify-between gap-2">
                <span>
                  <span className={t.richtung === "kauf" ? "text-emerald-300" : "text-red-300"}>{t.richtung}</span> <span className="font-mono">{t.symbol}</span>
                </span>
                <span className="font-mono text-[11px] text-zinc-500">{t.zeit.replace("T", " ").slice(0, 16)}</span>
              </div>
              <p className="break-words text-xs text-zinc-400">
                {t.begruendung}
                {t.ergebnis != null && <span className={`ml-1 ${farbeVz(t.ergebnis)}`}>({vz(t.ergebnis)} %)</span>}
              </p>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-zinc-500">noch keine</p>
      )}
    </div>
  );
}

export function PaperProbelauf({ konten, trades, benchmarkName }: { konten: Konto[] | undefined; trades: Trade[]; benchmarkName: string }) {
  if (!konten?.length) return null;
  const keinTag = konten.every((k) => !k.kurve.length || !k.letzterLauf);
  return (
    <Karte akzent="#22d3ee">
      <KartenTitel rechts={<Badge farbe="#22d3ee">Spielgeld, kein T2</Badge>}>Paper-Probelauf</KartenTitel>
      <p className="mb-3 text-sm text-zinc-400">
        Test der Technik mit Spielgeld (je 5.000 $), keine Orders an einen Broker. Zählt nicht als Stufe T2, die Ergebnisse sind nur Information. Kurven als Index (Start = 100).
      </p>
      {keinTag && (
        <div className="mb-3 rounded-xl border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-200">
          Noch kein Handelstag verarbeitet. Die Konten starten am {datumDe(konten[0].start)}; Zahlen erscheinen nach dem ersten Lauf (frühestens 22:30 MEZ).
        </div>
      )}
      <div className="grid gap-3 lg:grid-cols-2">
        {konten.map((k) => (
          <KontoKarte key={k.id} k={k} trades={trades} benchmarkName={benchmarkName} />
        ))}
      </div>
    </Karte>
  );
}
