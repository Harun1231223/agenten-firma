import { NextResponse } from "next/server";
import { z } from "zod";
import { lade, READONLY, schreibe } from "@/lib/data";

const Eingabe = z.object({
  id: z.number().int(),
  status: z.enum(["offen", "erledigt", "abgelehnt"]).optional(),
  antwort: z.string().trim().min(1).max(2000).optional(),
});

function heute() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

/** Einziger Schreibweg des Dashboards: Status setzen oder Freigabe beantworten. */
export async function PATCH(req: Request) {
  if (READONLY) return NextResponse.json({ fehler: "Nur-Lesen-Modus" }, { status: 403 });
  // Nur Anfragen von der eigenen Seite annehmen (Schutz gegen fremde Websites)
  const origin = req.headers.get("origin");
  if (origin && new URL(origin).host !== req.headers.get("host")) {
    return NextResponse.json({ fehler: "Fremde Herkunft" }, { status: 403 });
  }

  const eingabe = Eingabe.safeParse(await req.json().catch(() => null));
  if (!eingabe.success || (!eingabe.data.status && !eingabe.data.antwort)) {
    return NextResponse.json({ fehler: "Ungültige Eingabe (Antwort leer oder zu lang?)" }, { status: 400 });
  }

  const f = await lade("freigaben.json");
  if (!f.data) return NextResponse.json({ fehler: f.fehler }, { status: 500 });

  const eintrag = f.data.freigaben.find((x) => x.id === eingabe.data.id);
  if (!eintrag) return NextResponse.json({ fehler: "Freigabe nicht gefunden" }, { status: 404 });

  let text: string;
  if (eingabe.data.antwort) {
    eintrag.status = "beantwortet";
    eintrag.antwort = eingabe.data.antwort;
    eintrag.beantwortetAm = heute();
    delete eintrag.erledigtAm;
    const kurz = eingabe.data.antwort.replace(/\s+/g, " ");
    text = `Freigabe #${eintrag.id} „${eintrag.titel}“ beantwortet: ${kurz.length > 120 ? kurz.slice(0, 117) + "…" : kurz} (im Dashboard)`;
  } else {
    const status = eingabe.data.status!;
    eintrag.status = status;
    if (status === "offen") delete eintrag.erledigtAm;
    else eintrag.erledigtAm = heute();
    text = `Freigabe #${eintrag.id} „${eintrag.titel}“ → ${status} (im Dashboard)`;
  }
  await schreibe("freigaben.json", f.data);

  const a = await lade("aktivitaet.json");
  if (a.data) {
    a.data.eintraege.push({
      zeit: new Date().toISOString().slice(0, 19),
      agent: "harun",
      bereich: eintrag.bereich,
      text,
    });
    await schreibe("aktivitaet.json", a.data);
  }
  return NextResponse.json({ ok: true });
}
