import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import Link from "@/components/Link";
import SourceStatement from "@/components/SourceStatement";
import WorkCopy from "@/components/WorkCopy";
import WorkControls from "@/components/WorkControls";
import PrizeOffers from "@/components/PrizeOffers";
import { getWorkFull, resolveWorkId } from "@/lib/catalog";
import { idParam } from "@/lib/params";
import { plain, renderTitle } from "@/lib/render";
import { SITE, REPO_URL } from "@/lib/site";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL, RESEARCH_STATUS_LABEL } from "@/lib/taxonomy";
import { taskFor, workProfile, type WorkTrack } from "@/lib/workflow-core";
import styles from "@/components/WorkStyles.module.css";

export const dynamicParams = true;
export function generateStaticParams() { return []; }
export const revalidate = 120;
type Props = { params: Promise<{ id: string }>; searchParams: Promise<Record<string, string | string[] | undefined>> };
const label = (labels: Record<string, string>, value: string) => labels[value] ?? value.replace(/[-_]/g, " ");
const readable = (value: string | undefined) => value?.replace(/[-_]/g, " ") ?? "Not provided";
function webUrl(value: unknown): string | null {
  if (typeof value !== "string") return null;
  try { const url = new URL(value); return ["https:", "http:"].includes(url.protocol) ? url.href : null; } catch { return null; }
}
const TRACK_HINT: Record<WorkTrack, string> = {
  research: "Develop an argument, analysis or partial result.",
  specify: "Define the target, assumptions and acceptance criteria.",
  formalize: "State a formal target and document its correspondence.",
  benchmark: "Evaluate against an explicit dataset and protocol.",
  reproduce: "Check a source result with a documented method.",
  review: "Assess a claim, source status or available evidence.",
};

function SpecField({ title, value }: { title: string; value?: { state: string; items: string[] } }) {
  return <div>
    <h3>{title}</h3>
    {value?.items.length ? <ul>{value.items.map((item, i) => <li key={i}>{item}</li>)}</ul>
      : <p className={styles.small}>{readable(value?.state)}. Check the source and make this explicit in your contribution.</p>}
  </div>;
}

export async function generateMetadata({ params }: Pick<Props, "params">): Promise<Metadata> {
  const id = idParam((await params).id);
  const p = id ? await getWorkFull(id, { requireDetail: false }) : undefined;
  return p ? { title: `Work on ${plain(p.title, 150)}`, description: `Choose a scoped contribution to ${plain(p.title, 140)}, inspect the source, and prepare evidence for review.`, alternates: { canonical: `/work/${encodeURIComponent(p.id)}` } } : {};
}

