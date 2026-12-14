// Prüft alle data/*.json gegen die Schemata. Aufruf: npm run check-data (im Hauptordner oder in dashboard/)
import fs from "node:fs";
import path from "node:path";
import { DATEIEN } from "../lib/schemas";

const dataDir = path.resolve(__dirname, "..", "..", "data");
let fehler = 0;

for (const [datei, schema] of Object.entries(DATEIEN)) {
  const pfad = path.join(dataDir, datei);
  if (!fs.existsSync(pfad)) {
    console.error(`✗ ${datei}: fehlt`);
    fehler++;
    continue;
  }
  let json: unknown;
  try {
    json = JSON.parse(fs.readFileSync(pfad, "utf-8"));
  } catch (e) {
    console.error(`✗ ${datei}: kein gültiges JSON (${(e as Error).message})`);
    fehler++;
    continue;
  }
  const r = schema.safeParse(json);
  if (r.success) {
    console.log(`✓ ${datei}`);
  } else {
    fehler++;
    for (const issue of r.error.issues.slice(0, 5)) {
      console.error(`✗ ${datei} → ${issue.path.join(".") || "(Wurzel)"}: ${issue.message}`);
    }
  }
}

// Unbekannte Dateien melden, damit nichts ungeprüft bleibt
for (const d of fs.readdirSync(dataDir)) {
  if (d.endsWith(".json") && !(d in DATEIEN)) console.warn(`! ${d}: kein Schema (wird vom Dashboard ignoriert)`);
}

if (fehler) {
  console.error(`\n${fehler} Datei(en) fehlerhaft.`);
  process.exit(1);
}
console.log("\nAlle Daten gültig.");
