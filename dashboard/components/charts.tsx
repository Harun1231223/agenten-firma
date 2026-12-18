"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Leer } from "./ui";

const ACHSE = { stroke: "#52525b", fontSize: 11, tickLine: false, axisLine: false } as const;
const TOOLTIP = {
  contentStyle: { background: "#18181c", border: "1px solid #26262c", borderRadius: 12, fontSize: 12 },
  labelStyle: { color: "#a1a1aa" },
} as const;

type Punkt = { datum: string; bot: number; benchmark: number };

export function KapitalkurveChart({ backtest, paper, benchmarkName }: { backtest: Punkt[]; paper: Punkt[]; benchmarkName: string }) {
  if (!backtest.length && !paper.length)
    return <Leer titel="Noch keine Kapitalkurve" text="Erscheint, sobald der trading-quant den ersten Backtest (T1) in data/trading.json schreibt." />;
  const map = new Map<string, Record<string, number | string>>();
  for (const p of backtest) map.set(p.datum, { datum: p.datum, backtest: p.bot, benchmark: p.benchmark });
  for (const p of paper) map.set(p.datum, { ...(map.get(p.datum) ?? { datum: p.datum, benchmark: p.benchmark }), paper: p.bot });
  const daten = [...map.values()].sort((a, b) => String(a.datum).localeCompare(String(b.datum)));
  return (
    <div className="h-72">
      <ResponsiveContainer>
        <LineChart data={daten} margin={{ top: 8, right: 8, left: -8, bottom: 0 }}>
          <CartesianGrid stroke="#26262c" vertical={false} />
          <XAxis dataKey="datum" {...ACHSE} minTickGap={32} />
          <YAxis {...ACHSE} width={56} domain={["auto", "auto"]} />
          <Tooltip {...TOOLTIP} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Line type="monotone" dataKey="backtest" name="Bot (Backtest)" stroke="#34d399" strokeWidth={2} dot={false} isAnimationActive={false} />
          <Line type="monotone" dataKey="paper" name="Bot (Paper)" stroke="#22d3ee" strokeWidth={2} dot={false} isAnimationActive={false} />
          <Line type="monotone" dataKey="benchmark" name={benchmarkName} stroke="#a1a1aa" strokeDasharray="4 4" strokeWidth={1.5} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function DrawdownChart({ kurve }: { kurve: Punkt[] }) {
  if (!kurve.length) return <Leer titel="Noch kein Drawdown" />;
  let hoch = -Infinity;
  const daten = kurve.map((p) => {
    hoch = Math.max(hoch, p.bot);
    return { datum: p.datum, drawdown: hoch > 0 ? Number((((p.bot - hoch) / hoch) * 100).toFixed(2)) : 0 };
  });
  return (
    <div className="h-40">
      <ResponsiveContainer>
        <AreaChart data={daten} margin={{ top: 8, right: 8, left: -8, bottom: 0 }}>
          <defs>
            <linearGradient id="dd" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#f87171" stopOpacity={0.05} />
              <stop offset="100%" stopColor="#f87171" stopOpacity={0.4} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="#26262c" vertical={false} />
          <XAxis dataKey="datum" {...ACHSE} minTickGap={32} />
          <YAxis {...ACHSE} width={56} unit=" %" />
          <Tooltip {...TOOLTIP} />
          <Area type="monotone" dataKey="drawdown" name="Drawdown" stroke="#f87171" fill="url(#dd)" isAnimationActive={false} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export function VerlaufChart({
  daten,
  linien,
  leerText,
}: {
  daten: Record<string, string | number | null | undefined>[];
  linien: { key: string; name: string; farbe: string }[];
  leerText: string;
}) {
  const hatWerte = daten.some((d) => linien.some((l) => typeof d[l.key] === "number"));
  if (!hatWerte) return <Leer titel="Noch keine Zahlen" text={leerText} />;
  return (
    <div className="h-56">
      <ResponsiveContainer>
        <LineChart data={daten} margin={{ top: 8, right: 8, left: -8, bottom: 0 }}>
          <CartesianGrid stroke="#26262c" vertical={false} />
          <XAxis dataKey="datum" {...ACHSE} minTickGap={24} />
          <YAxis {...ACHSE} width={48} />
          <Tooltip {...TOOLTIP} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          {linien.map((l) => (
            <Line key={l.key} type="monotone" dataKey={l.key} name={l.name} stroke={l.farbe} strokeWidth={2} dot={{ r: 2 }} connectNulls isAnimationActive={false} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

const VARIANTEN_FARBEN: Record<string, string> = { S01: "#f87171", S03: "#60a5fa", S04: "#fbbf24", S05: "#34d399" };

/** Verlauf je gehandelter Variante gegen SPUS, Monatswerte, Index 100 = Start. */
export function VariantenKurveChart({ kurve, ids, namen }: { kurve: Record<string, string | number>[]; ids: string[]; namen: Record<string, string> }) {
  // Nur der erste Monatswert je Jahr wird beschriftet, sonst steht dieselbe Jahreszahl mehrfach da
  const jahre = kurve.map((k) => String(k.datum)).filter((d, i, a) => d !== "Start" && a.findIndex((x) => x.slice(0, 4) === d.slice(0, 4)) === i);
  return (
    <div className="h-72" role="img" aria-label="Verlauf von 100 Dollar Startwert: SPUS gegen die gehandelten Varianten, Monatswerte 2020 bis 2024">
      <ResponsiveContainer>
        <LineChart data={kurve} margin={{ top: 8, right: 8, left: -8, bottom: 0 }}>
          <CartesianGrid stroke="#26262c" vertical={false} />
          <XAxis dataKey="datum" {...ACHSE} ticks={jahre} interval={0} tickFormatter={(v: string) => v.slice(0, 4)} />
          <YAxis {...ACHSE} width={48} domain={[0, "auto"]} />
          <Tooltip {...TOOLTIP} formatter={(v) => [`${v}`, ""]} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Line type="monotone" dataKey="SPUS" name="SPUS (Halal-ETF)" stroke="#e4e4e7" strokeWidth={2.5} dot={false} isAnimationActive={false} />
          {ids.map((id) => (
            <Line
              key={id}
              type="monotone"
              dataKey={id}
              name={`${id} ${namen[id] ?? ""}`.trim()}
              stroke={VARIANTEN_FARBEN[id] ?? "#a1a1aa"}
              strokeWidth={1.75}
              strokeDasharray={id === "S04" ? "6 3" : id === "S03" ? "2 3" : undefined}
              dot={false}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function PaperKontoChart({ kurve, benchmarkName }: { kurve: Punkt[]; benchmarkName: string }) {
  return (
    <div className="h-44 sm:h-56">
      <ResponsiveContainer>
        <LineChart data={kurve} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
          <CartesianGrid stroke="#26262c" vertical={false} />
          <XAxis dataKey="datum" {...ACHSE} minTickGap={32} />
          <YAxis {...ACHSE} width={44} domain={["auto", "auto"]} />
          <Tooltip {...TOOLTIP} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <Line type="monotone" dataKey="bot" name="Konto (Index 100)" stroke="#22d3ee" strokeWidth={2} dot={kurve.length < 4} isAnimationActive={false} />
          <Line type="monotone" dataKey="benchmark" name={benchmarkName} stroke="#a1a1aa" strokeDasharray="4 4" strokeWidth={1.5} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
