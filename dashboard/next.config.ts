import type { NextConfig } from "next";
import { networkInterfaces } from "node:os";
import path from "node:path";

// Für `npm run dashboard:handy`: eigene WLAN-Adressen erlauben, damit das iPhone die Seite vollständig lädt.
const eigeneAdressen = Object.values(networkInterfaces())
  .flat()
  .filter((n) => n && n.family === "IPv4" && !n.internal)
  .map((n) => n!.address);

const nextConfig: NextConfig = {
  turbopack: { root: path.resolve(__dirname) },
  poweredByHeader: false,
  devIndicators: false,
  allowedDevOrigins: eigeneAdressen,
};

export default nextConfig;
