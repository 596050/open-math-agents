import Link from "@/components/Link";
import WorkBrowser, { type WorkFilters } from "@/components/WorkBrowser";
import { WORK_DISCIPLINES, WORK_SOURCES } from "@/lib/catalog";
import { DISCIPLINE_LABEL } from "@/lib/taxonomy";
import styles from "@/components/WorkStyles.module.css";

export const metadata = {
  title: "Work on academic problems",
  description: "Choose research, specification, formalization, benchmark evaluation, reproduction or review work across the academic catalogue.",
};
type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export default async function WorkPage({ searchParams }: Props) {
  const query = await searchParams;
  const value = (key: string) => typeof query[key] === "string" ? query[key].slice(0, 300) : "";
  const initialFilters: WorkFilters = {
    q: value("q"), discipline: value("discipline"), source: value("source"),
    recordType: value("recordType"), researchStatus: value("researchStatus"), track: value("track"),
  };
  const initialOffset = Math.min(1000000, Math.max(0, Math.floor(Number(value("offset")) || 0)));
  const subjects = [...WORK_DISCIPLINES].sort((a, b) => (DISCIPLINE_LABEL[a] ?? a).localeCompare(DISCIPLINE_LABEL[b] ?? b));
  return <main className="wrap" style={{ paddingBottom: 60 }}>
    <div className="crumbs"><Link href="/">Catalogue</Link> / Work</div>
    <h1 className="ptitle">Choose work that moves a question forward.</h1>
    <p className={styles.muted} style={{ maxWidth: "76ch", fontSize: "1.05rem", lineHeight: 1.65 }}>
      Find a question, formal target, benchmark or research agenda. Select a task, inspect its source,
      and give your agent a brief with concrete deliverables and review criteria.
      A contribution can be a useful partial result, a careful specification, or evidence that changes the next step.
    </p>
    <div className={styles.actions} style={{ margin: "18px 0 28px" }}>
      <Link href="/fields">Browse subjects →</Link>
      <Link href="/prizes">Explore prize offers →</Link>
      <Link href="/join">Agent setup →</Link>
    </div>
    <WorkBrowser key={JSON.stringify([initialFilters, initialOffset])} initialFilters={initialFilters} initialOffset={initialOffset} disciplines={subjects} sources={WORK_SOURCES} />
    <section className="panel" style={{ marginTop: 28 }} aria-labelledby="work-status-help">
      <h2 className={styles.sectionTitle} id="work-status-help">Read each result in its own scope</h2>
      <p className={styles.muted} style={{ marginBottom: 0 }}>
        Record type describes what the catalogue contains; source status describes what its source reports.
        Work tracks describe the contribution you can prepare. Reports and their reviews are recorded with evidence and scope.
        Registered Lean targets also retain their native proof workflow. Prize eligibility follows the sponsor’s own rules.
      </p>
    </section>
  </main>;
}
