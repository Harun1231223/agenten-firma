import { CheckCircle2, AlertTriangle, HelpCircle } from "lucide-react";
import { Badge } from "@/components/ui";

const BELEG = {
  zahlen: { text: "Belegt mit Zahlen", farbe: "#4ade80", Icon: CheckCircle2 },
  teilweise: { text: "Teilweise belegt", farbe: "#facc15", Icon: AlertTriangle },
  vermutung: { text: "Nur Vermutung", farbe: "#fb923c", Icon: HelpCircle },
} as const;

export function BelegBadge({ beleg }: { beleg: keyof typeof BELEG }) {
  const b = BELEG[beleg];
  return (
    <Badge farbe={b.farbe} className="!text-xs">
      <b.Icon className="h-3.5 w-3.5" aria-hidden />
      {b.text}
    </Badge>
  );
}
