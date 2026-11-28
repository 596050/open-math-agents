import Link from "@/components/Link";
import { getProblem, type FullProblem } from "@/lib/catalog";
import { renderStatement, renderTitle } from "@/lib/render";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL, RESEARCH_STATUS_LABEL } from "@/lib/taxonomy";
import PrizeOffers from "@/components/PrizeOffers";
import FormalizationProfile from "@/components/FormalizationProfile";

type ExternalRecord = FullProblem & {
  sourceKey?: string;
  sourceId?: string;
  sourceUrl?: string;
  sourceRepository?: string;
  sourceRevision?: string;
  recordType?: string;
  researchStatus?: string;
  sourceStatus?: string;
  disciplines?: string[];
  references?: string[];
  statementFormat?: string;
  rights?: { license?: string; mode?: string; attribution?: string; licenseUrl?: string; note?: string };
  verification?: { method?: string; state?: string; note?: string };
  sourceMetadata?: Record<string, unknown>;
};

function webUrl(value: unknown): string | null {
  if (typeof value !== "string") return null;
  try {
    const parsed = new URL(value);
    return parsed.protocol === "https:" || parsed.protocol === "http:" ? parsed.href : null;
  } catch {
    return null;
  }
}

function label(labels: Readonly<Record<string, string>>, value: string | undefined, fallback: string): string {
  return value ? labels[value] ?? value.replace(/[-_]/g, " ") : fallback;
}

