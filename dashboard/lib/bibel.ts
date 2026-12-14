// Liest universum/BIBEL.md in der festen Struktur (siehe Kopf der Datei).

export type Figur = {
  name: string;
  felder: { label: string; wert: string }[];
  farbe: string | null;
};

export type Bibel = {
  status: string | null;
  abschnitte: { titel: string; inhalt: string }[];
  figuren: Figur[];
};

export function parseBibel(md: string): Bibel {
  const status = md.match(/^\*\*Status:\*\*\s*(.+)$/m)?.[1] ?? null;
  const teile = md.split(/^## /m).slice(1);
  const abschnitte: Bibel["abschnitte"] = [];
  const figuren: Figur[] = [];

  for (const teil of teile) {
    const [kopf, ...rest] = teil.split("\n");
    const titel = kopf.trim();
    const inhalt = rest.join("\n").trim();
    if (titel === "Figuren") {
      for (const f of inhalt.split(/^### /m).slice(1)) {
        const [name, ...zeilen] = f.split("\n");
        const felder: Figur["felder"] = [];
        let farbe: string | null = null;
        for (const z of zeilen) {
          const m = z.match(/^-\s*\*\*(.+?):\*\*\s*(.+)$/);
          if (!m) continue;
          if (m[1].toLowerCase() === "farbe") {
            farbe = m[2].match(/#[0-9a-fA-F]{6}/)?.[0] ?? null;
          } else {
            felder.push({ label: m[1], wert: m[2].trim() });
          }
        }
        figuren.push({ name: name.trim(), felder, farbe });
      }
    } else {
      abschnitte.push({ titel, inhalt });
    }
  }
  return { status, abschnitte, figuren };
}
