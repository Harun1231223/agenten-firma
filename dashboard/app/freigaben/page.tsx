import { lade, READONLY } from "@/lib/data";
import { Fehler, Seite } from "@/components/ui";
import { FreigabenListe } from "@/components/freigaben-liste";

export const metadata = { title: "Freigaben" };

export default async function FreigabenSeite() {
  const f = await lade("freigaben.json");
  return (
    <Seite titel="Freigaben" untertitel="Alles, was du senden, freigeben oder entscheiden musst. Sortiert nach Dringlichkeit.">
      <Fehler fehler={[f.fehler]} />
      {f.data && <FreigabenListe freigaben={f.data.freigaben} nurLesen={READONLY} />}
    </Seite>
  );
}
