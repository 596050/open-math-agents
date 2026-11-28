import Link from "@/components/Link";
import coverageRaw from "@/data/gen/catalogue-coverage.json";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL } from "@/lib/taxonomy";

type Manifest = {
  sourceKey: string; source: string; importedCount: number; rawCount: number;
  sourceUrl?: string; sourceRepository?: string; sourceRevision?: string; revision?: string;
  licenses: string[] | Record<string, number>; limitations?: string[];
  rightsModes?: Record<string, number>; disciplines?: Record<string, number>;
  countUnit?: string; rawCountUnit?: string; complete?: boolean;
  URLs?: string[]; urls?: string[]; sourceUrls?: string[];
};
type Coverage = {
  totalRecords: number; originalRecords: number; importedRecords: number;
  countsMeaning: string; snapshotDigest: string;
  byDiscipline: Record<string, number>; byRecordType: Record<string, number>;
  sources: Manifest[];
};
const coverage = coverageRaw as unknown as Coverage;
const fmt = (n: number) => n.toLocaleString("en-US");
function safeUrl(value?: string) {
  if (!value) return undefined;
  try { const u = new URL(value); return ["https:", "http:"].includes(u.protocol) ? u.href : undefined; } catch { return undefined; }
}

function SourceCard({ source: s }: { source: Manifest }) {
  const urls = [...new Set([s.sourceUrl, ...(s.sourceUrls ?? []), ...(s.urls ?? []), ...(s.URLs ?? [])].map(safeUrl).filter((u): u is string => Boolean(u)))];
  const repository = safeUrl(s.sourceRepository);
  const sourceUrl = safeUrl(s.sourceUrl) ?? urls[0] ?? repository;
  const revision = s.sourceRevision ?? s.revision;
  const revisionUrl = repository && revision && /^[a-f0-9]{40,64}$/.test(revision) ? `${repository.replace(/\/$/, "")}/tree/${revision}` : undefined;
  const licenses = Array.isArray(s.licenses) ? s.licenses : Object.keys(s.licenses ?? {});
  const metadataCount = s.rightsModes?.["metadata-only"] ?? 0;
  const fullTextCount = s.rightsModes?.["full-text"] ?? 0;
  const otherUrls = urls.filter((u) => u !== sourceUrl && u !== repository);
  return (
    <article className="panel" id={s.sourceKey} style={{ scrollMarginTop: 85, minWidth: 0 }}>
      <div style={{ display: "flex", gap: 10, alignItems: "baseline", justifyContent: "space-between", flexWrap: "wrap" }}>
        <h3 style={{ margin: "0 0 6px", fontSize: "1.14rem" }}><Link href={`/programs/${encodeURIComponent(s.source)}`}>{s.source}</Link></h3>
        <span className="badge">{fmt(s.importedCount)} records</span>
      </div>
      {s.complete === false && <p style={{ margin: "4px 0 12px", color: "var(--muted)" }}><strong>Partial coverage.</strong> See the limitations below for missing or inaccessible source records.</p>}
      {s.disciplines && <div style={{ display: "flex", gap: 6, flexWrap: "wrap", margin: "8px 0 16px" }}>
        {Object.keys(s.disciplines).map((d) => <Link className="badge" href={`/fields/${d}`} key={d}>{DISCIPLINE_LABEL[d] ?? d}</Link>)}
      </div>}
      <dl className="kv">
        <dt>Coverage</dt>
        <dd>{fmt(s.rawCount)} source {s.rawCountUnit ? `items (${s.rawCountUnit})` : "items"} → {fmt(s.importedCount)} {s.countUnit ?? "catalogue records"}</dd>
        <dt>Licence</dt><dd>{licenses.join(" · ") || "See individual entries"}</dd>
        <dt>Content</dt>
        <dd>{s.rightsModes ? <>
          {fullTextCount > 0 && `${fmt(fullTextCount)} with licensed statement text`}
          {fullTextCount > 0 && metadataCount > 0 && " · "}
          {metadataCount > 0 && `${fmt(metadataCount)} with metadata and source links`}
        </> : "Content rights and attribution are recorded on each entry."}</dd>
        {revision && <><dt>Snapshot</dt><dd style={{ overflowWrap: "anywhere" }}>{revisionUrl ? <a href={revisionUrl}><code>{revision}</code></a> : <code>{revision}</code>}</dd></>}
        {repository && <><dt>Repository</dt><dd><a href={repository} style={{ overflowWrap: "anywhere" }}>{repository.replace("https://github.com/", "")}</a></dd></>}
      </dl>
      {metadataCount > 0 && <p style={{ color: "var(--muted)", fontSize: ".88rem" }}>For metadata entries, follow the original source to read the full question or task. A repository’s code licence does not automatically license contributed problem text.</p>}
      {s.limitations && s.limitations.length > 0 && <details style={{ marginTop: 16 }}>
        <summary style={{ cursor: "pointer", fontWeight: 600 }}>Coverage and interpretation notes</summary>
        <ul style={{ paddingLeft: 22, color: "var(--muted)", fontSize: ".9rem" }}>{s.limitations.map((note) => <li key={note} style={{ marginTop: 8 }}>{note}</li>)}</ul>
      </details>}
      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginTop: 18, fontSize: ".9rem" }}>
        <Link href={`/programs/${encodeURIComponent(s.source)}`}>Browse entries →</Link>
        {sourceUrl && <a href={sourceUrl}>Original source ↗</a>}
      </div>
      {otherUrls.length > 0 && <details style={{ marginTop: 14 }}>
        <summary>Additional source references ({otherUrls.length})</summary>
        <ul style={{ paddingLeft: 22, fontSize: ".85rem", overflowWrap: "anywhere" }}>{otherUrls.map((url) => <li key={url}><a href={url}>{url}</a></li>)}</ul>
      </details>}
    </article>
  );
}

