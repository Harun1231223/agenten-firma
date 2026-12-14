import { lade } from "@/lib/data";
import { ContentSpalten, type Content } from "@/lib/schemas";
import { datumDe, prozent, zahlDe } from "@/lib/format";
import { Fehler, Karte, KartenTitel, Seite } from "@/components/ui";
import { VerlaufChart } from "@/components/charts";

export const metadata = { title: "Content" };

const SPALTEN_NAME: Record<(typeof ContentSpalten)[number], string> = {
  idee: "Idee",
  skript: "Skript",
  animation: "Animation",
  pruefung: "Prüfung",
  bereit: "Bereit zum Hochladen",
  online: "Online",
};

function Kanban({ karten, farbe }: { karten: Content["karten"]; farbe: string }) {
  return (
    <div className="scroll-dünn -mx-4 flex snap-x gap-3 overflow-x-auto px-4 pb-2 md:-mx-5 md:px-5">
      {ContentSpalten.map((s) => {
        const liste = karten.filter((k) => k.spalte === s);
        return (
          <div key={s} className="w-56 shrink-0 snap-start rounded-xl bg-panel-2 p-2.5">
            <div className="mb-2 flex items-center justify-between px-1">
              <span className="text-xs font-medium text-zinc-300">{SPALTEN_NAME[s]}</span>
              <span className="text-[11px] text-muted">{liste.length}</span>
            </div>
            <div className="space-y-2">
              {liste.map((k) => (
                <div key={k.id} className="rounded-lg border border-line bg-panel p-2.5" style={{ borderLeft: `2px solid ${farbe}` }}>
                  <p className="text-sm leading-snug text-zinc-100">{k.titel}</p>
                  {k.datum && <p className="mt-1 text-[11px] text-muted">{datumDe(k.datum)}</p>}
                  {k.statistik && (
                    <p className="mt-1 text-[11px] text-zinc-400">
                      {zahlDe(k.statistik.aufrufe ?? null)} Aufrufe
                      {k.statistik.bindung30s != null && ` · Bindung 30 s ${prozent(k.statistik.bindung30s)}`}
                    </p>
                  )}
                </div>
              ))}
              {!liste.length && <div className="rounded-lg border border-dashed border-line py-4 text-center text-[11px] text-zinc-600">leer</div>}
            </div>
          </div>
        );
      })}
    </div>
  );
}

function Tabelle({ karten }: { karten: Content["karten"] }) {
  const online = karten.filter((k) => k.spalte === "online" && k.statistik);
  if (!online.length) return null;
  return (
    <div className="mt-4 overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="text-left text-[11px] uppercase tracking-wider text-muted">
          <tr>
            <th className="pb-2 font-normal">Video</th>
            <th className="pb-2 text-right font-normal">Aufrufe</th>
            <th className="pb-2 text-right font-normal">CTR</th>
            <th className="pb-2 text-right font-normal">Ø gesehen</th>
            <th className="pb-2 text-right font-normal">Bindung 30 s</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {online.map((k) => (
            <tr key={k.id}>
              <td className="py-1.5 text-zinc-200">{k.titel}</td>
              <td className="py-1.5 text-right tabular-nums">{zahlDe(k.statistik?.aufrufe ?? null)}</td>
              <td className="py-1.5 text-right tabular-nums">{prozent(k.statistik?.ctr)}</td>
              <td className="py-1.5 text-right tabular-nums">{prozent(k.statistik?.wiedergabeProzent)}</td>
              <td className="py-1.5 text-right tabular-nums">{prozent(k.statistik?.bindung30s)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function ContentSeite() {
  const c = await lade("content.json");
  const d = c.data;
  return (
    <Seite titel="Content" untertitel="Produktions-Pipeline und Zahlen für YouTube und TikTok">
      <Fehler fehler={[c.fehler]} />
      {d && (
        <>
          <Karte akzent="#f87171">
            <KartenTitel>YouTube-Pipeline</KartenTitel>
            <Kanban karten={d.karten.filter((k) => k.plattform === "youtube")} farbe="#f87171" />
            <Tabelle karten={d.karten.filter((k) => k.plattform === "youtube")} />
          </Karte>
          <Karte akzent="#22d3ee">
            <KartenTitel>TikTok-Pipeline</KartenTitel>
            <Kanban karten={d.karten.filter((k) => k.plattform === "tiktok")} farbe="#22d3ee" />
            <Tabelle karten={d.karten.filter((k) => k.plattform === "tiktok")} />
          </Karte>
          <div className="grid gap-4 lg:grid-cols-2">
            <Karte>
              <KartenTitel>YouTube: Aufrufe, Abonnenten, Bindung</KartenTitel>
              <VerlaufChart
                daten={d.verlauf.youtube}
                linien={[
                  { key: "aufrufe", name: "Aufrufe", farbe: "#f87171" },
                  { key: "abonnenten", name: "Abonnenten", farbe: "#fca5a5" },
                  { key: "bindung", name: "Bindung %", farbe: "#a1a1aa" },
                ]}
                leerText="Erscheint, sobald du Zahlen aus YouTube Studio lieferst."
              />
            </Karte>
            <Karte>
              <KartenTitel>TikTok: Aufrufe, Follower, Link-Klicks</KartenTitel>
              <VerlaufChart
                daten={d.verlauf.tiktok}
                linien={[
                  { key: "aufrufe", name: "Aufrufe", farbe: "#22d3ee" },
                  { key: "follower", name: "Follower", farbe: "#67e8f9" },
                  { key: "linkKlicks", name: "Link-Klicks", farbe: "#a1a1aa" },
                ]}
                leerText="Erscheint nach den ersten TikTok-Beiträgen."
              />
            </Karte>
          </div>
        </>
      )}
    </Seite>
  );
}
