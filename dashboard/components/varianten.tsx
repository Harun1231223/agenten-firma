import { CheckCircle2, CircleDashed, CircleSlash, XCircle, Ban } from "lucide-react";
import type { Trading } from "@/lib/schemas";
import { datumDe } from "@/lib/format";
import { Badge, Karte, KartenTitel } from "@/components/ui";
import { VariantenKurveChart } from "@/components/charts";

type V = NonNullable<Trading["varianten"]>;

const ST = {
  erfuellt: { Icon: CheckCircle2, farbe: "text-emerald-400", text: "erfüllt" },
  nicht_erfuellt: { Icon: XCircle, farbe: "text-red-400", text: "nicht erfüllt" },
  nicht_pruefbar: { Icon: CircleSlash, farbe: "text-zinc-400", text: "nicht prüfbar" },
  ungeprueft: { Icon: CircleDashed, farbe: "text-zinc-500", text: "ungeprüft" },
} as const;

const pp = (n: number) => `${n > 0 ? "+" : n < 0 ? "−" : ""}${Math.abs(n).toLocaleString("de-DE", { maximumFractionDigits: 1 })}`;
const pr = (n: number) => `${pp(n)} %`;

export function VariantenBereich({ v }: { v: V }) {
  const gehandelt = v.liste.filter((x) => x.hatGehandelt);
  const namen = Object.fromEntries(v.liste.map((x) => [x.id, x.name]));
  const kn = Object.keys(v.kriterienNamen);
  return (
    <>
      <Karte akzent="#f87171">
        <KartenTitel rechts={<Badge farbe="#f87171">T1 nicht erreicht</Badge>}>Die 8 getesteten Varianten (Backtest 2020 bis 2024)</KartenTitel>
        <div className="space-y-2 text-sm text-zinc-300">
          <p>
            Wir haben acht Bot-Ideen an den Kursen von 2020 bis 2024 ausprobiert, mit allen Gebühren und Sicherheitsregeln. Keine hätte mehr verdient als der
            Halal-ETF {v.benchmark.name.replace("Halal-ETF ", "")}, den man einfach gekauft und liegen gelassen hätte: der ETF brachte{" "}
            <b>{pr(v.benchmark.renditeProJahr)} pro Jahr</b>, die beste Variante (S05) {pr(v.liste.find((x) => x.id === "S05")?.renditeProJahr ?? 0)}.
            Vier Varianten haben nie gehandelt, weil sie nach ihren eigenen Regeln nie gut genug waren, um loszulegen.
          </p>
          <p className="text-xs text-muted">
            {v.hinweis} Verbrauchte Versuche: Swing {v.versuche.swing.verbraucht} von {v.versuche.swing.max}, Daytrading {v.versuche.daytrading.verbraucht} von{" "}
            {v.versuche.daytrading.max}, Frist {datumDe(v.versuche.frist)}. Stand {datumDe(v.stand)}, Startkapital {v.startkapital.toLocaleString("de-DE")} $.
          </p>
        </div>

        <div className="mt-4 overflow-x-auto rounded-xl border border-line">
          <table className="w-full min-w-[640px] text-sm">
            <thead className="bg-panel-2 text-left text-[11px] uppercase tracking-wider text-muted">
              <tr>
                <th className="px-3 py-2 font-normal">Variante</th>
                <th className="px-3 py-2 text-right font-normal">Rendite/Jahr n. Kosten</th>
                <th className="px-3 py-2 text-right font-normal">gegen SPUS</th>
                <th className="px-3 py-2 text-right font-normal">Größter Rückgang</th>
                <th className="px-3 py-2 text-right font-normal">Trades</th>
                <th className="px-3 py-2 font-normal">Urteil</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              <tr className="bg-panel-2/40">
                <td className="px-3 py-2 text-zinc-200">
                  <span className="font-mono text-xs">SPUS</span> <span className="text-xs text-muted">Halal-ETF halten</span>
                </td>
                <td className="px-3 py-2 text-right tabular-nums text-zinc-100">{pr(v.benchmark.renditeProJahr)}</td>
                <td className="px-3 py-2 text-right text-muted">–</td>
                <td className="px-3 py-2 text-right tabular-nums">{v.benchmark.maxDrawdown.toLocaleString("de-DE")} %</td>
                <td className="px-3 py-2 text-right text-muted">–</td>
                <td className="px-3 py-2 text-xs text-muted">Maßstab</td>
              </tr>
              {v.liste.map((x) => {
                const erf = Object.values(x.kriterien).filter((k) => k.status === "erfuellt").length;
                return (
                  <tr key={x.id}>
                    <td className="px-3 py-2">
                      <span className="font-mono text-xs text-zinc-200">{x.id}</span> <span className="text-[11px] text-muted">{x.haltedauer}</span>
                      <p className="max-w-[16rem] text-xs text-zinc-400">{x.name}</p>
                    </td>
                    {x.hatGehandelt ? (
                      <>
                        <td className={`px-3 py-2 text-right tabular-nums ${x.renditeProJahr < 0 ? "text-red-400" : "text-zinc-100"}`}>{pr(x.renditeProJahr)}</td>
                        <td className="px-3 py-2 text-right tabular-nums text-red-400">{pp(x.vorsprungPp)}</td>
                        <td className="px-3 py-2 text-right tabular-nums">{x.maxDrawdown.toLocaleString("de-DE")} %</td>
                        <td className="px-3 py-2 text-right tabular-nums">{x.trades}</td>
                      </>
                    ) : (
                      <td colSpan={4} className="px-3 py-2">
                        <span className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-600 bg-zinc-800/60 px-2 py-1 text-xs text-zinc-200">
                          <Ban className="h-3.5 w-3.5" aria-hidden /> hat nie gehandelt (0 Trades, immer Bargeld, daher keine Rendite)
                        </span>
                      </td>
                    )}
                    <td className="px-3 py-2">
                      <span className="inline-flex items-center gap-1 text-xs text-red-400">
                        <XCircle className="h-3.5 w-3.5" aria-hidden /> T1 nicht erfüllt
                      </span>
                      <p className="text-[11px] text-muted">{x.hatGehandelt ? `${erf} von ${kn.length} Kriterien erfüllt` : "nie gehandelt, kaum bewertbar"}</p>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-xs text-muted">
          „Gegen SPUS“ in Prozentpunkten pro Jahr. Pflicht war mindestens +2. Größter Rückgang = größter Verlust vom Höchststand.
        </p>
      </Karte>

      <Karte>
        <KartenTitel>Verlauf der gehandelten Varianten gegen SPUS</KartenTitel>
        <p className="mb-2 text-xs text-muted">
          Wert von 100 am Start, Monatswerte. Nicht gezeigt: {v.liste.filter((x) => !x.hatGehandelt).map((x) => x.id).join(", ")} (haben nie gehandelt, wären nur eine
          flache Linie bei 100).
        </p>
        <VariantenKurveChart kurve={v.kurve} ids={gehandelt.map((x) => x.id)} namen={Object.fromEntries(gehandelt.map((x) => [x.id, ""]))} />
        <ul className="mt-2 space-y-0.5 text-xs text-zinc-400">
          {gehandelt.map((x) => (
            <li key={x.id}>
              <span className="font-mono text-zinc-300">{x.id}</span> {namen[x.id]}
            </li>
          ))}
        </ul>
      </Karte>

      <Karte>
        <KartenTitel>Kriterien T1 je Variante</KartenTitel>
        <div className="overflow-x-auto rounded-xl border border-line">
          <table className="w-full min-w-[720px] text-sm">
            <thead className="bg-panel-2 text-[11px] uppercase tracking-wider text-muted">
              <tr>
                <th className="px-3 py-2 text-left font-normal">Kriterium</th>
                {v.liste.map((x) => (
                  <th key={x.id} className="px-2 py-2 text-center font-mono font-normal">{x.id}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {kn.map((k) => (
                <tr key={k}>
                  <td className="px-3 py-1.5 text-xs text-zinc-300">
                    <span className="mr-1.5 font-mono text-muted">{k}</span>
                    {v.kriterienNamen[k]}
                  </td>
                  {v.liste.map((x) => {
                    const c = x.kriterien[k];
                    const s = ST[c.status];
                    return (
                      <td key={x.id} className="px-2 py-1.5 text-center" title={`${x.id}: ${s.text}${c.anmerkung ? `, ${c.anmerkung}` : ""}`}>
                        <s.Icon className={`mx-auto h-4 w-4 ${s.farbe}`} aria-label={`${s.text}${c.anmerkung ? ` (${c.anmerkung})` : ""}`} />
                        {c.anmerkung && <span className="text-[10px] text-muted">*</span>}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
          {Object.values(ST).map((s) => (
            <span key={s.text} className="inline-flex items-center gap-1">
              <s.Icon className={`h-3.5 w-3.5 ${s.farbe}`} aria-hidden /> {s.text}
            </span>
          ))}
        </div>
        <p className="mt-1 text-xs text-muted">
          * Einschränkung: 1.3 bei S05 nur im Testzeitraum B erfüllt (Tresor offen). 1.6 bei den vier Bargeld-Varianten nur formal erfüllt, weil sie nie investiert waren.
          Gesamtergebnis T1: nicht erfüllt, Pflicht 1.1 verfehlen alle 8.
        </p>
        <p className="mt-1 text-xs text-muted">
          Sharpe = Rendite im Verhältnis zur Schwankung, höher ist besser. DSR = Wahrscheinlichkeit, dass ein Vorsprung echt ist und nicht nur Glück aus vielen Versuchen.
        </p>
      </Karte>
    </>
  );
}
