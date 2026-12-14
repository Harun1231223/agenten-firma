import { leseText } from "@/lib/data";
import { parseBibel } from "@/lib/bibel";
import { Karte, KartenTitel, Leer, Seite } from "@/components/ui";
import { Markdown } from "@/components/markdown";

export const metadata = { title: "Universum" };

export default async function UniversumSeite() {
  const md = await leseText("universum/BIBEL.md");
  if (!md)
    return (
      <Seite titel="Universum">
        <Leer titel="universum/BIBEL.md fehlt" />
      </Seite>
    );
  const bibel = parseBibel(md);
  const satz = bibel.abschnitte.find((a) => a.titel === "In einem Satz");
  const rest = bibel.abschnitte.filter((a) => a.titel !== "In einem Satz" && a.titel !== "Log");

  return (
    <Seite titel="Universum" untertitel={bibel.status ?? undefined}>
      {satz && satz.inhalt && !satz.inhalt.startsWith("(") && (
        <Karte akzent="#a78bfa">
          <p className="text-lg leading-relaxed text-zinc-100 md:text-xl">{satz.inhalt}</p>
        </Karte>
      )}

      <section>
        <h2 className="mb-3 text-xs font-medium uppercase tracking-wider text-muted">Figuren</h2>
        {bibel.figuren.length ? (
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {bibel.figuren.map((f) => {
              const c = f.farbe ?? "#a78bfa";
              return (
                <Karte key={f.name} akzent={c}>
                  <div className="flex items-center gap-3">
                    <div
                      className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl text-2xl font-bold text-zinc-950"
                      style={{ background: `linear-gradient(135deg, ${c}, ${c}99)`, boxShadow: `0 8px 24px ${c}40` }}
                      aria-hidden
                    >
                      {f.name.charAt(0)}
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-zinc-50">{f.name}</h3>
                      <p className="text-xs text-muted">{f.felder.find((x) => x.label === "Rolle")?.wert}</p>
                    </div>
                  </div>
                  <dl className="mt-4 space-y-2 text-sm">
                    {f.felder
                      .filter((x) => x.label !== "Rolle")
                      .map((x) => (
                        <div key={x.label}>
                          <dt className="text-[11px] uppercase tracking-wider" style={{ color: c }}>
                            {x.label}
                          </dt>
                          <dd className="text-zinc-300">{x.wert}</dd>
                        </div>
                      ))}
                  </dl>
                </Karte>
              );
            })}
          </div>
        ) : (
          <Leer titel="Noch keine Figuren" text="Der Writers' Room entwickelt sie in Y0, nachdem du Humor und Genres beantwortet hast." />
        )}
      </section>

      <div className="grid gap-4 lg:grid-cols-2">
        {rest.map((a) => (
          <Karte key={a.titel}>
            <KartenTitel>{a.titel}</KartenTitel>
            <Markdown text={a.inhalt} />
          </Karte>
        ))}
      </div>
    </Seite>
  );
}
