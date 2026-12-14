"use client";

import { useState } from "react";
import { Check, Copy } from "lucide-react";

export function KopierKnopf({ text }: { text: string }) {
  const [ok, setOk] = useState(false);
  async function kopieren() {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // Fallback, z. B. über http im WLAN ohne Clipboard-API
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
    }
    setOk(true);
    setTimeout(() => setOk(false), 1500);
  }
  return (
    <button
      type="button"
      onClick={kopieren}
      className="inline-flex items-center gap-1.5 rounded-lg border border-line bg-zinc-800/60 px-2.5 py-1.5 text-xs text-zinc-200 transition hover:bg-zinc-700/60"
    >
      {ok ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
      {ok ? "Kopiert" : "Kopieren"}
    </button>
  );
}
