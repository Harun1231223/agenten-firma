import Link from "next/link";
import { Seite } from "@/components/ui";

export default function NichtGefunden() {
  return (
    <Seite titel="Nicht gefunden">
      <Link href="/" className="text-sm text-violet-300 hover:underline">
        Zur Übersicht
      </Link>
    </Seite>
  );
}
