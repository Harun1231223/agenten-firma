// Schemata für data/*.json. Einzige Quelle für Zahlen und Status.
// Wer ein Schema ändert, passt die JSON-Dateien an und führt `npm run check-data` aus.
import { z } from "zod";

const datum = z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Datum im Format JJJJ-MM-TT");
const zahl = z.number().nullable();

export const BereichId = z.enum(["trading", "spiele", "youtube", "tiktok", "apps"]);
export const BereichOderFirma = z.enum(["trading", "spiele", "youtube", "tiktok", "apps", "firma"]);

export const BereicheSchema = z.object({
  stand: datum,
  bereiche: z.array(
    z.object({
      id: BereichId,
      name: z.string(),
      untertitel: z.string(),
      ampel: z.enum(["laeuft", "stockt", "beenden", "wartet"]),
      fokus: z.enum(["haupt", "neben", "ruht"]),
      stufeAktuell: z.string(),
      stufen: z.array(
        z.object({
          id: z.string(),
          name: z.string(),
          frist: datum.nullable(),
          status: z.enum(["offen", "aktiv", "erledigt"]),
        }),
      ),
      naechsterSchritt: z.string(),
      bewertung: z.enum(["weiter", "mehr-ressourcen", "beenden"]),
      notiz: z.string().nullable(),
    }),
  ),
});

export const KontingentSchema = z.object({
  wochen: z.array(
    z.object({
      woche: datum,
      fokus: z.array(BereichOderFirma),
      verteilung: z.array(
        z.object({
          bereich: BereichOderFirma,
          anteil: z.number().min(0).max(100),
          aufgaben: z.string(),
          // Lauf-Budget des Teams in dieser Woche (Agenten-Läufe, davon Opus), optional
          laeufe: z.object({ gesamt: z.number().int().min(0), opus: z.number().int().min(0) }).optional(),
        }),
      ),
      proLimitErreicht: z.boolean().nullable(),
    }),
  ),
  empfehlung: z.string(),
});

export const KennzahlenSchema = z.object({
  metriken: z.array(
    z.object({ id: z.string(), bereich: BereichOderFirma, name: z.string(), einheit: z.string() }),
  ),
  wochen: z.array(z.object({ woche: datum, werte: z.record(z.string(), zahl) })),
});

export const FreigabenSchema = z.object({
  freigaben: z.array(
    z.object({
      id: z.number().int(),
      datum: datum,
      typ: z.enum(["Senden", "Veröffentlichen", "Geld", "Konto anlegen", "Entscheidung", "Rechtsfrage"]),
      bereich: BereichOderFirma,
      titel: z.string(),
      beschreibung: z.string(),
      text: z.string().nullable(),
      datei: z.string().nullable(),
      prioritaet: z.enum(["hoch", "mittel", "niedrig"]),
      dringendBis: datum.nullable(),
      status: z.enum(["offen", "beantwortet", "erledigt", "abgelehnt"]),
      optionen: z.array(z.string()).optional(),
      antwort: z.string().max(2500).optional(),
      beantwortetAm: datum.optional(),
      erledigtAm: datum.optional(),
      notiz: z.string().optional(),
    }),
  ),
});

export const AufgabenSchema = z.object({
  aufgaben: z.array(
    z.object({
      id: z.number().int(),
      bereich: BereichOderFirma,
      titel: z.string(),
      agent: z.string(),
      status: z.enum(["offen", "in_arbeit", "wartet", "erledigt"]),
      bis: datum.nullable(),
    }),
  ),
});

const TradingKennzahlen = z
  .object({
    periode: z.string(),
    rendite: zahl,
    benchmarkRendite: zahl,
    maxDrawdown: zahl,
    sharpe: zahl,
    trades: zahl,
    trefferquote: zahl,
    profitFaktor: zahl,
  })
  .nullable();

const Kurve = z.array(z.object({ datum: datum, bot: z.number(), benchmark: z.number() }));

