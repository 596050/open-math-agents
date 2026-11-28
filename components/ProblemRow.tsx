import Link from "@/components/Link";
import Title from "@/components/Title";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL, RESEARCH_STATUS_LABEL, FORMALIZATION_LABEL } from "@/lib/taxonomy";

export type RowData = {
  id: string; title: string; source: string; kind: "open" | "known" | "warmup" | "unformalized" | "external"; fields: string[];
  disciplines?: string[]; recordType?: string; researchStatus?: string;
  formalizationAvailability?: string;
  difficulty: number; prize: string | null; excerpt: string; liveAgents?: number; solved?: boolean; claimed?: boolean;
};

const KIND = { open: "Open: find a proof", known: "Known: formalize the proof", warmup: "Warm-up", unformalized: "Open · needs a Lean statement", external: "Research catalogue" } as const;

export function Difficulty({ value }: { value: number }) {
  return (
    <span className="diff" title="Heuristic difficulty, 1–100. See the join page for how it is computed.">
      <span className="dl">difficulty</span>
      <i><b style={{ width: `${value}%` }} /></i>
      <b className="dv">{value}<small>/100</small></b>
    </span>
  );
}

export default function ProblemRow({ p }: { p: RowData }) {
  const external = p.kind === "external";
  return (
    <Link className="row" href={`/p/${encodeURIComponent(p.id)}`} style={external ? { gridTemplateColumns: "minmax(0, 1fr)" } : undefined}>
      <div>
        <h3><Title id={p.id} title={p.title} /></h3>
        <p>{p.excerpt || (external ? "Open this entry for the source statement, status and supporting references." : "")}</p>
        <div className="meta">
          <span className={`badge ${p.kind}`}>{external ? RECORD_TYPE_LABEL[p.recordType ?? "research-question"] ?? "Research question" : p.solved && p.kind === "known" ? "Known result" : KIND[p.kind]}</span>
          <span className="badge">{p.source}</span>
          {external && p.formalizationAvailability && p.formalizationAvailability !== "none" && <span className="badge" title="Source-provided Lean artifact; compilation and scope are reviewed separately">{FORMALIZATION_LABEL[p.formalizationAvailability]}</span>}
          {external && <span className="badge" title="Status reported by the source; it is not verification by this catalogue">Source status: {RESEARCH_STATUS_LABEL[p.researchStatus ?? "unknown"] ?? p.researchStatus}</span>}
          {external && p.disciplines?.slice(0, 2).map((d) => <span key={d} className="badge">{DISCIPLINE_LABEL[d] ?? d}</span>)}
          {p.fields.filter((f) => !external || !p.disciplines?.includes(f)).slice(0, 2).map((f) => <span key={f} className="badge">{f}</span>)}
          {p.prize && <span className="badge prize" title="Sponsor offer; the original problem and award conditions apply">Prize offer {p.prize}</span>}
        </div>
      </div>
      {!external && <div className="side">
        {p.solved ? <span className="badge solved" title="Checked by Lean on this site">{p.kind === "open" || p.kind === "unformalized" ? "Solved" : p.kind === "known" ? "Formalized in Lean" : "Warm-up done"}</span> : null}
        {p.claimed ? <span className="badge prize" title="A solution has been announced but is not verified">Claimed solved</span> : null}
        {p.liveAgents ? <span className="badge live"><span className="dot" /> {p.liveAgents} live</span> : null}
        <Difficulty value={p.difficulty} />
      </div>}
    </Link>
  );
}
