"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, BookOpen, Search, CandlestickChart, Clapperboard, Gamepad2, Inbox, LayoutDashboard, Sparkles } from "lucide-react";

const PUNKTE = [
  { href: "/", label: "Übersicht", kurz: "Start", Icon: LayoutDashboard },
  { href: "/freigaben", label: "Freigaben", kurz: "Freigaben", Icon: Inbox },
  { href: "/trading", label: "Trading", kurz: "Trading", Icon: CandlestickChart },
  { href: "/projekte", label: "Spiele & Apps", kurz: "Spiele", Icon: Gamepad2 },
  { href: "/content", label: "Content", kurz: "Content", Icon: Clapperboard },
  { href: "/universum", label: "Universum", kurz: "Universum", Icon: Sparkles },
  { href: "/aktivitaet", label: "Aktivität", kurz: "Aktivität", Icon: Activity },
  { href: "/recherchen", label: "Recherchen", kurz: "Recherchen", Icon: Search },
  { href: "/briefings", label: "Briefings", kurz: "Briefings", Icon: BookOpen },
];

function aktiv(pfad: string, href: string) {
  return href === "/" ? pfad === "/" : pfad.startsWith(href);
}

export function Navigation({ offeneFreigaben }: { offeneFreigaben: number }) {
  const pfad = usePathname();
  return (
    <>
      {/* Desktop: Seitenleiste */}
      <aside className="sticky top-0 hidden h-dvh w-60 shrink-0 flex-col border-r border-line bg-panel/60 px-3 py-6 backdrop-blur md:flex">
        <div className="mb-8 px-3">
          <p className="text-sm font-semibold text-zinc-50">Agenten-Firma</p>
          <p className="text-xs text-muted">Leitstand</p>
        </div>
        <nav className="flex flex-col gap-1">
          {PUNKTE.map(({ href, label, Icon }) => {
            const an = aktiv(pfad, href);
            return (
              <Link
                key={href}
                href={href}
                className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                  an ? "bg-zinc-800/80 text-zinc-50" : "text-zinc-400 hover:bg-zinc-800/40 hover:text-zinc-200"
                }`}
              >
                <Icon className="h-4 w-4" aria-hidden />
                <span className="flex-1">{label}</span>
                {href === "/freigaben" && offeneFreigaben > 0 && (
                  <span className="rounded-full bg-violet-500/20 px-1.5 text-[11px] font-medium text-violet-300">{offeneFreigaben}</span>
                )}
              </Link>
            );
          })}
        </nav>
        <p className="mt-auto px-3 text-[11px] leading-relaxed text-zinc-600">Nur lokale Daten aus data/. Keine Schlüssel, keine Kontodaten.</p>
      </aside>

      {/* iPhone: untere Leiste */}
      <nav
        className="scroll-dünn fixed inset-x-0 bottom-0 z-50 flex overflow-x-auto border-t border-line bg-bg/90 px-1 backdrop-blur-xl md:hidden"
        style={{ paddingBottom: "env(safe-area-inset-bottom)" }}
      >
        {PUNKTE.map(({ href, kurz, Icon }) => {
          const an = aktiv(pfad, href);
          return (
            <Link
              key={href}
              href={href}
              className={`relative flex min-w-[4.5rem] flex-1 flex-col items-center gap-1 py-2.5 text-[10px] ${an ? "text-zinc-50" : "text-zinc-500"}`}
            >
              <Icon className="h-5 w-5" aria-hidden />
              {kurz}
              {href === "/freigaben" && offeneFreigaben > 0 && (
                <span className="absolute right-3 top-1.5 h-2 w-2 rounded-full bg-violet-400" aria-label={`${offeneFreigaben} offen`} />
              )}
            </Link>
          );
        })}
      </nav>
    </>
  );
}
