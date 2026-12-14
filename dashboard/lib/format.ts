export function datumDe(iso: string | null | undefined): string {
  if (!iso) return "–";
  const d = new Date(iso.length === 10 ? `${iso}T12:00:00` : iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" });
}

export function zeitDe(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
}

export function zahlDe(n: number | null | undefined, einheit = ""): string {
  if (n === null || n === undefined) return "fehlt";
  const s = n.toLocaleString("de-DE", { maximumFractionDigits: 2 });
  return einheit ? `${s} ${einheit}` : s;
}

export function prozent(n: number | null | undefined): string {
  if (n === null || n === undefined) return "–";
  return `${n.toLocaleString("de-DE", { maximumFractionDigits: 1 })} %`;
}

/** Tage bis zu einem Datum (negativ = überfällig). */
export function tageBis(iso: string | null): number | null {
  if (!iso) return null;
  const heute = new Date();
  heute.setHours(12, 0, 0, 0);
  const ziel = new Date(`${iso}T12:00:00`);
  return Math.round((ziel.getTime() - heute.getTime()) / 86_400_000);
}
