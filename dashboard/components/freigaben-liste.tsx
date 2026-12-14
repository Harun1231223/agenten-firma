"use client";

import { useMemo, useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { Check, Clock, FileText, RotateCcw, X } from "lucide-react";
import type { Freigabe } from "@/lib/schemas";
import { datumDe, tageBis } from "@/lib/format";
import { Badge, BereichBadge, Leer } from "./ui";
import { KopierKnopf } from "./copy-button";

const PRIO = { hoch: 0, mittel: 1, niedrig: 2 } as const;
const PRIO_FARBE = { hoch: "#f87171", mittel: "#facc15", niedrig: "#a1a1aa" } as const;
const TYP_FARBE: Record<string, string> = {
  Entscheidung: "#a78bfa",
  Rechtsfrage: "#fbbf24",
  Geld: "#34d399",
  Senden: "#22d3ee",
  Veröffentlichen: "#f472b6",
  "Konto anlegen": "#60a5fa",
};

type Filter = "offen" | "erledigt" | "abgelehnt";

export function FreigabenListe({ freigaben, nurLesen }: { freigaben: Freigabe[]; nurLesen: boolean }) {
  const [filter, setFilter] = useState<Filter>("offen");
  const [fehler, setFehler] = useState<string | null>(null);
  const [laeuft, starte] = useTransition();
  const router = useRouter();

  const liste = useMemo(
    () =>
      freigaben
        .filter((f) => f.status === filter)
        .sort(
          (a, b) =>
            PRIO[a.prioritaet] - PRIO[b.prioritaet] ||
            (a.dringendBis ?? "9999").localeCompare(b.dringendBis ?? "9999") ||
            a.id - b.id,
        ),
    [freigaben, filter],
  );

  const anzahl = (s: Filter) => freigaben.filter((f) => f.status === s).length;

  function setze(id: number, status: Filter) {
    setFehler(null);
    starte(async () => {
      const r = await fetch("/api/freigaben", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id, status }),
      });
      if (!r.ok) setFehler((await r.json().catch(() => null))?.fehler ?? "Speichern fehlgeschlagen");
      router.refresh();
    });
  }

  return (
    <div className="space-y-4">
      <div className="flex gap-1 rounded-xl border border-line bg-panel p-1 text-sm">
        {(["offen", "erledigt", "abgelehnt"] as Filter[]).map((f) => (
          <button
            key={f}
            type="button"
            onClick={() => setFilter(f)}
            className={`flex-1 rounded-lg px-3 py-1.5 capitalize transition ${filter === f ? "bg-zinc-800 text-zinc-50" : "text-zinc-400 hover:text-zinc-200"}`}
          >
            {f} <span className="text-xs text-muted">{anzahl(f)}</span>
          </button>
        ))}
      </div>

      {fehler && <p className="rounded-lg bg-red-500/10 p-2 text-sm text-red-300">{fehler}</p>}
      {!liste.length && <Leer titel={filter === "offen" ? "Nichts zu tun. Alles erledigt." : "Keine Einträge"} />}

      {liste.map((f) => {
        const tage = tageBis(f.dringendBis);
        return (
          <article key={f.id} className={`rounded-2xl border border-line bg-panel/80 p-4 md:p-5 ${laeuft ? "opacity-70" : ""}`}>
            <div className="mb-2 flex flex-wrap items-center gap-1.5">
              <span className="font-mono text-xs text-zinc-500">#{f.id}</span>
              <Badge farbe={TYP_FARBE[f.typ]}>{f.typ}</Badge>
              <BereichBadge bereich={f.bereich} />
              <Badge farbe={PRIO_FARBE[f.prioritaet]}>{f.prioritaet}</Badge>
              {f.dringendBis && f.status === "offen" && (
                <Badge farbe={tage !== null && tage < 0 ? "#f87171" : tage !== null && tage <= 3 ? "#facc15" : "#a1a1aa"}>
                  <Clock className="h-3 w-3" />
                  {tage !== null && tage < 0 ? `${-tage} Tage überfällig` : `bis ${datumDe(f.dringendBis)}`}
                </Badge>
              )}
            </div>
            <h3 className="text-base font-medium text-zinc-50">{f.titel}</h3>
            <p className="mt-1 whitespace-pre-line text-sm leading-relaxed text-zinc-400">{f.beschreibung}</p>

            {f.text && (
              <div className="mt-3 rounded-xl border border-line bg-bg/60">
                <div className="flex items-center justify-between border-b border-line px-3 py-1.5">
                  <span className="text-[11px] uppercase tracking-wider text-muted">Text zum Kopieren</span>
                  <KopierKnopf text={f.text} />
                </div>
                <pre className="whitespace-pre-wrap p-3 font-sans text-sm text-zinc-200">{f.text}</pre>
              </div>
            )}

            <div className="mt-3 flex flex-wrap items-center gap-2">
              {f.datei && (
                <span className="inline-flex items-center gap-1 font-mono text-xs text-zinc-500">
                  <FileText className="h-3.5 w-3.5" />
                  {f.datei}
                </span>
              )}
              {f.erledigtAm && <span className="text-xs text-muted">{f.status} am {datumDe(f.erledigtAm)}</span>}
              <div className="ml-auto flex gap-2">
                {!nurLesen && f.status === "offen" && (
                  <>
                    <button
                      type="button"
                      disabled={laeuft}
                      onClick={() => setze(f.id, "abgelehnt")}
                      className="inline-flex items-center gap-1 rounded-lg border border-line px-3 py-1.5 text-xs text-zinc-300 hover:bg-zinc-800"
                    >
                      <X className="h-3.5 w-3.5" /> Abgelehnt
                    </button>
                    <button
                      type="button"
                      disabled={laeuft}
                      onClick={() => setze(f.id, "erledigt")}
                      className="inline-flex items-center gap-1 rounded-lg bg-emerald-500/15 px-3 py-1.5 text-xs font-medium text-emerald-300 ring-1 ring-emerald-500/30 hover:bg-emerald-500/25"
                    >
                      <Check className="h-3.5 w-3.5" /> Erledigt
                    </button>
                  </>
                )}
                {!nurLesen && f.status !== "offen" && (
                  <button
                    type="button"
                    disabled={laeuft}
                    onClick={() => setze(f.id, "offen")}
                    className="inline-flex items-center gap-1 rounded-lg border border-line px-3 py-1.5 text-xs text-zinc-300 hover:bg-zinc-800"
                  >
                    <RotateCcw className="h-3.5 w-3.5" /> Wieder öffnen
                  </button>
                )}
              </div>
            </div>
          </article>
        );
      })}
    </div>
  );
}
