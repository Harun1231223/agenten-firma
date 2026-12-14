import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { listeBriefings } from "@/lib/data";
import { datumDe } from "@/lib/format";
import { Leer, Seite } from "@/components/ui";

export const metadata = { title: "Briefings" };

export default async function BriefingsSeite() {
  const liste = await listeBriefings();
  return (
    <Seite titel="Briefings" untertitel="Alle Wochenbriefings der rechten Hand">
      {!liste.length && <Leer titel="Noch kein Briefing" text="Das erste entsteht mit /briefing am Ende der ersten Woche." />}
      <ul className="space-y-2">
        {liste.map((b) => (
          <li key={b.slug}>
            <Link
              href={`/briefings/${b.slug}`}
              className="flex items-center gap-3 rounded-xl border border-line bg-panel/80 px-4 py-3 transition hover:border-zinc-600"
            >
              <span className="font-mono text-xs text-muted">{datumDe(b.datum)}</span>
              <span className="flex-1 text-sm text-zinc-100">{b.titel}</span>
              <ChevronRight className="h-4 w-4 text-zinc-600" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </Seite>
  );
}
