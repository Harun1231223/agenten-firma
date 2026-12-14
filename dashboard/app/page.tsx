import Link from "next/link";
import { ArrowRight, Lightbulb, Target } from "lucide-react";
import { lade } from "@/lib/data";
import { bereichName, farbe } from "@/lib/bereiche-meta";
import { datumDe, tageBis, zahlDe } from "@/lib/format";
import { BelegBadge } from "@/components/recherche-teile";
import { Ampel, Badge, BereichBadge, Fehler, Fortschritt, Karte, KartenTitel, Seite } from "@/components/ui";

const FOKUS = { haupt: "Hauptfokus", neben: "nebenher", ruht: "ruht" } as const;
const BEWERTUNG = { weiter: "weiter", "mehr-ressourcen": "mehr Ressourcen", beenden: "beenden" } as const;

export default async function Uebersicht() {
  const [b, k, z, f, rc] = await Promise.all([
    lade("bereiche.json"),
    lade("kontingent.json"),
    lade("kennzahlen.json"),
    lade("freigaben.json"),
    lade("recherchen.json"),
  ]);
  const neueste = [...(rc.data?.recherchen ?? [])].filter((r) => r.status === "aktuell").sort((a, c) => c.datum.localeCompare(a.datum))[0];

  const woche = k.data?.wochen.at(-1);
  const wochen = z.data?.wochen ?? [];
  const jetzt = wochen.at(-1);
  const vorher = wochen.at(-2);
  const offen = (f.data?.freigaben ?? []).filter((x) => x.status === "offen");
  const beantwortet = (f.data?.freigaben ?? []).filter((x) => x.status === "beantwortet").length;
  const dringend = [...offen].sort((a, c) => (a.dringendBis ?? "9999").localeCompare(c.dringendBis ?? "9999")).slice(0, 3);

  return (
    <Seite titel="Übersicht" untertitel={b.data ? `Stand ${datumDe(b.data.stand)}` : undefined}>
      <Fehler fehler={[b.fehler, k.fehler, z.fehler, f.fehler]} />

      {k.data && (
        <Karte akzent="#a78bfa">
          <div className="flex gap-3">
            <Lightbulb className="mt-0.5 h-5 w-5 shrink-0 text-violet-300" aria-hidden />
            <div>
              <p className="text-xs uppercase tracking-wider text-muted">Empfehlung der rechten Hand</p>
              <p className="mt-1 text-sm leading-relaxed text-zinc-100">{k.data.empfehlung}</p>
            </div>
          </div>
        </Karte>
      )}

      {neueste && (
        <Link href="/recherchen" className="block">
          <Karte akzent={farbe(neueste.bereich)}>
            <KartenTitel rechts={<span className="text-xs text-violet-300">alle Recherchen</span>}>Neueste Recherche</KartenTitel>
            <p className="text-sm font-medium text-zinc-100">{neueste.titel}</p>
            {neueste.empfehlung && <p className="mt-1 text-sm text-zinc-300">Empfehlung: {neueste.empfehlung}</p>}
            <div className="mt-2">
              <BelegBadge beleg={neueste.beleg} />
            </div>
          </Karte>
        </Link>
      )}

      {/* Bereiche */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {b.data?.bereiche.map((x) => {
          const idx = x.stufen.findIndex((s) => s.id === x.stufeAktuell);
          const stufe = x.stufen[idx];
          const tage = tageBis(stufe?.frist ?? null);
          return (
            <Karte key={x.id} akzent={farbe(x.id)}>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-lg font-semibold" style={{ color: farbe(x.id) }}>
                    {x.name}
                  </h2>
                  <p className="text-xs text-muted">{x.untertitel}</p>
                </div>
                <Ampel status={x.ampel} />
              </div>
              <div className="mt-4 flex items-baseline justify-between text-sm">
                <span className="text-zinc-200">
                  <span className="font-mono text-xs text-muted">{x.stufeAktuell}</span> {stufe?.name}
                </span>
                <span className="text-xs text-muted">
                  Stufe {idx + 1}/{x.stufen.length}
                </span>
              </div>
              <div className="mt-2">
                <Fortschritt wert={idx + 1} max={x.stufen.length} farbe={farbe(x.id)} />
              </div>
              <div className="mt-3 flex flex-wrap gap-1.5">
                <Badge farbe={x.fokus === "haupt" ? farbe(x.id) : "#71717a"}>{FOKUS[x.fokus]}</Badge>
                {stufe?.frist && (
                  <Badge farbe={tage !== null && tage < 0 ? "#f87171" : "#a1a1aa"}>
                    Frist {datumDe(stufe.frist)}
                    {tage !== null && tage >= 0 && ` · ${tage} T`}
                  </Badge>
                )}
                <Badge farbe="#a1a1aa">Bewertung: {BEWERTUNG[x.bewertung]}</Badge>
              </div>
              <p className="mt-3 flex gap-2 text-sm text-zinc-300">
                <ArrowRight className="mt-0.5 h-4 w-4 shrink-0 text-zinc-500" aria-hidden />
                {x.naechsterSchritt}
              </p>
              {x.notiz && <p className="mt-2 rounded-lg bg-amber-500/10 px-2.5 py-1.5 text-xs text-amber-200">{x.notiz}</p>}
            </Karte>
          );
        })}
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        {/* Kennzahlen */}
        <Karte>
          <KartenTitel rechts={jetzt && <span className="text-xs text-muted">Woche ab {datumDe(jetzt.woche)}</span>}>Kennzahlen dieser Woche</KartenTitel>
          {z.data && jetzt ? (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-[11px] uppercase tracking-wider text-muted">
                  <th className="pb-2 font-normal">Messgröße</th>
                  <th className="pb-2 text-right font-normal">Diese Woche</th>
                  <th className="pb-2 text-right font-normal">Vorwoche</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {z.data.metriken.map((m) => {
                  const a = jetzt.werte[m.id] ?? null;
                  const v = vorher?.werte[m.id] ?? null;
                  const diff = a !== null && v !== null ? a - v : null;
                  return (
                    <tr key={m.id}>
                      <td className="py-1.5">
                        <span className="mr-2 inline-block h-1.5 w-1.5 rounded-full align-middle" style={{ background: farbe(m.bereich) }} />
                        {m.name}
                      </td>
                      <td className={`py-1.5 text-right tabular-nums ${a === null ? "text-zinc-600" : "text-zinc-100"}`}>
                        {zahlDe(a, m.einheit)}
                        {diff !== null && diff !== 0 && (
                          <span className={`ml-1.5 text-xs ${diff > 0 ? "text-emerald-400" : "text-red-400"}`}>
                            {diff > 0 ? "▲" : "▼"} {Math.abs(diff).toLocaleString("de-DE")}
                          </span>
                        )}
                      </td>
                      <td className="py-1.5 text-right tabular-nums text-zinc-500">{vorher ? zahlDe(v, m.einheit) : "–"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          ) : (
            <p className="text-sm text-muted">Noch keine Woche erfasst.</p>
          )}
          <p className="mt-3 text-xs text-muted">„fehlt“ heißt: Zahl nicht bekannt. Eintragen mit /zahlen.</p>
        </Karte>

        <div className="space-y-4">
          {/* Kontingent */}
          {woche && (
            <Karte>
              <KartenTitel rechts={<span className="text-xs text-muted">ab {datumDe(woche.woche)}</span>}>Fokus und Kontingent</KartenTitel>
              <div className="mb-3 flex items-center gap-2 text-sm">
                <Target className="h-4 w-4 text-zinc-500" aria-hidden />
                Fokus: {woche.fokus.map((x) => bereichName(x)).join(" + ")}
              </div>
              <div className="flex h-3 overflow-hidden rounded-full bg-zinc-800">
                {woche.verteilung
                  .filter((v) => v.anteil > 0)
                  .map((v) => (
                    <div key={v.bereich} style={{ width: `${v.anteil}%`, background: farbe(v.bereich) }} title={`${bereichName(v.bereich)} ${v.anteil} %`} />
                  ))}
              </div>
              <ul className="mt-3 space-y-1.5 text-sm">
                {woche.verteilung.map((v) => (
                  <li key={v.bereich} className="flex gap-2">
                    <span className="w-10 shrink-0 text-right tabular-nums text-zinc-400">{v.anteil} %</span>
                    <span className="w-16 shrink-0" style={{ color: farbe(v.bereich) }}>
                      {bereichName(v.bereich)}
                    </span>
                    <span className="text-zinc-400">{v.aufgaben}</span>
                  </li>
                ))}
              </ul>
            </Karte>
          )}

          {/* Freigaben */}
          <Karte>
            <KartenTitel
              rechts={
                <Link href="/freigaben" className="text-xs text-violet-300 hover:underline">
                  alle {offen.length} ansehen
                </Link>
              }
            >
              Du musst tun
            </KartenTitel>
            <ul className="space-y-2">
              {dringend.map((x) => (
                <li key={x.id} className="flex items-start gap-2 text-sm">
                  <BereichBadge bereich={x.bereich} />
                  <span className="flex-1 text-zinc-200">{x.titel}</span>
                  <span className="shrink-0 text-xs text-muted">{datumDe(x.dringendBis)}</span>
                </li>
              ))}
              {!dringend.length && <li className="text-sm text-muted">Nichts offen.</li>}
              {beantwortet > 0 && (
                <li className="text-xs text-violet-300">
                  {beantwortet} beantwortet, wartet auf Übernahme durch die rechte Hand
                </li>
              )}
            </ul>
          </Karte>
        </div>
      </div>
    </Seite>
  );
}