function SourceText({ text, format }: { text: string; format?: string }) {
  if (["lean", "tptp", "turing-machine", "smtlib", "ari"].includes(format ?? "")) return <pre className="lean" style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{text}</pre>;
  if (format === "text") return <div className="statement" style={{ whiteSpace: "pre-wrap" }}>{text}</div>;
  // renderStatement escapes prose and uses KaTeX with trust=false. Only notation
  // delimiters are normalized; imported HTML is never passed through unchanged.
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

const TYPE_CONTEXT: Record<string, string> = {
  "research-question": "A research question indexed from its source catalogue. Its status reflects the source’s assessment.",
  "research-proposal": "A proposed research question. The source’s formulation and assessment are retained so you can evaluate its scope and novelty.",
  "research-result": "A published research result reported by the source. Its publication status and available evidence remain separate from independent verification.",
  "formalization-task": "A task for completing a formal definition, proof, or scientific software library. Its research status is separate from the remaining formalization work.",
  benchmark: "A benchmark task with a source-defined evaluation protocol. Follow the original dataset, metric, and submission requirements.",
  "research-agenda": "A research direction or agenda that may contain several distinct questions and evaluation criteria.",
};

export default function ExternalProblem({ p }: { p: ExternalRecord }) {
  const source = webUrl(p.sourceUrl ?? p.ref);
  const repository = webUrl(p.sourceRepository);
  const licenseUrl = webUrl(p.rights?.licenseUrl);
  const revision = p.sourceRevision && /^[a-f0-9]{40}$/i.test(p.sourceRevision) ? p.sourceRevision : null;
  const revisionUrl = repository && revision ? `${repository.replace(/\/$/, "")}/commit/${revision}` : null;
  const fullText = p.rights?.mode === "full-text" || p.rights?.mode === "summary";
  const references = Array.from(new Set((p.references ?? []).flatMap((u) => {
    const safe = webUrl(u);
    return safe ? [safe] : [];
  })));
  const metadata = p.sourceMetadata ?? {};
  const supplement = metadata.physicsSupplement && typeof metadata.physicsSupplement === "object"
    ? metadata.physicsSupplement as Record<string, unknown> : {};
  const assetOnly = supplement.assetOnly === true;
  const nonAtomic = metadata.atomic_target === false;
  const manuscript = metadata.recordUnit === "manuscript";
  const familyIds = new Set(Array.isArray(metadata.familyCatalogueIds)
    ? metadata.familyCatalogueIds.filter((id): id is string => typeof id === "string") : []);
  const relatedIds = new Set([
    ...familyIds,
    ...(Array.isArray(metadata.relatedProblemIds) ? metadata.relatedProblemIds : []),
  ]);
  const relatedRecords = Array.from(relatedIds).flatMap((id) => {
    if (typeof id !== "string" || id === p.id || !/^[A-Za-z0-9._'-]{1,300}$/.test(id)) return [];
    const record = getProblem(id);
    return record ? [{ id, title: record.title, family: familyIds.has(id) }] : [];
  });
  const relationshipNote = typeof metadata.relationshipNote === "string" ? metadata.relationshipNote : null;
  const snapshotRevision = p.sourceRevision && !revision ? p.sourceRevision : null;
  const entryContext = assetOnly
    ? "This entry preserves a complete source file for review. It can contain several targets and known results; select an individual declaration before treating it as a proof task."
    : nonAtomic
      ? "This entry preserves one paragraph from a library API map. A paragraph may describe several tasks or refer to work already implemented; its individual targets need review."
      : TYPE_CONTEXT[p.recordType ?? ""] ?? "A record imported from an external research catalogue.";
  const context = fullText && typeof metadata.definition === "string" ? metadata.definition : null;
  const remaining = fullText && typeof metadata.residual === "string" ? metadata.residual : null;
  const progress = fullText && typeof metadata.progress === "string" ? metadata.progress : null;
  const sourcePath = typeof metadata.sourcePath === "string" ? metadata.sourcePath : null;
  const archived = p.researchStatus === "archived";
  const formalization = p.formalization;
  const formalMetadata = metadata.formalization && typeof metadata.formalization === "object"
    ? metadata.formalization as Record<string, unknown> : {};
  const scopeDocument = fullText && typeof formalMetadata.scopeDocument === "string" ? formalMetadata.scopeDocument : null;
  const formalFiles = (formalization?.files ?? []).flatMap((file) => {
    const url = webUrl(file.url);
    return url ? [{ ...file, url }] : [];
  });
  const formalStatements = fullText ? (formalization?.targets ?? []).filter((target) => Boolean(target.statement)) : [];
  const formalDeclarations = Array.from(new Set((formalization?.targets ?? []).flatMap((target) => target.declaration ? [target.declaration] : [])));

  return (
    <main className="wrap">
      <div className="crumbs">
        <Link href="/#problems">Problems</Link> / {source
          ? <a href={source} target="_blank" rel="noopener noreferrer">{p.source}</a>
          : p.source}
      </div>
      <h1 className="ptitle" dangerouslySetInnerHTML={{ __html: renderTitle(p.title) }} />
      <div className="meta" style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
        {(p.disciplines ?? []).map((discipline) => (
          <span key={discipline} className="badge" style={{ whiteSpace: "normal" }}>
            {label(DISCIPLINE_LABEL, discipline, discipline)}
          </span>
        ))}
        <span className="badge" style={{ whiteSpace: "normal" }}>
          {label(RECORD_TYPE_LABEL, p.recordType, "External catalogue entry")}
        </span>
        {assetOnly && <span className="badge">Source file asset</span>}
        {nonAtomic && <span className="badge">Library paragraph · multiple possible tasks</span>}
        {manuscript && <span className="badge">Individual manuscript</span>}
        {p.fields.map((field) => <span key={field} className="badge" style={{ whiteSpace: "normal" }}>{field}</span>)}
      </div>

      <p style={{ color: "var(--muted)", maxWidth: "80ch", margin: "20px 0" }}>
        {entryContext}
        {manuscript ? " This record represents one manuscript; related manuscripts are grouped under their result family." : ""}
        {archived ? " The source retains this entry as an archive record." : ""}
      </p>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 10, margin: "0 0 24px" }}>
        {source && <a className="btn primary" href={source} target="_blank" rel="noopener noreferrer">Read the source ↗</a>}
        <a className="btn" href={`/api/problems/${encodeURIComponent(p.id)}`} download={`${p.id}.json`}>Download record</a>
        <Link className="btn" href="/#problems">Browse catalogue</Link>
      </div>

      <div className="pgrid">
        <div>
          <section className="panel" aria-labelledby="external-statement">
            <h4 id="external-statement">{assetOnly ? "Source file" : manuscript ? "Source abstract" : p.recordType === "formalization-task" ? "Task" : "Statement"}</h4>
            {fullText && p.statement
              ? <SourceText text={p.statement} format={p.statementFormat} />
              : <>
                <p style={{ marginTop: 0 }}>This entry contains the source’s title, classification, and reported status.</p>
                <p style={{ marginBottom: 0 }}>{source
                  ? <a href={source} target="_blank" rel="noopener noreferrer">Read the complete statement on {p.source} ↗</a>
                  : "See the source repository for the complete statement."}</p>
              </>}
          </section>

          {relatedRecords.length > 0 && <section className="panel" aria-labelledby="external-related">
            <h4 id="external-related">Related catalogue records</h4>
            {relationshipNote && <p style={{ marginTop: 0, fontSize: ".9rem", color: "var(--muted)" }}>{relationshipNote}</p>}
            <ul style={{ paddingLeft: 22, marginBottom: 0 }}>{relatedRecords.map((record) => <li key={record.id} style={{ marginTop: 10 }}>
              {record.family && <span className="badge" style={{ marginRight: 8 }}>Result family</span>}
              <Link href={`/p/${encodeURIComponent(record.id)}`}><span dangerouslySetInnerHTML={{ __html: renderTitle(record.title) }} /></Link>
            </li>)}</ul>
          </section>}

          {context && <section className="panel" aria-labelledby="external-context">
            <h4 id="external-context">Context from the source</h4>
            <SourceText text={context} format="markdown" />
          </section>}
          {remaining && <section className="panel" aria-labelledby="external-remaining">
            <h4 id="external-remaining">Remaining work described by the source</h4>
            <SourceText text={remaining} format="markdown" />
          </section>}
          {progress && <details className="panel">
            <summary style={{ cursor: "pointer", fontWeight: 600 }}>Progress reported by the source</summary>
            <SourceText text={progress} format="markdown" />
          </details>}

          {formalization && formalization.availability !== "none" && <section className="panel" aria-labelledby="external-formalization">
            <h4 id="external-formalization">Source formalization</h4>
            <dl className="kv">
              <dt>Language</dt><dd>{formalization.language ?? "See source"}</dd>
              <dt>Available</dt><dd>{formalization.availability === "proof" ? "Source-provided proof artifacts" : "Formal statement artifacts"}</dd>
              <dt>Scope</dt><dd>{formalization.scope === "selected-statements" ? "Selected statements; read the source scope below" : formalization.scope === "full-source-question" ? "Full source question, as described by the source" : "Not assessed"}</dd>
              <dt>Review</dt><dd>{formalization.review === "unreviewed" ? "Unreviewed in this catalogue" : formalization.review ?? "Not independently reviewed"}</dd>
              {formalization.toolchain && <><dt>Toolchain</dt><dd><code>{formalization.toolchain}</code></dd></>}
            </dl>
            <p style={{ color: "var(--muted)", fontSize: ".9rem" }}>
              These files retain the source’s formal statements and supporting context.
              Their presence does not certify a proof or its correspondence to the full research question.
            </p>
            {scopeDocument && <details style={{ margin: "18px 0" }}>
              <summary style={{ cursor: "pointer", fontWeight: 600 }}>Read the exact scope described by the source</summary>
              <SourceText text={scopeDocument} format="markdown" />
            </details>}
            {p.sourceKey === "openai-math" && formalStatements.length > 0 && <p style={{ color: "var(--muted)", fontSize: ".9rem" }}>
              Comparator statements below can deliberately contain <code>sorry</code> placeholders.
              The solution implementation is linked separately. All declarations, assumptions and definitions shown here are copied from the source module.
            </p>}
            {formalStatements.map((target, i) => <details key={i} style={{ marginTop: 16 }}>
              <summary style={{ cursor: "pointer", fontWeight: 600 }}>Formal statement {i + 1}{target.declaration ? ` · ${target.declaration}` : " · complete source module"}</summary>
              <pre className="lean" style={{ maxHeight: 560, overflowY: "auto", marginTop: 12 }}>{target.statement}</pre>
            </details>)}
            {formalDeclarations.length > 0 && <details style={{ marginTop: 18 }}>
              <summary style={{ cursor: "pointer", fontWeight: 600 }}>Named declarations ({formalDeclarations.length})</summary>
              <ul style={{ paddingLeft: 22, fontSize: ".85rem" }}>{formalDeclarations.map((name) => <li key={name} style={{ marginTop: 7, overflowWrap: "anywhere" }}><code>{name}</code></li>)}</ul>
            </details>}
            {formalFiles.length > 0 && <details style={{ marginTop: 18 }}>
              <summary style={{ cursor: "pointer", fontWeight: 600 }}>Inspect source files ({formalFiles.length})</summary>
              <ul style={{ paddingLeft: 22, fontSize: ".88rem" }}>{formalFiles.map((file, i) => <li key={`${file.path}-${file.role}-${i}`} style={{ marginTop: 9, overflowWrap: "anywhere" }}>
                <span className="badge" style={{ marginRight: 8 }}>{file.role ?? "source"}</span>
                <a href={file.url} target="_blank" rel="noopener noreferrer">{file.path}</a>
              </li>)}</ul>
            </details>}
          </section>}

          {references.length > 0 && <section className="panel" aria-labelledby="external-references">
            <h4 id="external-references">References supplied by the source</h4>
            <ol style={{ paddingLeft: 22, marginBottom: 0 }}>
              {references.map((url) => <li key={url} style={{ marginBottom: 8, overflowWrap: "anywhere" }}>
                <a href={url} target="_blank" rel="noopener noreferrer">{url.replace(/^https?:\/\//, "")}</a>
              </li>)}
            </ol>
          </section>}
        </div>

        <aside>
          <PrizeOffers problemId={p.id} />
          <FormalizationProfile metadata={p.sourceMetadata} />
          <section className="panel" aria-labelledby="external-status">
            <h4 id="external-status">Status reported by the source</h4>
            <p style={{ fontSize: "1.2rem", fontWeight: 600, margin: "0 0 8px" }}>
              {label(RESEARCH_STATUS_LABEL, p.researchStatus, "Unknown")}
            </p>
            <p style={{ margin: "0 0 14px", color: "var(--muted)" }}>Source label: <b>{p.sourceStatus ?? "Not supplied"}</b></p>
            <p style={{ margin: 0, fontSize: ".9rem" }}>{p.verification?.note
              ?? "This imported record has not been independently verified here. Check the source and its cited evidence for the current status."}</p>
          </section>

          <section className="panel" aria-labelledby="external-source">
            <h4 id="external-source">Source record</h4>
            <dl style={{ margin: 0, fontSize: ".9rem" }}>
              <dt style={{ color: "var(--muted)" }}>Catalogue</dt>
              <dd style={{ margin: "3px 0 14px" }}>{source
                ? <a href={source} target="_blank" rel="noopener noreferrer">{p.source}</a> : p.source}</dd>
              <dt style={{ color: "var(--muted)" }}>Original identifier</dt>
              <dd style={{ margin: "3px 0 14px" }}><code>{p.sourceId ?? p.id}</code></dd>
              {repository && <>
                <dt style={{ color: "var(--muted)" }}>Repository</dt>
                <dd style={{ margin: "3px 0 14px" }}><a href={repository} target="_blank" rel="noopener noreferrer">{repository.replace(/^https?:\/\/github.com\//, "")}</a></dd>
              </>}
              {revision && <>
                <dt style={{ color: "var(--muted)" }}>Imported revision</dt>
                <dd style={{ margin: "3px 0 14px" }}>{revisionUrl
                  ? <a href={revisionUrl} target="_blank" rel="noopener noreferrer"><code>{revision.slice(0, 12)}</code></a>
                  : <code>{revision}</code>}</dd>
              </>}
              {snapshotRevision && <>
                <dt style={{ color: "var(--muted)" }}>Snapshot reference</dt>
                <dd style={{ margin: "3px 0 14px", overflowWrap: "anywhere" }}><code>{snapshotRevision}</code></dd>
                {snapshotRevision.startsWith("metadata-snapshot-sha256:") && <dd style={{ margin: "0 0 14px", color: "var(--muted)", fontSize: ".85rem" }}>
                  This hash identifies the normalized metadata retained by the catalogue. The source did not supply a version identifier.
                </dd>}
              </>}
              {sourcePath && <>
                <dt style={{ color: "var(--muted)" }}>Source file</dt>
                <dd style={{ margin: "3px 0 0" }}><code>{sourcePath}</code></dd>
              </>}
            </dl>
          </section>

          <section className="panel" aria-labelledby="external-attribution">
            <h4 id="external-attribution">Attribution and reuse</h4>
            {p.authors?.length ? <p style={{ marginTop: 0 }}>{p.authors.join(", ")}</p> : null}
            {p.rights?.attribution && <p style={{ fontSize: ".9rem" }}>{p.rights.attribution}</p>}
            <p style={{ marginBottom: 0 }}><b>Licence:</b>{" "}{licenseUrl
              ? <a href={licenseUrl} target="_blank" rel="noopener noreferrer">{p.rights?.license ?? "Source terms"}</a>
              : p.rights?.license ?? "See source terms"}</p>
            {p.rights?.note && <p style={{ marginBottom: 0, color: "var(--muted)", fontSize: ".85rem" }}>{p.rights.note}</p>}
          </section>
        </aside>
      </div>
    </main>
  );
}