/** Ein Spielgeld-Konto des Paper-Probelaufs (z. B. S04, S05). Index 100 = Tag vor dem Start. Keine Betraege, nur Prozent. */
const PaperKonto = z.object({
  id: z.string(),
  start: datum,
  letzterLauf: datum.nullable().optional(),
  /** Optional: laeuft, notstopp (Drawdown-Stopp des Kontos) oder gesperrt (STOP-Datei, Daten, Kalender). Fehlt es, zeigt das Dashboard "nicht gemeldet". */
  status: z.enum(["laeuft", "notstopp", "gesperrt"]).optional(),
  statusGrund: z.string().nullable().optional(),
  kurve: Kurve,
  kennzahlen: TradingKennzahlen.optional(),
  offenePositionen: z
    .array(
      z.object({
        symbol: z.string(),
        seit: datum.nullable(),
        ergebnisProzent: z.number(),
        stopAbstandProzent: z.number().nullable(),
      }),
    )
    .optional(),
});

const VarianteStatus = z.enum(["erfuellt", "nicht_erfuellt", "nicht_pruefbar", "ungeprueft"]);

const TradingVarianten = z.object({
  stand: datum,
  zeitraum: z.string(),
  startkapital: z.number(),
  benchmark: z.object({ name: z.string(), renditeProJahr: z.number(), gesamtRendite: z.number(), maxDrawdown: z.number() }),
  versuche: z.object({
    swing: z.object({ verbraucht: z.number(), max: z.number() }),
    daytrading: z.object({ verbraucht: z.number(), max: z.number() }),
    frist: datum,
  }),
  hinweis: z.string(),
  kriterienNamen: z.record(z.string(), z.string()),
  liste: z.array(
    z.object({
      id: z.string(),
      haltedauer: z.enum(["Swing", "Daytrading"]),
      name: z.string(),
      hatGehandelt: z.boolean(),
      renditeProJahr: z.number(),
      vorsprungPp: z.number(),
      gesamtRendite: z.number(),
      maxDrawdown: z.number(),
      trades: z.number(),
      bargeldFenster: z.number(),
      kriterien: z.record(z.string(), z.object({ status: VarianteStatus, anmerkung: z.string().optional() })),
    }),
  ),
  /** Monatswerte, Index 100 = Start. Nur gehandelte Varianten plus SPUS. */
  kurve: z.array(z.object({ datum: z.string() }).catchall(z.union([z.string(), z.number()]))),
});

export const TradingSchema = z.object({
  stufe: z.enum(["T0", "T1", "T2", "T3", "T4"]),
  benchmark: z.object({ name: z.string(), symbol: z.string().nullable() }),
  kriterienBestaetigt: z.boolean(),
  kriterien: z.array(
    z.object({
      stufe: z.string(),
      kriterium: z.string(),
      ziel: z.string(),
      wert: z.string().nullable(),
      status: z.enum(["erfuellt", "nicht_erfuellt", "ungeprueft"]),
    }),
  ),
  kennzahlen: z.object({ backtest: TradingKennzahlen, paper: TradingKennzahlen, live: TradingKennzahlen }),
  varianten: TradingVarianten.optional(),
  kurven: z.object({ backtest: Kurve, paper: Kurve }),
  /** Optional: alle Paper-Konten einzeln (kurven.paper und kennzahlen.paper fassen nur das Hauptkonto). */
  paperKonten: z.array(PaperKonto).optional(),
  trades: z.array(
    z.object({
      zeit: z.string(),
      quelle: z.enum(["backtest", "paper", "live"]),
      symbol: z.string(),
      richtung: z.enum(["kauf", "verkauf"]),
      menge: z.number(),
      preis: z.number(),
      gebuehr: z.number(),
      ergebnis: zahl.optional(),
      begruendung: z.string(),
      /** Optional: Varianten-ID des Kontos (Paper), z. B. "S05". */
      variante: z.string().optional(),
    }),
  ),
  hinweis: z.string().nullable(),
});

export const HalalListeSchema = z.object({
  standard: z.string().nullable(),
  bestaetigt: z.boolean(),
  letzteAktualisierung: datum.nullable(),
  quelle: z.string().nullable(),
  aktien: z.array(
    z.object({
      symbol: z.string(),
      name: z.string(),
      status: z.enum(["erlaubt", "ausgeschlossen", "zweifel"]),
      grund: z.string(),
      geprueft: datum,
    }),
  ),
});

