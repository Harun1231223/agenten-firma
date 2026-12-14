import fs from "node:fs/promises";
import path from "node:path";
import type { z } from "zod";
import { DATEIEN } from "./schemas";

/** Hauptordner der Firma (eine Ebene über dashboard/). */
export const FIRMA_DIR = process.env.FIRMA_DIR ?? path.resolve(process.cwd(), "..");
export const DATA_DIR = path.join(FIRMA_DIR, "data");
export const READONLY = process.env.DASHBOARD_READONLY === "1";

type Datei = keyof typeof DATEIEN;
export type Geladen<T> = { data: T; fehler: null } | { data: null; fehler: string };

export async function lade<D extends Datei>(datei: D): Promise<Geladen<z.infer<(typeof DATEIEN)[D]>>> {
  const pfad = path.join(DATA_DIR, datei);
  let roh: unknown;
  try {
    roh = JSON.parse(await fs.readFile(pfad, "utf-8"));
  } catch (e) {
    return { data: null, fehler: `data/${datei} nicht lesbar: ${(e as Error).message}` };
  }
  const ergebnis = DATEIEN[datei].safeParse(roh);
  if (!ergebnis.success) {
    const erster = ergebnis.error.issues[0];
    return { data: null, fehler: `data/${datei} ungültig bei „${erster.path.join(".")}“: ${erster.message}` };
  }
  return { data: ergebnis.data as z.infer<(typeof DATEIEN)[D]>, fehler: null };
}

/** Schreibt JSON atomar (erst temporäre Datei, dann umbenennen). */
export async function schreibe(datei: Datei, inhalt: unknown) {
  if (READONLY) throw new Error("Dashboard ist im Nur-Lesen-Modus");
  const geprueft = DATEIEN[datei].parse(inhalt);
  const pfad = path.join(DATA_DIR, datei);
  const tmp = `${pfad}.${process.pid}.tmp`;
  await fs.writeFile(tmp, JSON.stringify(geprueft, null, 2) + "\n", "utf-8");
  await fs.rename(tmp, pfad);
}

export async function leseText(relativ: string): Promise<string | null> {
  try {
    return await fs.readFile(path.join(FIRMA_DIR, relativ), "utf-8");
  } catch {
    return null;
  }
}

export async function listeBriefings(): Promise<{ slug: string; titel: string; datum: string }[]> {
  const ordner = path.join(FIRMA_DIR, "firma", "briefings");
  let dateien: string[] = [];
  try {
    dateien = (await fs.readdir(ordner)).filter((d) => d.endsWith(".md"));
  } catch {
    return [];
  }
  const liste = await Promise.all(
    dateien.map(async (d) => {
      const text = await fs.readFile(path.join(ordner, d), "utf-8");
      const titel = text.match(/^#\s+(.+)$/m)?.[1] ?? d;
      return { slug: d.replace(/\.md$/, ""), titel, datum: d.slice(0, 10) };
    }),
  );
  return liste.sort((a, b) => b.slug.localeCompare(a.slug));
}

export async function leseBriefing(slug: string): Promise<string | null> {
  if (!/^[\w-]+$/.test(slug)) return null;
  return leseText(path.join("firma", "briefings", `${slug}.md`));
}

/** Liest einen Recherche-Bericht. Nur .md-Dateien direkt in firma/recherche/ sind erlaubt. */
export async function leseRecherche(datei: string): Promise<string | null> {
  const norm = datei.replace(/\\/g, "/");
  if (!/^firma\/recherche\/[\w.-]+\.md$/.test(norm) || norm.includes("..")) return null;
  return leseText(norm);
}
