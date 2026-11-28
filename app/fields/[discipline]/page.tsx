import { notFound } from "next/navigation";
import Link from "@/components/Link";
import Search from "@/components/Search";
import { DISCIPLINES, FIELDS, PROBLEMS, SOURCES, search, withExcerpts } from "@/lib/catalog";
import { getLiveMap, getStats } from "@/lib/db";
import { shownSolved } from "@/lib/outcome";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL } from "@/lib/taxonomy";

type Props = { params: Promise<{ discipline: string }> };
const fmt = (n: number) => n.toLocaleString("en-US");
export const revalidate = 300;

export async function generateMetadata({ params }: Props) {
  const { discipline } = await params;
  const label = DISCIPLINE_LABEL[discipline];
  return DISCIPLINES.includes(discipline) ? {
    title: `${label} research catalogue`,
    description: `Browse ${label.toLowerCase()} questions, proposals, formalisation tasks and benchmarks with source links and research status.`,
  } : {};
}

export default async function DisciplinePage({ params }: Props) {
  const { discipline } = await params;
  if (!DISCIPLINES.includes(discipline)) notFound();
  const entries = PROBLEMS.filter((p) => p.disciplines.includes(discipline));
  const sources = new Set(entries.map((p) => p.source));
  const types = new Map<string, number>();
  const counts: Record<string, number> = { open: 0, known: 0, warmup: 0, unformalized: 0, external: 0 };
  for (const p of entries) {
    counts[p.kind]++;
    types.set(p.recordType, (types.get(p.recordType) ?? 0) + 1);
  }
  const hasProofTasks = entries.some((p) => p.kind !== "external");
  const [live, solved] = hasProofTasks ? await Promise.all([
    getLiveMap(), getStats().then((stats) => new Set(stats.solved.map((s) => s.problem_id))),
  ]) : [new Map<string, number>(), new Set<string>()];
  const initial = await search({ discipline, kind: "all", sort: "famous", limit: 30, live, solved });
  const cards = await withExcerpts(initial.items);
  return (
    <main className="wrap" style={{ paddingBottom: 60 }}>
      <div className="crumbs"><Link href="/fields">Subjects</Link></div>
      <h1 className="ptitle">{DISCIPLINE_LABEL[discipline] ?? discipline}</h1>
      <p style={{ color: "var(--muted)", maxWidth: "72ch" }}>
        {fmt(entries.length)} catalogue records from {fmt(sources.size)} {sources.size === 1 ? "source" : "sources"}.
        {" "}Use the filters to explore topics, entry types and source-reported progress.
      </p>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: "18px 0" }} aria-label="Entry types in this subject">
        {[...types].sort((a, b) => b[1] - a[1]).map(([type, count]) => (
          <span className="badge" key={type}>{RECORD_TYPE_LABEL[type] ?? type} · {fmt(count)}</span>
        ))}
      </div>
      <p style={{ color: "var(--faint)", fontSize: ".88rem", marginBottom: 24 }}>
        Imported status is attributed to its source and has not been independently verified.
        {" "}<Link href="/sources">Read coverage and limitations.</Link>
      </p>
      <Search key={discipline} sources={SOURCES} fields={FIELDS} disciplines={DISCIPLINES}
        counts={counts} initialDiscipline={discipline} initialKind="all"
        initial={{ total: initial.total, items: cards.map((p) => ({ ...p,
          liveAgents: live.get(p.id) ?? 0,
          solved: p.kind !== "external" && shownSolved(solved, p.kind, p.id),
        })) }} />
    </main>
  );
}
