import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export function Markdown({ text }: { text: string }) {
  return (
    <div className="prose prose-invert prose-sm max-w-none prose-headings:tracking-tight prose-a:text-violet-300 prose-table:text-xs prose-th:text-zinc-300 prose-td:align-top prose-code:text-violet-200 prose-code:before:content-none prose-code:after:content-none">
      <div className="overflow-x-auto">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown>
      </div>
    </div>
  );
}