const Statistik = z
  .object({
    aufrufe: zahl.optional(),
    ctr: zahl.optional(),
    wiedergabeProzent: zahl.optional(),
    bindung30s: zahl.optional(),
    likes: zahl.optional(),
    linkKlicks: zahl.optional(),
  })
  .nullable();

export const ContentSpalten = ["idee", "skript", "animation", "pruefung", "bereit", "online"] as const;

export const ContentSchema = z.object({
  karten: z.array(
    z.object({
      id: z.string(),
      plattform: z.enum(["youtube", "tiktok"]),
      titel: z.string(),
      spalte: z.enum(ContentSpalten),
      datei: z.string().nullable(),
      datum: datum.nullable(),
      statistik: Statistik,
    }),
  ),
  verlauf: z.object({
    youtube: z.array(z.object({ datum: datum, aufrufe: zahl, abonnenten: zahl, bindung: zahl.optional() })),
    tiktok: z.array(z.object({ datum: datum, aufrufe: zahl, follower: zahl, linkKlicks: zahl.optional() })),
  }),
});

export const ProjekteSchema = z.object({
  projekte: z.array(
    z.object({
      id: z.string(),
      bereich: z.enum(["spiele", "apps"]),
      name: z.string(),
      plattform: z.string(),
      status: z.string(),
      beschreibung: z.string(),
      prototyp: z.object({ version: z.string(), datum: datum, starten: z.string() }).nullable(),
      tests: z.array(
        z.object({ datum: datum, tester: z.string(), ergebnis: z.string(), note: zahl }),
      ),
      kennzahlen: z.record(z.string(), zahl),
    }),
  ),
});

export const AktivitaetSchema = z.object({
  eintraege: z.array(
    z.object({ zeit: z.string(), agent: z.string(), bereich: BereichOderFirma, text: z.string() }),
  ),
});

const RecherchenSchema = z.object({
  recherchen: z.array(
    z.object({
      id: z.string(),
      datum: datum,
      bereich: BereichOderFirma,
      titel: z.string(),
      frage: z.string(),
      kurzfassung: z.string(),
      empfehlung: z.string().nullable(),
      beleg: z.enum(["zahlen", "teilweise", "vermutung"]),
      belegHinweis: z.string(),
      status: z.enum(["aktuell", "ueberholt", "verworfen"]),
      ersetztDurch: z.string().nullable(),
      entscheidung: z.string().nullable(),
      zahlen: z.array(z.object({ wert: z.string(), bedeutung: z.string(), quelle: z.string().nullable() })),
      optionen: z.array(
        z.object({
          name: z.string(),
          urteil: z.enum(["empfohlen", "moeglich", "abgelehnt"]),
          pro: z.array(z.string()),
          contra: z.array(z.string()),
        }),
      ),
      offeneFragen: z.array(z.string()),
      freigaben: z.array(z.number().int()),
      datei: z.string(),
    }),
  ),
});

export const DATEIEN = {
  "bereiche.json": BereicheSchema,
  "kontingent.json": KontingentSchema,
  "kennzahlen.json": KennzahlenSchema,
  "freigaben.json": FreigabenSchema,
  "aufgaben.json": AufgabenSchema,
  "trading.json": TradingSchema,
  "halal-liste.json": HalalListeSchema,
  "content.json": ContentSchema,
  "projekte.json": ProjekteSchema,
  "aktivitaet.json": AktivitaetSchema,
  "recherchen.json": RecherchenSchema,
} as const;

export type Bereiche = z.infer<typeof BereicheSchema>;
export type Bereich = Bereiche["bereiche"][number];
export type Kontingent = z.infer<typeof KontingentSchema>;
export type Kennzahlen = z.infer<typeof KennzahlenSchema>;
export type Freigaben = z.infer<typeof FreigabenSchema>;
export type Freigabe = Freigaben["freigaben"][number];
export type Aufgaben = z.infer<typeof AufgabenSchema>;
export type Trading = z.infer<typeof TradingSchema>;
export type HalalListe = z.infer<typeof HalalListeSchema>;
export type Content = z.infer<typeof ContentSchema>;
export type Projekte = z.infer<typeof ProjekteSchema>;
export type Aktivitaet = z.infer<typeof AktivitaetSchema>;
export type Recherchen = z.infer<typeof RecherchenSchema>;
export type Recherche = Recherchen["recherchen"][number];
