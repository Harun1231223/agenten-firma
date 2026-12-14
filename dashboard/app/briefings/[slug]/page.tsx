import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { leseBriefing } from "@/lib/data";
import { Karte, Seite } from "@/components/ui";
import { Markdown } from "@/components/markdown";

export default async function BriefingSeite({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const text = await leseBriefing(slug);
  if (!text) notFound();
  const titel = text.match(/^#\s+(.+)$/m)?.[1] ?? slug;
  const ohneTitel = text.replace(/^#\s+.+$/m, "").trim();
  return (
    <Seite
      titel={titel}
      aktion={
        <Link href="/briefings" className="inline-flex items-center gap-1 text-sm text-zinc-400 hover:text-zinc-200">
          <ArrowLeft className="h-4 w-4" /> alle Briefings
        </Link>
      }
    >
      <Karte>
        <Markdown text={ohneTitel} />
      </Karte>
    </Seite>
  );
}
