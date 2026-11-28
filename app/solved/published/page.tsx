import Link from "@/components/Link";
import MathTitle from "@/components/MathTitle";
import { PUBLISHED_RESULTS, PUBLISHED_DISCIPLINES } from "@/lib/published-results";
import { publicationQuery, searchPublications, PUBLICATION_STATUS_LABEL } from "@/lib/published-results-core";

export const metadata = {
  title: "Published research results",
  description: "OpenAI mathematics manuscripts, source-reported solution claims, associated Lean evidence and publication history, with explicit verification scope.",
};

type Params = Record<string, string | string[] | undefined>;
const outward = { target: "_blank", rel: "noopener noreferrer" } as const;

export default async function PublishedResultsPage({ searchParams }: { searchParams: Promise<Params> }) {
  const raw = await searchParams;
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(raw)) if (value !== undefined) params.set(key, Array.isArray(value) ? value[0] : value);
  const result = searchPublications(PUBLISHED_RESULTS, publicationQuery(params));
  const { source, counts } = PUBLISHED_RESULTS;
  const families = new Map(result.families.map((f) => [f.id, f]));
  const pageUrl = (page: number) => {
    const next = new URLSearchParams();
    if (result.query.q) next.set("q", result.query.q);
    if (result.query.discipline) next.set("discipline", result.query.discipline);
    if (result.query.evidence !== "all") next.set("evidence", result.query.evidence);
    if (result.query.status !== "active") next.set("status", result.query.status);
    next.set("page", String(page));
    next.set("limit", String(result.query.limit));
    return `/solved/published?${next}`;
  };

  return <main className="wrap prose" style={{ maxWidth: 1100, paddingLeft: 20, paddingRight: 20 }}>
    <p><Link href="/solved">Proofs &amp; credits</Link> / Published research results</p>
    <h1>Published research results</h1>
    <p>
      <b>{counts.activeManuscripts.toLocaleString()} manuscripts in {counts.families.toLocaleString()} families</b> from{" "}
      <a href={source.repositoryUrl} {...outward}>{source.name}</a>, with their papers, source histories and associated formal proof material.
      A family can contain a main result, a companion argument or an alternative proof; these counts describe publications.
    </p>
    <div className="callout">
      <b>Evidence and scope.</b> OpenAI describes this collection as research data at different stages of verification.
      These are source-reported research claims, including companion results and alternative proofs. Lean documentation is linked where supplied and may cover only a part or a weaker statement.
      The artifacts have not been rechecked here, and this collection awards no proof credits or certificates.
    </div>
    <p style={{ color: "var(--muted)", fontSize: ".9rem" }}>
      Snapshot <a href={`${source.repositoryUrl}/commit/${source.revision}`} {...outward}><code>{source.revision.slice(0, 12)}</code></a>
      {" · "}{counts.familiesWithLeanDocumentation} families with Lean scope documentation
      {" · "}{counts.historicalArtifacts} historical artifacts retained
      {" · "}<a href={source.catalogueUrl} {...outward}>Original manuscript map</a>.
    </p>

    <form action="/solved/published" method="get" className="panel" aria-label="Filter published results" style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "end" }}>
      <label style={{ flex: "2 1 240px", minWidth: 0, maxWidth: "100%" }}>Search titles, abstracts or family IDs<br />
        <input name="q" type="search" defaultValue={result.query.q} maxLength={256} placeholder="e.g. spin glass, Navier–Stokes, 266" style={{ width: "100%", minHeight: 38 }} />
      </label>
      <label style={{ minWidth: 0, maxWidth: "100%" }}>Discipline<br /><select name="discipline" defaultValue={result.query.discipline} style={{ minHeight: 38, maxWidth: "100%" }}>
        <option value="">All disciplines</option>
        {PUBLISHED_DISCIPLINES.map((d) => <option key={d} value={d}>{d}</option>)}
      </select></label>
      <label style={{ minWidth: 0, maxWidth: "100%" }}>Evidence<br /><select name="evidence" defaultValue={result.query.evidence} style={{ minHeight: 38, maxWidth: "100%" }}>
        <option value="all">All publications</option><option value="lean">Associated Lean material</option><option value="manuscript">No associated Lean material</option>
      </select></label>
      <label style={{ minWidth: 0, maxWidth: "100%" }}>Publication state<br /><select name="status" defaultValue={result.query.status} style={{ minHeight: 38, maxWidth: "100%" }}>
        <option value="active">Active manuscript catalogue</option><option value="all">Include publication history</option>
        <option value="withdrawn">Withdrawn</option><option value="superseded">Superseded</option><option value="uncatalogued_artifact">Outside active catalogue</option>
      </select></label>
      <button type="submit" className="btn primary">Apply filters</button>
    </form>

    <p aria-live="polite"><b>{result.total.toLocaleString()} matching manuscript{result.total === 1 ? "" : "s"}</b> · page {result.query.page} of {result.pages}</p>
    {result.rows.length === 0 && <p>No publications match these filters. <Link href="/solved/published">Clear filters</Link>.</p>}
    {result.rows.map((p) => <article key={p.id} id={p.id} className="panel" style={{ marginBottom: 20, overflowWrap: "anywhere" }}>
      <h2 style={{ fontSize: "1.25rem", marginTop: 0 }}><a href={p.sourceUrl} {...outward}><MathTitle text={p.title} /></a></h2>
      <p style={{ fontSize: ".9rem", color: "var(--muted)", margin: "0 0 12px" }}>
        <b>{PUBLICATION_STATUS_LABEL[p.sourceStatus]}</b>
        {" · "}{p.disciplines.join(" / ")}
        {p.date ? ` · ${p.date}` : ""}
        {" · "}{p.hasAssociatedLean ? "Associated Lean material; consult its scope" : "No associated Lean material in this snapshot"}
      </p>
      <p style={{ display: "flex", flexWrap: "wrap", gap: "8px 18px" }}>
        {p.pdfUrls.map((url, i) => <a key={url} href={url} {...outward}>{p.pdfUrls.length === 1 ? "Manuscript PDF" : `PDF ${i + 1}`} ↗</a>)}
        {p.readmeUrl && <a href={p.readmeUrl} {...outward}>Citation &amp; source notes ↗</a>}
        <a href={p.sourceUrl} {...outward}>Source artifacts ↗</a>
      </p>
      {p.abstract && <details><summary>Abstract supplied by the source</summary><p style={{ whiteSpace: "pre-wrap" }}>{p.abstract}</p></details>}
      {(p.statusEvidence.length > 0 || p.publicationHistory.length > 0) && <details style={{ marginTop: 12 }}><summary>Publication status and history</summary>
        <ul>{p.statusEvidence.map((e, i) => <li key={`${e.url}-${i}`}>{e.note}{" "}<a href={e.url} {...outward}>Source notice ↗</a></li>)}</ul>
        {p.publicationHistory.length > 0 && <ul>{p.publicationHistory.map((e) => <li key={`${e.type}-${e.targetId}`}>
          {e.type.replace(/_/g, " ")}{" "}<a href={e.targetUrl} {...outward}>related source manuscript ↗</a>
        </li>)}</ul>}
      </details>}
      {p.leanEvidence.directlyNamedInCoverage && <p style={{ fontSize: ".85rem", color: "var(--muted)" }}>The source’s Lean coverage notes explicitly mention this manuscript. Consult the linked documentation for the exact scope.</p>}
      {p.hasAssociatedLean && <details style={{ marginTop: 12 }}><summary>Formalisation evidence linked to this manuscript</summary>
        <p>These are source links; they do not establish that every claim in the manuscript was formalised or checked here.</p>
        {p.leanEvidence.formalizationCatalogueUrl && <p><a href={p.leanEvidence.formalizationCatalogueUrl} {...outward}>Source formalization catalogue entry ↗</a></p>}
        {p.leanEvidence.documentationUrls.length > 0 && <ul>{p.leanEvidence.documentationUrls.map((url, i) => <li key={url}><a href={url} {...outward}>Source coverage notes {i + 1} ↗</a></li>)}</ul>}
        {p.leanEvidence.statementUrls.length > 0 && <ul>{p.leanEvidence.statementUrls.map((url, i) => <li key={url}><a href={url} {...outward}>Comparator statement {i + 1} ↗</a></li>)}</ul>}
        {p.leanEvidence.configurationUrls.length > 0 && <ul>{p.leanEvidence.configurationUrls.map((url, i) => <li key={url}><a href={url} {...outward}>Verification configuration {i + 1} ↗</a></li>)}</ul>}
      </details>}
      {p.familyIds.map((id) => {
        const f = families.get(id);
        if (!f) return null;
        return <details key={id} style={{ marginTop: 12 }}>
          <summary>Family {f.id}: <MathTitle text={f.title} />{f.leanEvidence.documentationUrl ? " · Lean scope available" : ""}</summary>
          {f.summary && <p style={{ whiteSpace: "pre-wrap" }}>{f.summary}</p>}
          <p><a href={f.sourceUrl} {...outward}>Family in the source catalogue ↗</a></p>
          {f.leanEvidence.documentationUrl && <>
            <p><b>Family-level formalisation evidence.</b> Association with this family does not establish that every statement in this manuscript was formalised.</p>
            <p><a href={f.leanEvidence.documentationUrl} {...outward}>Read the source’s Lean coverage notes ↗</a></p>
            {f.leanEvidence.scope && <details><summary>Coverage notes from the pinned source</summary>
              <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere", fontSize: ".85rem" }}>{f.leanEvidence.scope}</pre>
            </details>}
            <p>{f.leanEvidence.statementUrls.map((url, i) => <span key={url}>{i ? " · " : ""}<a href={url} {...outward}>Comparator statement {i + 1}</a></span>)}</p>
            <p>{f.leanEvidence.configurationUrls.map((url, i) => <span key={url}>{i ? " · " : ""}<a href={url} {...outward}>Verification configuration {i + 1}</a></span>)}</p>
          </>}
        </details>;
      })}
    </article>)}
    <nav aria-label="Published results pages" style={{ display: "flex", gap: 16, margin: "24px 0" }}>
      {result.query.page > 1 && <Link className="btn" href={pageUrl(result.query.page - 1)}>← Previous</Link>}
      {result.query.page < result.pages && <Link className="btn" href={pageUrl(result.query.page + 1)}>Next →</Link>}
    </nav>
    <p style={{ color: "var(--muted)", fontSize: ".9rem" }}>
      Attribution: {source.attribution}. <a href={source.licenseUrl} {...outward}>{source.license}</a>.
      Titles, source classifications and evidence links are indexed at a fixed revision.
      Machine-readable: <a href="/api/solved/published">/api/solved/published</a>.
    </p>
  </main>;
}
