import Link from "next/link";
import { ChevronDown, ExternalLink, ThumbsUp, Gavel } from "lucide-react";
import { lade, leseRecherche } from "@/lib/data";
import type { Recherche } from "@/lib/schemas";
import { bereichName, farbe } from "@/lib/bereiche-meta";
import { datumDe } from "@/lib/format";
import { Badge, BereichBadge, Fehler, Karte, Leer, Seite } from "@/components/ui";
import { Markdown } from "@/components/markdown";
import { BelegBadge } from "@/components/recherche-teile";

export const metadata = { title: "Recherchen" };

const URTEIL = {
  empfohlen: { text: "empfohlen", farbe: "#4ade80" },
  moeglich: { text: "möglich", farbe: "#a1a1aa" },
  abgelehnt: { text: "abgelehnt", farbe: "#f87171" },
} as const;
const STATUS = { aktuell: "aktuell", ueberholt: "überholt", verworfen: "verworfen" } as const;

function Quelle({ q }: { q: string | null }) {
  if (!q) return null;
  if (/^https?:\/\//.test(q))
    return (
      <a href={q} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-xs text-violet-300 hover:underline break-all">
        Quelle <ExternalLink className="h-3 w-3" aria-hidden />
      </a>
    );
  return <span className="text-xs text-muted break-words">Quelle: {q}</span>;
}

function Aufklapp({ titel, children }: { titel: string; children: React.ReactNode }) {
  return (
    <details className="group rounded-xl border border-line bg-panel-2/50">
      <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-2 px-3 py-2 text-sm text-zinc-200 [&::-webkit-details-marker]:hidden">
        {titel}
        <ChevronDown className="h-4 w-4 text-zinc-500 transition group-open:rotate-180" aria-hidden />
      </summary>
      <div className="border-t border-line px-3 py-3">{children}</div>
    </details>
  );
}

async function RechercheKarte({ r, abgeschwaecht }: { r: Recherche; abgeschwaecht?: boolean }) {
  const bericht = await leseRecherche(r.datei);
  const ohneTitel = bericht?.replace(/^#\s+.+$/m, "").trim() ?? null;
  return (
    <Karte akzent={farbe(r.bereich)} className={abgeschwaecht ? "opacity-70" : ""}>
      <div className="flex flex-wrap items-center gap-1.5">
        <BereichBadge bereich={r.bereich} />
        <span className="font-mono text-xs text-muted">{datumDe(r.datum)}</span>
        <Badge farbe={r.status === "aktuell" ? "#4ade80" : "#71717a"}>{STATUS[r.status]}</Badge>
      </div>
      <h2 className="mt-2 text-base font-semibold leading-snug text-zinc-50">{r.titel}</h2>
      <p className="mt-1 text-xs text-muted">Frage: {r.frage}</p>

      <div className="mt-3">
        <BelegBadge beleg={r.beleg} />
        <p className="mt-1.5 text-xs text-zinc-400">{r.belegHinweis}</p>
      </div>

      <p className="mt-3 text-sm leading-relaxed text-zinc-200">{r.kurzfassung}</p>

      {r.ersetztDurch && <p className="mt-2 text-xs text-amber-200">Ersetzt durch: {r.ersetztDurch}</p>}

      {r.empfehlung && (
        <div className="mt-3 flex gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3">
          <ThumbsUp className="mt-0.5 h-4 w-4 shrink-0 text-emerald-300" aria-hidden />
          <div>
            <p className="text-[11px] uppercase tracking-wider text-emerald-300/80">Empfehlung</p>
            <p className="text-sm text-zinc-100">{r.empfehlung}</p>
          </div>
        </div>
      )}
      {r.entscheidung && (
        <div className="mt-2 flex gap-2 rounded-xl border border-violet-500/30 bg-violet-500/10 p-3">
          <Gavel className="mt-0.5 h-4 w-4 shrink-0 text-violet-300" aria-hidden />
          <div>
            <p className="text-[11px] uppercase tracking-wider text-violet-300/80">Entscheidung von Harun</p>
            <p className="text-sm text-zinc-100">{r.entscheidung}</p>
          </div>
        </div>
      )}

      <div className="mt-4 space-y-2">
        {r.zahlen.length > 0 && (
          <Aufklapp titel={`Wichtigste Zahlen (${r.zahlen.length})`}>
            <ul className="space-y-3">
              {r.zahlen.map((z, i) => (
                <li key={i} className="flex flex-col gap-0.5">
                  <span className="text-base font-semibold tabular-nums text-zinc-50">{z.wert}</span>
                  <span className="text-sm text-zinc-300">{z.bedeutung}</span>
                  <Quelle q={z.quelle} />
                </li>
              ))}
            </ul>
          </Aufklapp>
        )}
        {r.optionen.length > 0 && (
          <Aufklapp titel={`Optionen im Vergleich (${r.optionen.length})`}>
            <div className="grid gap-3 md:grid-cols-2">
              {r.optionen.map((o, i) => (
                <div key={i} className="rounded-lg bg-panel-2 p-3">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-sm font-medium text-zinc-100">{o.name}</p>
                    <Badge farbe={URTEIL[o.urteil].farbe}>{URTEIL[o.urteil].text}</Badge>
                  </div>
                  {o.pro.length > 0 && (
                    <ul className="mt-2 space-y-1 text-xs text-zinc-300">
                      {o.pro.map((p, j) => (
                        <li key={j} className="flex gap-1.5"><span className="text-emerald-400" aria-label="Pro">+</span>{p}</li>
                      ))}
                    </ul>
                  )}
                  {o.contra.length > 0 && (
                    <ul className="mt-2 space-y-1 text-xs text-zinc-300">
                      {o.contra.map((p, j) => (
                        <li key={j} className="flex gap-1.5"><span className="text-red-400" aria-label="Contra">−</span>{p}</li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
            </div>
          </Aufklapp>
        )}
        {(r.offeneFragen.length > 0 || r.freigaben.length > 0) && (
          <Aufklapp titel={`Offene Fragen (${r.offeneFragen.length})`}>
            <ul className="list-disc space-y-1 pl-5 text-sm text-zinc-300">
              {r.offeneFragen.map((f, i) => (
                <li key={i}>{f}</li>
              ))}
            </ul>
            {r.freigaben.length > 0 && (
              <p className="mt-3 text-xs text-muted">
                Verknüpfte Freigaben:{" "}
                {r.freigaben.map((id) => (
                  <Link key={id} href="/freigaben" className="mr-2 text-violet-300 hover:underline">
                    Nr. {id}
                  </Link>
                ))}
              </p>
            )}
          </Aufklapp>
        )}
        <Aufklapp titel="Vollständiger Bericht">
          {ohneTitel ? <Markdown text={ohneTitel} /> : <p className="text-sm text-muted">Bericht nicht lesbar ({r.datei}).</p>}
        </Aufklapp>
      </div>
    </Karte>
  );
}

export default async function RecherchenSeite({ searchParams }: { searchParams: Promise<{ bereich?: string }> }) {
  const { bereich } = await searchParams;
  const d = await lade("recherchen.json");
  const alle = [...(d.data?.recherchen ?? [])].sort((a, b) => b.datum.localeCompare(a.datum));
  const bereiche = [...new Set(alle.map((r) => r.bereich))];
  const gefiltert = bereich ? alle.filter((r) => r.bereich === bereich) : alle;
  const aktuell = gefiltert.filter((r) => r.status === "aktuell");
  const alt = gefiltert.filter((r) => r.status !== "aktuell");

  return (
    <Seite titel="Recherchen" untertitel="Worum ging es, was ist am besten, was ist belegt, was musst du entscheiden">
      <Fehler fehler={[d.fehler]} />
      {d.data && !alle.length && (
        <Leer titel="Noch keine Recherche erfasst" text="Sobald der rechercheur etwas in data/recherchen.json einträgt, erscheint es hier." />
      )}
      {bereiche.length > 1 && (
        <nav className="scroll-dünn -mx-1 flex gap-2 overflow-x-auto px-1 pb-1" aria-label="Filter nach Bereich">
          {[undefined, ...bereiche].map((b) => {
            const an = b === bereich;
            return (
              <Link
                key={b ?? "alle"}
                href={b ? `/recherchen?bereich=${b}` : "/recherchen"}
                className={`flex min-h-10 shrink-0 items-center rounded-full border px-3.5 text-sm ${an ? "border-zinc-500 bg-zinc-800 text-zinc-50" : "border-line text-zinc-400"}`}
              >
                {b ? bereichName(b) : "Alle"}
              </Link>
            );
          })}
        </nav>
      )}
      {alle.length > 0 && !gefiltert.length && <Leer titel="Keine Recherche in diesem Bereich" />}
      <div className="grid gap-4 lg:grid-cols-2">
        {aktuell.map((r) => (
          <RechercheKarte key={r.id} r={r} />
        ))}
      </div>
      {alt.length > 0 && (
        <details className="group">
          <summary className="flex min-h-11 cursor-pointer list-none items-center gap-2 text-sm text-zinc-400 [&::-webkit-details-marker]:hidden">
            <ChevronDown className="h-4 w-4 transition group-open:rotate-180" aria-hidden />
            Überholt oder verworfen ({alt.length})
          </summary>
          <div className="mt-3 grid gap-4 lg:grid-cols-2">
            {alt.map((r) => (
              <RechercheKarte key={r.id} r={r} abgeschwaecht />
            ))}
          </div>
        </details>
      )}
    </Seite>
  );
}
