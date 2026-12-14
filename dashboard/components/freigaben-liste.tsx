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

type Filter = "offen" | "beantwortet" | "erledigt" | "abgelehnt";

function AntwortFormular({
  f,
  laeuft,
  senden,
  startText = "",
}: {
  f: Freigabe;
  laeuft: boolean;
  senden: (antwort: string) => void;
  startText?: string;
}) {
  const [option, setOption] = useState<string | null>(null);
  const [text, setText] = useState(startText);
  const antwort = [option, text.trim()].filter(Boolean).join(" – ");
  const zuLang = antwort.length > 2000;

  return (
    <div className="mt-3 space-y-3 rounded-xl border border-violet-500/30 bg-violet-500/5 p-3">
      <p className="text-[11px] uppercase tracking-wider text-violet-300">Deine Antwort</p>
      {f.optionen && f.optionen.length > 0 && (
        <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
          {f.optionen.map((o) => (
            <button
              key={o}
              type="button"
              aria-pressed={option === o}
              disabled={laeuft}
              onClick={() => setOption(option === o ? null : o)}
              className={`min-h-11 rounded-xl border px-4 py-2 text-left text-sm transition ${
                option === o
                  ? "border-violet-400 bg-violet-500/25 text-violet-100"
                  : "border-line bg-bg/60 text-zinc-300 hover:bg-zinc-800"
              }`}
            >
              {option === o ? "✓ " : ""}
              {o}
            </button>
          ))}
        </div>
      )}
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={3}
        maxLength={2000}
        placeholder={f.optionen?.length ? "Ergänzung (optional)" : "Deine Antwort"}
        className="w-full rounded-xl border border-line bg-bg px-3 py-2 text-base text-zinc-100 placeholder:text-zinc-600 focus:border-violet-400 focus:outline-none"
      />
      <button
        type="button"
        disabled={laeuft || !antwort || zuLang}
        onClick={() => senden(antwort)}
        className="min-h-11 w-full rounded-xl bg-violet-500/25 px-4 py-2 text-sm font-medium text-violet-100 ring-1 ring-violet-400/40 hover:bg-violet-500/35 disabled:opacity-40 sm:w-auto"
      >
        Antwort senden
      </button>
    </div>
  );
}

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

  const [aendern, setAendern] = useState<number | null>(null);

  function setze(id: number, status: "offen" | "erledigt" | "abgelehnt") {
    sende({ id, status });
  }

  function sende(body: { id: number; status?: string; antwort?: string }) {
    setFehler(null);
    starte(async () => {
      const r = await fetch("/api/freigaben", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (r.ok) setAendern(null);
      if (!r.ok) setFehler((await r.json().catch(() => null))?.fehler ?? "Speichern fehlgeschlagen");
      router.refresh();
    });
  }

  return (
    <div className="space-y-4">
      <div className="flex gap-1 rounded-xl border border-line bg-panel p-1 text-sm">
        {(["offen", "beantwortet", "erledigt", "abgelehnt"] as Filter[]).map((f) => (
          <button
            key={f}
            type="button"
            onClick={() => setFilter(f)}
            className={`flex-1 rounded-lg px-1.5 py-2 text-xs capitalize transition sm:px-3 sm:text-sm ${filter === f ? "bg-zinc-800 text-zinc-50" : "text-zinc-400 hover:text-zinc-200"}`}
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

            {f.antwort && f.status !== "offen" && (
              <div className="mt-3 rounded-xl border border-violet-500/30 bg-violet-500/5 p-3">
                <div className="mb-1 flex flex-wrap items-center gap-2">
                  <span className="text-[11px] uppercase tracking-wider text-violet-300">Deine Antwort</span>
                  {f.status === "beantwortet" && (
                    <Badge farbe="#a78bfa">
                      <Clock className="h-3 w-3" /> beantwortet – wartet auf Übernahme
                    </Badge>
                  )}
                  {f.beantwortetAm && <span className="text-xs text-muted">{datumDe(f.beantwortetAm)}</span>}
                </div>
                <p className="whitespace-pre-line text-sm text-zinc-100">{f.antwort}</p>
              </div>
            )}

            {!nurLesen && f.status === "offen" && <AntwortFormular f={f} laeuft={laeuft} senden={(a) => sende({ id: f.id, antwort: a })} />}
            {!nurLesen && f.status === "beantwortet" && aendern === f.id && (
              <AntwortFormular f={f} laeuft={laeuft} startText={f.antwort ?? ""} senden={(a) => sende({ id: f.id, antwort: a })} />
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
                {!nurLesen && f.status === "beantwortet" && (
                  <button
                    type="button"
                    disabled={laeuft}
                    onClick={() => setAendern(aendern === f.id ? null : f.id)}
                    className="inline-flex min-h-10 items-center gap-1 rounded-lg border border-violet-500/40 px-3 py-1.5 text-xs text-violet-200 hover:bg-violet-500/15"
                  >
                    {aendern === f.id ? "Abbrechen" : "Antwort ändern"}
                  </button>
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
