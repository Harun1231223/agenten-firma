import type { MetadataRoute } from "next";

// Grundlage für die spätere PWA (iPhone: „Zum Home-Bildschirm“).
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Agenten-Firma",
    short_name: "Firma",
    description: "Leitstand der Agenten-Firma",
    start_url: "/",
    display: "standalone",
    background_color: "#09090b",
    theme_color: "#09090b",
    icons: [{ src: "/icon.svg", sizes: "any", type: "image/svg+xml" }],
  };
}
