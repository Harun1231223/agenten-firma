import type { ReactNode } from "react";
import { AlertTriangle, CheckCircle2, PauseCircle, XCircle, Inbox } from "lucide-react";
import { bereichName, farbe } from "@/lib/bereiche-meta";

export function Seite({ titel, untertitel, children, aktion }: { titel: string; untertitel?: string; children: ReactNode; aktion?: ReactNode }) {
  return (
    <div className="mx-auto w-full max-w-6xl px-4 pt-6 md:px-8 md:pt-10 pb-safe">
      <header className="mb-6 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-zinc-50 md:text-3xl">{titel}</h1>
          {untertitel && <p className="mt-1 text-sm text-muted">{untertitel}</p>}
        </div>
        {aktion}
      </header>
      <div className="space-y-6">{children}</div>
    </div>
  );
}

export function Karte({ children, className = "", akzent }: { children: ReactNode; className?: string; akzent?: string }) {
  return (
    <section
      className={`relative overflow-hidden rounded-2xl border border-line bg-panel/80 p-4 shadow-[0_1px_0_0_rgb(255_255_255/0.03)_inset] backdrop-blur md:p-5 ${className}`}
    >
      {akzent && <div className="absolute inset-x-0 top-0 h-px" style={{ background: `linear-gradient(90deg, transparent, ${akzent}, transparent)` }} />}
      {children}
    </section>
  );
}

export function KartenTitel({ children, rechts }: { children: ReactNode; rechts?: ReactNode }) {
  return (
    <div className="mb-3 flex items-center justify-between gap-2">
      <h2 className="text-xs font-medium uppercase tracking-wider text-muted">{children}</h2>
      {rechts}
    </div>
  );
}

export function Badge({ children, farbe: f, className = "" }: { children: ReactNode; farbe?: string; className?: string }) {
  const c = f ?? "#a1a1aa";
  return (
    <span
      className={`inline-flex items-center gap-1 whitespace-nowrap rounded-full px-2 py-0.5 text-[11px] font-medium ${className}`}
      style={{ color: c, background: `${c}1a`, boxShadow: `inset 0 0 0 1px ${c}33` }}
    >
      {children}
    </span>
  );
}

export function BereichBadge({ bereich }: { bereich: string }) {
  return (
    <Badge farbe={farbe(bereich)}>
      <span className="h-1.5 w-1.5 rounded-full" style={{ background: farbe(bereich) }} />
      {bereichName(bereich)}
    </Badge>
  );
}

const AMPEL = {
  laeuft: { text: "läuft", farbe: "#4ade80", Icon: CheckCircle2 },
  stockt: { text: "stockt", farbe: "#facc15", Icon: AlertTriangle },
  beenden: { text: "beenden?", farbe: "#f87171", Icon: XCircle },
  wartet: { text: "wartet", farbe: "#a1a1aa", Icon: PauseCircle },
} as const;

export function Ampel({ status }: { status: keyof typeof AMPEL }) {
  const a = AMPEL[status];
  return (
    <Badge farbe={a.farbe}>
      <a.Icon className="h-3 w-3" aria-hidden />
      {a.text}
    </Badge>
  );
}

export function Fortschritt({ wert, max, farbe: f }: { wert: number; max: number; farbe: string }) {
  const p = max > 0 ? Math.min(100, Math.max(0, (wert / max) * 100)) : 0;
  return (
    <div className="h-1.5 w-full overflow-hidden rounded-full bg-zinc-800" role="progressbar" aria-valuenow={wert} aria-valuemax={max}>
      <div className="h-full rounded-full transition-all" style={{ width: `${p}%`, background: f, boxShadow: `0 0 12px ${f}80` }} />
    </div>
  );
}

export function Leer({ titel, text }: { titel: string; text?: string }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-line px-4 py-8 text-center">
      <Inbox className="mb-2 h-5 w-5 text-zinc-600" aria-hidden />
      <p className="text-sm text-zinc-300">{titel}</p>
      {text && <p className="mt-1 max-w-md text-xs text-muted">{text}</p>}
    </div>
  );
}

export function Fehler({ fehler }: { fehler: (string | null)[] }) {
  const liste = fehler.filter(Boolean) as string[];
  if (!liste.length) return null;
  return (
    <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
      <p className="font-medium">Daten fehlerhaft, bitte `npm run check-data` ausführen:</p>
      <ul className="mt-1 list-disc pl-5 text-xs">
        {liste.map((f) => (
          <li key={f}>{f}</li>
        ))}
      </ul>
    </div>
  );
}

export function Kennzahl({ label, wert, unter }: { label: string; wert: ReactNode; unter?: ReactNode }) {
  return (
    <div className="rounded-xl bg-panel-2 p-3">
      <p className="text-[11px] uppercase tracking-wider text-muted">{label}</p>
      <p className="mt-1 text-xl font-semibold tabular-nums text-zinc-50">{wert}</p>
      {unter && <p className="mt-0.5 text-xs text-muted">{unter}</p>}
    </div>
  );
}
