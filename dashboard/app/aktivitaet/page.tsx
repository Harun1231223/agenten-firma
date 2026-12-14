import { lade } from "@/lib/data";
import { farbe } from "@/lib/bereiche-meta";
import { datumDe, zeitDe } from "@/lib/format";
import { Badge, BereichBadge, Fehler, Leer, Seite } from "@/components/ui";

export const metadata = { title: "Aktivität" };

const AGENT_FARBE: Record<string, string> = {
  "rechte-hand": "#e4e4e7",
  harun: "#f472b6",
  rechercheur: "#60a5fa",
  pruefer: "#a3e635",
  kommunikation: "#fb923c",
};

export default async function AktivitaetSeite() {
  const a = await lade("aktivitaet.json");
  const eintraege = [...(a.data?.eintraege ?? [])].sort((x, y) => y.zeit.localeCompare(x.zeit));
  const tage = new Map<string, typeof eintraege>();
  for (const e of eintraege) {
    const tag = e.zeit.slice(0, 10);
    tage.set(tag, [...(tage.get(tag) ?? []), e]);
  }

  return (
    <Seite titel="Aktivität" untertitel="Was welcher Agent wann gemacht hat">
      <Fehler fehler={[a.fehler]} />
      {!eintraege.length && <Leer titel="Noch keine Aktivität" />}
      {[...tage.entries()].map(([tag, liste]) => (
        <section key={tag}>
          <h2 className="mb-3 text-xs font-medium uppercase tracking-wider text-muted">{datumDe(tag)}</h2>
          <ol className="relative space-y-4 border-l border-line pl-5">
            {liste.map((e, i) => (
              <li key={i} className="relative">
                <span
                  className="absolute -left-[1.4rem] top-1.5 h-2.5 w-2.5 rounded-full ring-4 ring-bg"
                  style={{ background: farbe(e.bereich) }}
                  aria-hidden
                />
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="font-mono text-xs text-muted">{zeitDe(e.zeit)}</span>
                  <Badge farbe={AGENT_FARBE[e.agent] ?? "#c4b5fd"}>{e.agent}</Badge>
                  <BereichBadge bereich={e.bereich} />
                </div>
                <p className="mt-1 text-sm text-zinc-200">{e.text}</p>
              </li>
            ))}
          </ol>
        </section>
      ))}
    </Seite>
  );
}
