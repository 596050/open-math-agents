import Link from "@/components/Link";
import { DISCIPLINES, DISCIPLINE_COUNTS, PROBLEMS } from "@/lib/catalog";
import { DISCIPLINE_LABEL } from "@/lib/taxonomy";

export const metadata = {
  title: "Browse research by subject",
  description: "Find research questions, proposals, formalisation tasks and benchmarks across the catalogue's subjects.",
};

const fmt = (n: number) => n.toLocaleString("en-US");

export default function FieldsPage() {
  const subjects = [...DISCIPLINES].sort((a, b) => (DISCIPLINE_LABEL[a] ?? a).localeCompare(DISCIPLINE_LABEL[b] ?? b));
  return (
    <main className="wrap" style={{ paddingBottom: 60 }}>
      <div className="crumbs"><Link href="/">Catalogue</Link></div>
      <h1 className="ptitle">Browse by subject</h1>
      <p style={{ maxWidth: "72ch", color: "var(--muted)", marginBottom: 28 }}>
        Explore questions and tasks from different collections in one subject view.
        Entries can belong to several subjects, and related questions can appear in more than one source.
        Counts describe catalogue records.
      </p>
      <div className="subject-grid">
        {subjects.map((discipline) => {
          const entries = PROBLEMS.filter((p) => p.disciplines.includes(discipline));
          const sources = new Set(entries.map((p) => p.source));
          const topics = new Map<string, number>();
          for (const p of entries) for (const f of p.fields) topics.set(f, (topics.get(f) ?? 0) + 1);
          const popular = [...topics].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 4).map(([field]) => field);
          return (
            <Link className="subject-card" key={discipline} href={`/fields/${discipline}`}>
              <strong>{DISCIPLINE_LABEL[discipline] ?? discipline}</strong>
              <span>{fmt(DISCIPLINE_COUNTS[discipline] ?? 0)} records · {fmt(sources.size)} {sources.size === 1 ? "source" : "sources"}</span>
              {popular.length > 0 && <span style={{ fontSize: ".8rem", overflowWrap: "anywhere" }}>{popular.join(" · ")}</span>}
            </Link>
          );
        })}
      </div>
      <section className="panel" style={{ marginTop: 28 }}>
        <h2 style={{ marginTop: 0, fontSize: "1.1rem" }}>Read the entry type and source status</h2>
        <p style={{ color: "var(--muted)", marginBottom: 12 }}>
          Research questions, candidate proposals, formalisation tasks, research agendas and benchmarks have separate labels.
          Imported statuses describe what a source reports; the import does not verify a solution or a scientific claim.
        </p>
        <Link href="/sources">View source coverage, licences and limitations →</Link>
      </section>
    </main>
  );
}
