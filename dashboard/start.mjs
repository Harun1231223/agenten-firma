// Startet das Dashboard mit einem Befehl: `npm run dashboard` im Hauptordner.
// Beim ersten Mal werden die Pakete installiert. `--lan` macht es im WLAN erreichbar (für das iPhone).
import { spawn, spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { networkInterfaces } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const dir = path.dirname(fileURLToPath(import.meta.url));
const lan = process.argv.includes("--lan");
const port = process.env.PORT ?? "3000";
// Ein fester Befehl als Zeichenkette (keine Nutzereingaben), damit es unter Windows und macOS gleich läuft
const run = (cmd, opts) => spawnSync(cmd, { cwd: dir, shell: true, ...opts });

if (!existsSync(path.join(dir, "node_modules"))) {
  console.log("Erster Start: installiere Pakete (einmalig, ca. 1 Minute) ...");
  const r = run("npm install --no-audit --no-fund", { stdio: "inherit" });
  if (r.status !== 0) process.exit(r.status ?? 1);
}

const check = run("npm run --silent check-data", { stdio: "pipe", encoding: "utf-8" });
if (check.status !== 0) {
  console.warn("\nWarnung: Einige Dateien in data/ sind fehlerhaft. Das Dashboard zeigt das an.\n" + (check.stderr || check.stdout));
}

if (!/^\d+$/.test(port)) throw new Error("PORT muss eine Zahl sein");
// Standard: nur auf diesem PC erreichbar. Mit --lan auch im WLAN.
const befehl = `npx next dev -p ${port} -H ${lan ? "0.0.0.0" : "127.0.0.1"}`;

console.log(`\nDashboard: http://localhost:${port}`);
if (lan) {
  for (const netz of Object.values(networkInterfaces()).flat()) {
    if (netz && netz.family === "IPv4" && !netz.internal) console.log(`Im WLAN (iPhone): http://${netz.address}:${port}`);
  }
  console.log("Hinweis: Im WLAN-Modus kann jedes Gerät im selben Netz das Dashboard öffnen. Nur im Heimnetz nutzen.");
}
console.log("Beenden mit Strg+C\n");

const kind = spawn(befehl, { cwd: dir, stdio: "inherit", shell: true });
kind.on("exit", (code) => process.exit(code ?? 0));
