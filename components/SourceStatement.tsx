import { renderStatement, renderTitle } from "@/lib/render";

/** Source prose is escaped and math uses KaTeX trust=false. Imported HTML is never trusted. */
export default function SourceStatement({ text, format }: { text: string; format?: string }) {
  if (["lean", "tptp", "turing-machine", "smtlib", "ari"].includes(format ?? "")) return <pre className="lean" style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{text}</pre>;
  if (format === "text") return <div className="statement" style={{ whiteSpace: "pre-wrap" }}>{text}</div>;
  const normalized = format === "latex"
    ? text.replace(/\\\(([\s\S]*?)\\\)/g, (_match, tex: string) => `$${tex}$`)
      .replace(/\\begin\{(equation\*?|align\*?|gather\*?)\}([\s\S]*?)\\end\{\1\}/g,
        (_match, environment: string, tex: string) => environment.startsWith("align")
          ? `$$\\begin{aligned}${tex}\\end{aligned}$$` : `$$${tex}$$`)
    : text;
  const blocks = normalized.replace(/```math\s*\n([\s\S]*?)\n```/g, (_match, tex: string) => `$$${tex}$$`)
    .split(/^#{1,6}\s+(.+)$/m);
  return <div className="statement">{blocks.map((block, i) => i % 2
    ? <h3 key={i} style={{ fontSize: "1.12rem", fontFamily: "var(--sans)", margin: "24px 0 12px" }} dangerouslySetInnerHTML={{ __html: renderTitle(block) }} />
    : <div key={i} dangerouslySetInnerHTML={{ __html: renderStatement(block) }} />)}</div>;
}
