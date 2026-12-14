"use client";

import { useMemo, useState } from "react";
import type { HalalListe } from "@/lib/schemas";
import { datumDe } from "@/lib/format";
import { Badge, Leer } from "./ui";

const FARBE = { erlaubt: "#34d399", ausgeschlossen: "#f87171", zweifel: "#facc15" } as const;
type Status = keyof typeof FARBE | "alle";

export function HalalTabelle({ aktien }: { aktien: HalalListe["aktien"] }) {
  const [status, setStatus] = useState<Status>("alle");
  const [suche, setSuche] = useState("");
  const liste = useMemo(() => {
    const q = suche.trim().toLowerCase();
    return aktien
      .filter((a) => status === "alle" || a.status === status)
      .filter((a) => !q || a.symbol.toLowerCase().includes(q) || a.name.toLowerCase().includes(q))
      .sort((a, b) => a.symbol.localeCompare(b.symbol));
  }, [aktien, status, suche]);

  if (!aktien.length)
    return <Leer titel="Halal-Liste noch leer" text="Wird erstellt, sobald Harun den Screening-Standard bestätigt hat (T0)." />;

  return (
    <div>
      <div className="mb-3 flex flex-wrap gap-2">
        <input
          value={suche}
          onChange={(e) => setSuche(e.target.value)}
          placeholder="Symbol oder Name suchen"
          className="min-w-0 flex-1 rounded-lg border border-line bg-bg px-3 py-1.5 text-sm text-zinc-100 placeholder:text-zinc-600 focus:outline-none focus:ring-1 focus:ring-violet-500/50"
        />
        {(["alle", "erlaubt", "ausgeschlossen", "zweifel"] as Status[]).map((s) => (
          <button
            key={s}
            type="button"
            onClick={() => setStatus(s)}
            className={`rounded-lg px-2.5 py-1.5 text-xs ${status === s ? "bg-zinc-800 text-zinc-50" : "text-zinc-400 hover:text-zinc-200"}`}
          >
            {s} ({s === "alle" ? aktien.length : aktien.filter((a) => a.status === s).length})
          </button>
        ))}
      </div>
      <div className="max-h-96 overflow-auto rounded-xl border border-line">
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-panel-2 text-left text-[11px] uppercase tracking-wider text-muted">
            <tr>
              <th className="px-3 py-2 font-normal">Symbol</th>
              <th className="px-3 py-2 font-normal">Status</th>
              <th className="px-3 py-2 font-normal">Grund</th>
              <th className="px-3 py-2 font-normal">Geprüft</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {liste.map((a) => (
              <tr key={a.symbol}>
                <td className="px-3 py-1.5">
                  <span className="font-mono text-zinc-100">{a.symbol}</span>
                  <span className="block text-xs text-muted">{a.name}</span>
                </td>
                <td className="px-3 py-1.5">
                  <Badge farbe={FARBE[a.status]}>{a.status}</Badge>
                </td>
                <td className="px-3 py-1.5 text-zinc-400">{a.grund}</td>
                <td className="whitespace-nowrap px-3 py-1.5 text-xs text-muted">{datumDe(a.geprueft)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
