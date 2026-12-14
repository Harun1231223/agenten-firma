import { Gamepad2, Smartphone } from "lucide-react";
import { lade } from "@/lib/data";
import { farbe } from "@/lib/bereiche-meta";
import { datumDe, zahlDe } from "@/lib/format";
import type { Bereich } from "@/lib/schemas";
import { Ampel, Badge, Fehler, Karte, KartenTitel, Leer, Seite } from "@/components/ui";
import { VerlaufChart } from "@/components/charts";

export const metadata = { title: "Spiele & Apps" };

function Stufen({ b }: { b: Bereich }) {
  return (
    <ol className="mt-3 space-y-1.5">
      {b.stufen.map((s) => (
        <li key={s.id} className="flex items-center gap-2 text-sm">
          <span
            className="h-2 w-2 shrink-0 rounded-full"
            style={{ background: s.status === "offen" ? "#3f3f46" : farbe(b.id), boxShadow: s.status === "aktiv" ? `0 0 8px ${farbe(b.id)}` : undefined }}
          />
          <span className="font-mono text-xs text-muted">{s.id}</span>
          <span className={s.status === "aktiv" ? "text-zinc-100" : s.status === "erledigt" ? "text-zinc-400 line-through" : "text-zinc-500"}>{s.name}</span>
          {s.frist && <span className="ml-auto text-xs text-muted">{datumDe(s.frist)}</span>}
        </li>
      ))}
    </ol>
  );
}

export default async function ProjekteSeite() {
  const [b, p, k, a] = await Promise.all([lade("bereiche.json"), lade("projekte.json"), lade("kennzahlen.json"), lade("aufgaben.json")]);
  const bereiche = (b.data?.bereiche ?? []).filter((x) => x.id === "spiele" || x.id === "apps");
  const verlauf = (k.data?.wochen ?? []).map((w) => ({
    datum: w.woche,
    spieler: w.werte.spiele_spieler,
    wunschlisten: w.werte.spiele_wunschlisten,
    downloads: w.werte.apps_downloads,
  }));

  return (
    <Seite titel="Spiele & Apps" untertitel="Projektstand, Prototypen, Tests, Spieler und Downloads">
      <Fehler fehler={[b.fehler, p.fehler, k.fehler, a.fehler]} />

      <div className="grid gap-4 md:grid-cols-2">
        {bereiche.map((x) => {
          const Icon = x.id === "spiele" ? Gamepad2 : Smartphone;
          const offen = (a.data?.aufgaben ?? []).filter((t) => t.bereich === x.id && t.status !== "erledigt");
          return (
            <Karte key={x.id} akzent={farbe(x.id)}>
              <div className="flex items-start justify-between">
                <h2 className="flex items-center gap-2 text-lg font-semibold" style={{ color: farbe(x.id) }}>
                  <Icon className="h-5 w-5" aria-hidden /> {x.name}
                </h2>
                <Ampel status={x.ampel} />
              </div>
              <Stufen b={x} />
              {offen.length > 0 && (
                <div className="mt-4 border-t border-line pt-3">
                  <p className="mb-1.5 text-[11px] uppercase tracking-wider text-muted">Offene Aufgaben</p>
                  <ul className="space-y-1 text-sm text-zinc-300">
                    {offen.map((t) => (
                      <li key={t.id} className="flex gap-2">
                        <span className="text-zinc-600">·</span>
                        <span className="flex-1">{t.titel}</span>
                        <span className="shrink-0 font-mono text-[11px] text-muted">@{t.agent}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </Karte>
          );
        })}
      </div>

      <Karte>
        <KartenTitel>Projekte</KartenTitel>
        {p.data?.projekte.length ? (
          <div className="grid gap-4 md:grid-cols-2">
            {p.data.projekte.map((pr) => (
              <div key={pr.id} className="rounded-xl border border-line bg-panel-2 p-4">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="font-medium text-zinc-50">{pr.name}</h3>
                  <Badge farbe={farbe(pr.bereich)}>{pr.plattform}</Badge>
                  <Badge>{pr.status}</Badge>
                </div>
                <p className="mt-1 text-sm text-zinc-400">{pr.beschreibung}</p>
                {pr.prototyp && (
                  <p className="mt-2 text-xs text-muted">
                    Prototyp {pr.prototyp.version} vom {datumDe(pr.prototyp.datum)} · Start: <code className="text-zinc-300">{pr.prototyp.starten}</code>
                  </p>
                )}
                {Object.keys(pr.kennzahlen).length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-3 text-sm">
                    {Object.entries(pr.kennzahlen).map(([key, v]) => (
                      <span key={key}>
                        <span className="text-muted">{key}: </span>
                        <span className="tabular-nums text-zinc-100">{zahlDe(v)}</span>
                      </span>
                    ))}
                  </div>
                )}
                {pr.tests.length > 0 && (
                  <ul className="mt-3 space-y-1 border-t border-line pt-2 text-xs">
                    {pr.tests.map((t, i) => (
                      <li key={i} className="flex gap-2 text-zinc-400">
                        <span className="text-muted">{datumDe(t.datum)}</span>
                        <span>{t.tester}:</span>
                        <span className="flex-1">{t.ergebnis}</span>
                        {t.note !== null && <span className="text-zinc-200">{t.note}/5</span>}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        ) : (
          <Leer titel="Noch kein Projekt" text="Das erste Spiel erscheint hier, sobald Plattform und Konzept feststehen (S0)." />
        )}
      </Karte>

      <Karte>
        <KartenTitel>Spieler, Wunschlisten, Downloads pro Woche</KartenTitel>
        <VerlaufChart
          daten={verlauf}
          linien={[
            { key: "spieler", name: "Spieler", farbe: "#a78bfa" },
            { key: "wunschlisten", name: "Wunschlisten", farbe: "#c4b5fd" },
            { key: "downloads", name: "App-Downloads", farbe: "#fbbf24" },
          ]}
          leerText="Erscheint, sobald ein Spiel oder eine App veröffentlicht ist und du Zahlen mit /zahlen einträgst."
        />
      </Karte>
    </Seite>
  );
}