export const metadata = {
  title: "Sources, coverage and attribution",
  description: "Inspect catalogue coverage, source revisions, content licences and the limits of imported research statuses.",
};

export default function SourcesPage() {
  const sources = [...coverage.sources].sort((a, b) => a.source.localeCompare(b.source));
  return (
    <main className="wrap" style={{ paddingBottom: 60 }}>
      <div className="crumbs"><Link href="/">Catalogue</Link></div>
      <h1 className="ptitle">Sources & coverage</h1>
      <p style={{ maxWidth: "76ch", color: "var(--muted)" }}>
        The catalogue keeps each source’s identifiers, links, attribution and reported status.
        These are records from research collections, including benchmarks, agendas and formalisation tasks.
        Importing a record does not establish that its question is still open or verify a claimed solution.
      </p>
      <div className="kpis" style={{ margin: "24px 0" }}>
        <div className="kpi"><div className="n">{fmt(coverage.totalRecords)}</div><div className="l">records in the dataset</div></div>
        <div className="kpi"><div className="n">{fmt(coverage.originalRecords)}</div><div className="l">original mathematics records</div></div>
        <div className="kpi"><div className="n">{fmt(coverage.importedRecords)}</div><div className="l">imported records</div></div>
        <div className="kpi"><div className="n">{fmt(sources.length)}</div><div className="l">imported source collections</div></div>
      </div>
      <section className="panel" style={{ marginBottom: 28 }}>
        <h2 style={{ marginTop: 0, fontSize: "1.2rem" }}>How to read the counts</h2>
        <p style={{ color: "var(--muted)" }}>{coverage.countsMeaning}</p>
        <p style={{ color: "var(--muted)" }}>
          Source counts use the units described below: a benchmark task family can include several releases, while a research agenda can contain many numbered questions.
          The searchable total applies the original mathematics status updates. The downloadable coverage file also records built rows hidden as settled.
        </p>
        <p style={{ color: "var(--muted)" }}>Licensed statements are retained with attribution. Other entries provide descriptive metadata and a link to the full source.</p>
        <a className="btn" href="/catalogue-coverage.json" download>Download coverage JSON</a>
      </section>
      <section style={{ marginBottom: 32 }} aria-labelledby="source-subjects">
        <h2 id="source-subjects" style={{ fontSize: "1.3rem" }}>Subjects in the dataset</h2>
        <div className="subject-grid">
          {Object.entries(coverage.byDiscipline).sort((a, b) => b[1] - a[1]).map(([d, count]) => (
            <Link className="subject-card" key={d} href={`/fields/${d}`}><strong>{DISCIPLINE_LABEL[d] ?? d}</strong><span>{fmt(count)} records</span></Link>
          ))}
        </div>
      </section>
      <section className="panel" style={{ marginBottom: 28 }}>
        <h2 style={{ marginTop: 0, fontSize: "1.2rem" }}>Original mathematics catalogue</h2>
        <p style={{ color: "var(--muted)" }}>
          The original mathematics records and source attributions remain part of this catalogue.
          Their existing statement, proof and status workflows are preserved. Imported research records use their own source status and verification metadata.
        </p>
        <div style={{ display: "flex", gap: 18, flexWrap: "wrap" }}>
          <Link href="/fields/mathematics">Browse mathematics →</Link>
          <a href="https://github.com/lefttosolve2/open-math-agents">Original catalogue repository ↗</a>
        </div>
      </section>
      <section aria-labelledby="imported-sources">
        <h2 id="imported-sources" style={{ fontSize: "1.3rem" }}>Imported collections</h2>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 18 }}>
          {Object.entries(coverage.byRecordType).map(([type, count]) => <span className="badge" key={type}>{RECORD_TYPE_LABEL[type] ?? type} · {fmt(count)}</span>)}
        </div>
        <nav aria-label="Jump to source" style={{ display: "flex", gap: "8px 16px", flexWrap: "wrap", marginBottom: 22, fontSize: ".88rem" }}>
          {sources.map((s) => <a key={s.sourceKey} href={`#${s.sourceKey}`}>{s.source}</a>)}
        </nav>
        <div style={{ display: "grid", gap: 18 }}>{sources.map((s) => <SourceCard key={s.sourceKey} source={s} />)}</div>
      </section>
      <p style={{ color: "var(--faint)", marginTop: 28, fontSize: ".78rem", overflowWrap: "anywhere" }}>Imported snapshot digest: <code>{coverage.snapshotDigest}</code></p>
    </main>
  );
}