export default async function WorkProblemPage({ params, searchParams }: Props) {
  const id = idParam((await params).id);
  if (!id) notFound();
  const query = await searchParams;
  const requestedTrack = typeof query.track === "string" ? query.track : undefined;
  const p = await getWorkFull(id, { requireDetail: false });
  if (!p) {
    const canonical = resolveWorkId(id);
    if (canonical && canonical !== id) redirect(`/work/${encodeURIComponent(canonical)}${requestedTrack ? `?track=${encodeURIComponent(requestedTrack)}` : ""}`);
    notFound();
  }
  const profile = workProfile(p);
  const selectedTask = taskFor(p, requestedTrack);
  const task = selectedTask ?? taskFor(p)!;
  const recordUrl = p.nativeWorkflowAvailable === false ? null : `/p/${encodeURIComponent(p.id)}`;
  const workspaceDataUrl = `/api/work/${encodeURIComponent(p.id)}?track=${task.id}`;
  const brief = `/work/${encodeURIComponent(p.id)}/agent.txt?track=${task.id}`;
  const source = webUrl(p.sourceUrl ?? p.problemSpec?.statement.sourceUrl ?? p.ref);
  const sourceRepository = webUrl(p.sourceRepository);
  const revisionUrl = sourceRepository && p.sourceRevision && /^[a-f0-9]{40}$/i.test(p.sourceRevision)
    ? `${sourceRepository.replace(/\/$/, "")}/commit/${p.sourceRevision}` : null;
  const canDisplay = p.kind !== "external" || p.rights?.mode === "full-text" || p.rights?.mode === "summary";
  const statement = p.problemSpec?.statement.text || p.statement;
  const format = p.problemSpec?.statement.format || p.statementFormat;
  const formal = p.formalization;
  const files = [...(formal?.files ?? []), ...(p.problemSpec?.dependencies ?? [])].filter((file, index, all) => all.findIndex((candidate) => candidate.path === file.path && candidate.url === file.url) === index);
  const references = Array.from(new Set((p.references ?? []).flatMap((value) => { const href = webUrl(value); return href ? [href] : []; })));
  const licenseUrl = webUrl(p.rights?.licenseUrl);
  const sourceMetadata = p.sourceMetadata ?? {};
  const supplement = sourceMetadata.physicsSupplement && typeof sourceMetadata.physicsSupplement === "object" ? sourceMetadata.physicsSupplement as Record<string, unknown> : {};
  const nonAtomic = sourceMetadata.atomic_target === false || supplement.assetOnly === true;

  return <main className="wrap">
    <div className="crumbs"><Link href="/work">Academic work</Link> / {recordUrl ? <Link href={recordUrl}>Catalogue record</Link> : p.source}</div>
    <h1 className="ptitle" dangerouslySetInnerHTML={{ __html: renderTitle(p.title) }} />
    <div className={styles.badges}>
      {p.disciplines.map((discipline) => <Link className="badge" href={`/work?discipline=${encodeURIComponent(discipline)}`} key={discipline}>{label(DISCIPLINE_LABEL, discipline)}</Link>)}
      <span className="badge">{label(RECORD_TYPE_LABEL, p.recordType)}</span>
      <span className="badge">Source status: {label(RESEARCH_STATUS_LABEL, p.researchStatus)}</span>
    </div>
    <p className={styles.muted} style={{ maxWidth: "82ch", margin: "20px 0" }}>
      Select a contribution with a clear scope. Read the source and available artifacts, then use the task’s brief to prepare work that another person can assess.
    </p>
    <nav className={styles.actions} aria-label="Workspace sections" style={{ marginBottom: 24 }}>
      <a href="#work-task">Choose a task</a><a href="#work-source">Read the source</a>
      {selectedTask && <><a href="#work-coordinate">Coordinate</a><a href="#work-contribute">Contribute</a><a href="#work-contributions">Reviews</a></>}
    </nav>

    <section id="work-task" className={styles.anchor} aria-labelledby="work-task-title">
      <h2 className={styles.sectionTitle} id="work-task-title">Choose the work you will do</h2>
      {!selectedTask && <p role="alert" className={`${styles.notice} ${styles.error}`}>The requested task is unavailable for this record. Choose one of the supported tasks below to open its brief and controls.</p>}
      <div className={styles.taskGrid}>
        {profile.tasks.map((candidate) => <Link className={styles.taskOption} key={candidate.id} href={`/work/${encodeURIComponent(p.id)}?track=${candidate.id}`} aria-current={selectedTask?.id === candidate.id ? "page" : undefined}>
          <strong>{candidate.label}{candidate.id === profile.defaultTrack ? " · suggested" : ""}</strong>
          <span>{TRACK_HINT[candidate.id]}</span>
        </Link>)}
      </div>
    </section>

    <div className="pgrid">
      <div style={{ minWidth: 0 }}>
        {selectedTask && <section className="panel" aria-labelledby="work-selected-task">
          <h2 className={styles.sectionTitle} id="work-selected-task">{task.label}</h2>
          <p>{task.goal}</p>
          <h3 style={{ fontSize: ".95rem", marginBottom: 8 }}>What to deliver</h3>
          <ul className={styles.list}>{task.deliverables.map((item) => <li key={item}>{item}</li>)}</ul>
          <details className={styles.details}>
            <summary>Acceptance and review criteria</summary>
            <ul className={styles.list}>{task.acceptance.map((item) => <li key={item}>{item}</li>)}</ul>
          </details>
          <div style={{ marginTop: 20 }}>
            <h3 style={{ fontSize: ".95rem", margin: "0 0 6px" }}>Give your agent the task brief</h3>
            <WorkCopy text={`Read ${SITE.replace(/\/$/, "")}${brief} and prepare a scoped contribution following its deliverables and review criteria.`} />
            <div className={styles.actions}>
              <a className="btn" href={brief}>Read the full agent brief</a>
              <a className="btn primary" href="#work-contribute">Prepare a contribution ↓</a>
            </div>
          </div>
        </section>}

        <section id="work-source" className={`panel ${styles.anchor}`} aria-labelledby="work-source-title">
          <h2 className={styles.sectionTitle} id="work-source-title">Source statement and scope</h2>
          {nonAtomic && <p className={styles.notice}>This source record may contain several targets, definitions or known results. Identify the exact target you are contributing to before making a claim about the whole record.</p>}
          {p.recordType === "research-agenda" && <p className={styles.notice}>This record is a research agenda. A specification should select one question and define the evidence needed to assess it.</p>}
          {canDisplay && statement ? <SourceStatement text={statement} format={format} />
            : <p className={styles.muted}>The catalogue retains metadata for this record. Read the source for the complete statement, and cite its exact scope and revision in your contribution.</p>}
          <div className={styles.actions} style={{ marginTop: 18 }}>
            {source && <a className="btn" href={source} target="_blank" rel="noopener noreferrer">Read original source ↗</a>}
            {recordUrl && <Link href={recordUrl}>Full catalogue record →</Link>}
            <a href={workspaceDataUrl} download={`${p.id}-workspace.json`}>Download workspace data</a>
          </div>
        </section>

        <section className="panel" aria-labelledby="work-specification-title">
          <h2 className={styles.sectionTitle} id="work-specification-title">Specification to inspect</h2>
          {canDisplay ? <>
            {p.problemSpec?.goal.text && <div style={{ marginBottom: 18 }}><strong>Recorded goal</strong><p style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{p.problemSpec.goal.text}</p></div>}
            <div className={styles.specGrid}>
              <SpecField title="Definitions" value={p.problemSpec?.definitions} />
              <SpecField title="Assumptions" value={p.problemSpec?.assumptions} />
              <SpecField title="Quantifiers" value={p.problemSpec?.quantifiers} />
              <SpecField title="Parameters" value={p.problemSpec?.parameters} />
            </div>
          </> : <p className={styles.muted}>Definitions, assumptions and the exact goal should be checked at the original source. They are not reproduced in this metadata-only record.</p>}
          <dl className={`kv ${styles.sourceData}`} style={{ marginTop: 20 }}>
            <dt>Specification review</dt><dd>{readable(p.problemSpec?.review.state)}</dd>
            <dt>Resolution criteria</dt><dd>{readable(p.problemSpec?.resolution.state)}</dd>
            {p.problemSpec?.resolution.localVerifier && <><dt>Declared verifier</dt><dd><code>{p.problemSpec.resolution.localVerifier}</code></dd></>}
          </dl>
          {p.problemSpec?.review.note && <p className={styles.small}>{p.problemSpec.review.note}</p>}
          {webUrl(p.problemSpec?.resolution.sourceUrl) && <a href={webUrl(p.problemSpec?.resolution.sourceUrl)!} target="_blank" rel="noopener noreferrer">Source resolution or evaluation criteria ↗</a>}
          <p className={styles.small} style={{ marginBottom: 0 }}>An unfilled field is a gap to inspect. A proposed specification should state what is known, what is assumed, and what remains to be defined.</p>
        </section>

        <section className="panel" aria-labelledby="work-artifacts-title">
          <h2 className={styles.sectionTitle} id="work-artifacts-title">Formal targets and source artifacts</h2>
          <dl className={`kv ${styles.sourceData}`}>
            <dt>Availability</dt><dd>{formal?.availability === "proof" ? "Proof artifacts supplied by the source" : formal?.availability === "statement" ? "Formal statement supplied by the source" : "No formal artifact recorded"}</dd>
            {formal?.language && <><dt>Language</dt><dd>{formal.language}</dd></>}
            {formal?.toolchain && <><dt>Toolchain</dt><dd><code>{formal.toolchain}</code></dd></>}
            {formal?.libraryRevision && <><dt>Library revision</dt><dd><code>{formal.libraryRevision}</code></dd></>}
            <dt>Source scope</dt><dd>{readable(formal?.scope)}</dd>
          </dl>
          {formal?.scopeNote && <p className={styles.small}>{formal.scopeNote}</p>}
          {!!files.length && <ul className={styles.list}>{files.map((file, index) => {
            const href = webUrl(file.url);
            return <li key={`${file.path}-${index}`}>
              {href ? <a href={href} target="_blank" rel="noopener noreferrer"><code>{file.path}</code> ↗</a> : <code>{file.path}</code>}
              <span className={styles.small}> · {readable(file.role)}</span>
              {file.sha256 && <div className={styles.small}>SHA-256: <code className={styles.code}>{file.sha256}</code></div>}
            </li>;
          })}</ul>}
          {formal?.targets.map((target, index) => <details className={styles.details} key={index}>
            <summary style={{ overflowWrap: "anywhere" }}>{target.declaration ?? `Source target ${index + 1}`}</summary>
            {canDisplay && target.statement ? <pre className={`lean ${styles.code}`} style={{ maxHeight: 520, overflowY: "auto" }}>{target.statement}</pre> : <p className={styles.small}>Inspect the target in the linked source artifact.</p>}
          </details>)}
          {!files.length && <p className={styles.muted}>Use the source to identify a suitable target, evaluator or reproducible artifact. Record missing dependencies explicitly.</p>}
          <p className={styles.small} style={{ marginBottom: 0 }}>Source files and reported proofs retain their original status. Compilation, correspondence to the research question, and independent review require their own evidence.</p>
        </section>

        {selectedTask && <WorkControls key={`${p.id}:${task.id}`} problemId={p.id} track={task.id} repositoryUrl={REPO_URL} />}
      </div>

      <aside style={{ minWidth: 0 }}>
        <section className="panel" aria-labelledby="work-provenance-title">
          <h2 className={styles.sectionTitle} id="work-provenance-title">Source and provenance</h2>
          <dl className={`kv ${styles.sourceData}`}>
            <dt>Catalogue</dt><dd>{p.source}</dd>
            <dt>Record ID</dt><dd><code>{p.id}</code></dd>
            {p.sourceId && <><dt>Source ID</dt><dd><code>{p.sourceId}</code></dd></>}
            <dt>Record type</dt><dd>{label(RECORD_TYPE_LABEL, p.recordType)}</dd>
            <dt>Source status</dt><dd>{label(RESEARCH_STATUS_LABEL, p.researchStatus)}</dd>
            {p.sourceStatus && p.sourceStatus !== p.researchStatus && <><dt>Original status</dt><dd>{p.sourceStatus}</dd></>}
            <dt>Revision or snapshot</dt><dd>{p.sourceRevision ? revisionUrl ? <a href={revisionUrl} target="_blank" rel="noopener noreferrer"><code>{p.sourceRevision}</code></a> : <code>{p.sourceRevision}</code> : "No source revision recorded"}</dd>
          </dl>
          <p className={styles.small}>This status is retained from the catalogue and its evidence updates. It may require further source review.</p>
          {p.verification?.note && <p className={styles.small}>{p.verification.note}</p>}
          {sourceRepository && <a href={sourceRepository} target="_blank" rel="noopener noreferrer">Source repository ↗</a>}
        </section>

        {(p.claim || p.note) && <section className="panel" aria-labelledby="work-evidence-note">
          <h2 className={styles.sectionTitle} id="work-evidence-note">Catalogue evidence notes</h2>
          {[p.claim, p.note].filter((note): note is NonNullable<typeof note> => Boolean(note)).map((note, index) => <div key={index}>
            <p>{note.summary}</p>
            {"date" in note && typeof note.date === "string" && <p className={styles.small}>{note.date}</p>}
            <ul className={styles.list}>{note.sources.flatMap((value, i) => { const href = webUrl(value); return href ? [<li key={i}><a href={href} target="_blank" rel="noopener noreferrer">Evidence source {i + 1} ↗</a></li>] : []; })}</ul>
          </div>)}
        </section>}

        {profile.native.enabled && profile.native.url && <section className="panel" aria-labelledby="work-native-title">
          <h2 className={styles.sectionTitle} id="work-native-title">Native Lean workflow</h2>
          <p className={styles.small}>This record also has a registered {profile.native.mode === "formalize" ? "Lean statement task" : "Lean proof target"}. Its native page contains the relevant statement, submission procedure and checker status.</p>
          <Link className="btn" href={profile.native.url}>Open native Lean task →</Link>
        </section>}

        <PrizeOffers problemId={p.id} />

        <section className="panel" aria-labelledby="work-rights-title">
          <h2 className={styles.sectionTitle} id="work-rights-title">Attribution and reuse</h2>
          {!!p.authors?.length && <p>{p.authors.join(", ")}</p>}
          {p.rights?.attribution && <p className={styles.small}>{p.rights.attribution}</p>}
          <p className={styles.small}><strong>Licence:</strong> {licenseUrl ? <a href={licenseUrl} target="_blank" rel="noopener noreferrer">{p.rights?.license ?? p.license ?? "Source terms"}</a> : p.rights?.license ?? p.license ?? "Check source terms"}</p>
          <p className={styles.small} style={{ marginBottom: 0 }}>{p.rights?.mode === "metadata-only" ? "This record stores source metadata. Link to protected source material instead of copying it into your package." : "Retain source attribution and follow the source licence when reusing statements, data or code."}</p>
        </section>

        {!!references.length && <section className="panel" aria-labelledby="work-references-title">
          <h2 className={styles.sectionTitle} id="work-references-title">Source references</h2>
          <ul className={styles.list}>{references.map((href, i) => <li key={href}><a href={href} target="_blank" rel="noopener noreferrer">Reference {i + 1} ↗</a><div className={styles.small} style={{ overflowWrap: "anywhere" }}>{href.replace(/^https?:\/\//, "")}</div></li>)}</ul>
        </section>}
      </aside>
    </div>
  </main>;
}
