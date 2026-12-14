import { NextResponse } from "next/server";
import { z } from "zod";
import { lade, READONLY, schreibe } from "@/lib/data";

const Eingabe = z.object({ id: z.number().int(), status: z.enum(["offen", "erledigt", "abgelehnt"]) });

function heute() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

/** Einziger Schreibweg des Dashboards: Status einer Freigabe setzen. */
export async function PATCH(req: Request) {
  if (READONLY) return NextResponse.json({ fehler: "Nur-Lesen-Modus" }, { status: 403 });
  // Nur Anfragen von der eigenen Seite annehmen (Schutz gegen fremde Websites)
  const origin = req.headers.get("origin");
  if (origin && new URL(origin).host !== req.headers.get("host")) {
    return NextResponse.json({ fehler: "Fremde Herkunft" }, { status: 403 });
  }

  const eingabe = Eingabe.safeParse(await req.json().catch(() => null));
  if (!eingabe.success) return NextResponse.json({ fehler: "Ungültige Eingabe" }, { status: 400 });

  const f = await lade("freigaben.json");
  if (!f.data) return NextResponse.json({ fehler: f.fehler }, { status: 500 });

  const eintrag = f.data.freigaben.find((x) => x.id === eingabe.data.id);
  if (!eintrag) return NextResponse.json({ fehler: "Freigabe nicht gefunden" }, { status: 404 });

  eintrag.status = eingabe.data.status;
  if (eingabe.data.status === "offen") delete eintrag.erledigtAm;
  else eintrag.erledigtAm = heute();
  await schreibe("freigaben.json", f.data);

  const a = await lade("aktivitaet.json");
  if (a.data) {
    a.data.eintraege.push({
      zeit: new Date().toISOString().slice(0, 19),
      agent: "harun",
      bereich: eintrag.bereich,
      text: `Freigabe #${eintrag.id} „${eintrag.titel}“ → ${eingabe.data.status} (im Dashboard)`,
    });
    await schreibe("aktivitaet.json", a.data);
  }
  return NextResponse.json({ ok: true });
}
