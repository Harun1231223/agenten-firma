export const BEREICH_META = {
  trading: { name: "Trading", farbe: "#34d399" },
  spiele: { name: "Spiele", farbe: "#a78bfa" },
  youtube: { name: "YouTube", farbe: "#f87171" },
  tiktok: { name: "TikTok", farbe: "#22d3ee" },
  apps: { name: "Apps", farbe: "#fbbf24" },
  firma: { name: "Firma", farbe: "#a1a1aa" },
} as const;

export type BereichKey = keyof typeof BEREICH_META;

export function farbe(b: string): string {
  return (BEREICH_META as Record<string, { farbe: string }>)[b]?.farbe ?? "#a1a1aa";
}

export function bereichName(b: string): string {
  return (BEREICH_META as Record<string, { name: string }>)[b]?.name ?? b;
}
