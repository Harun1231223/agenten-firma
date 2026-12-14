import type { Metadata, Viewport } from "next";
import "./globals.css";
import { Navigation } from "@/components/nav";
import { lade } from "@/lib/data";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: { default: "Agenten-Firma", template: "%s · Agenten-Firma" },
  description: "Leitstand der Agenten-Firma",
  appleWebApp: { capable: true, title: "Firma", statusBarStyle: "black-translucent" },
  robots: { index: false, follow: false },
};

export const viewport: Viewport = {
  themeColor: "#09090b",
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const f = await lade("freigaben.json");
  const offen = f.data?.freigaben.filter((x) => x.status === "offen").length ?? 0;
  return (
    <html lang="de">
      <body className="min-h-dvh font-sans">
        <div className="flex min-h-dvh">
          <Navigation offeneFreigaben={offen} />
          <main className="min-w-0 flex-1">{children}</main>
        </div>
      </body>
    </html>
  );
}
