"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "@/components/Link";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL, RESEARCH_STATUS_LABEL } from "@/lib/taxonomy";
import { TRACK_LABEL, WORK_TRACKS, type WorkProfile, type WorkflowProblem } from "@/lib/workflow-core";
import styles from "@/components/WorkStyles.module.css";

export type WorkFilters = { q: string; discipline: string; source: string; recordType: string; researchStatus: string; track: string };
const EMPTY: WorkFilters = { q: "", discipline: "", source: "", recordType: "", researchStatus: "", track: "" };
const KEYS = Object.keys(EMPTY) as (keyof WorkFilters)[];
const LIMIT = 24;
type WorkResult = {
  total: number; offset: number; limit: number;
  items: { problem: WorkflowProblem & { source: string }; profile: WorkProfile; url: string; briefUrl: string }[];
};
const label = (map: Record<string, string>, value: string) => map[value] ?? value.replace(/[-_]/g, " ");
const number = (n: number) => n.toLocaleString("en-US");
function paramsFor(filters: WorkFilters, offset: number) {
  const params = new URLSearchParams();
  for (const key of KEYS) if (filters[key].trim()) params.set(key, filters[key].trim());
  if (offset) params.set("offset", String(offset));
  return params;
}

export default function WorkBrowser({ initialFilters, initialOffset = 0, disciplines, sources }: {
  initialFilters: WorkFilters; initialOffset?: number; disciplines: string[]; sources: string[];
}) {
  const [draft, setDraft] = useState(initialFilters);
  const [filters, setFilters] = useState(initialFilters);
  const [offset, setOffset] = useState(initialOffset);
  const [result, setResult] = useState<WorkResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    const params = paramsFor(filters, offset);
    const query = params.toString();
    window.history.replaceState(window.history.state, "", `/work${query ? `?${query}` : ""}`);
    params.set("limit", String(LIMIT));
    setLoading(true); setError(""); setResult(null);
    (async () => {
      let correctingOffset = false;
      try {
        const response = await fetch(`/api/work?${params}`, { signal: controller.signal, headers: { Accept: "application/json" } });
        if (!response.ok) throw new Error(response.status === 400 ? "This filter combination is not supported. Adjust the filters and search again." : "The work catalogue could not be loaded. Please try again.");
        const data: WorkResult = await response.json();
        if (!Array.isArray(data.items) || !Number.isInteger(data.total) || data.total < 0) throw new Error("The catalogue returned an incomplete response. Please try again.");
        if (!controller.signal.aborted) {
          // A shared URL can outlive its result set. Fetch a real page instead of
          // displaying an impossible range or stranding a small result set.
          if (offset > 0 && offset >= data.total) {
            correctingOffset = true;
            setOffset(Math.max(0, Math.floor((data.total - 1) / LIMIT) * LIMIT));
          } else setResult(data);
        }
      } catch (cause) {
        if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : "The work catalogue could not be loaded.");
      } finally { if (!controller.signal.aborted && !correctingOffset) setLoading(false); }
    })();
    return () => controller.abort();
  }, [filters, offset, retry]);

  useEffect(() => {
    function back() {
      const query = new URLSearchParams(window.location.search);
      const next = { ...EMPTY };
      for (const key of KEYS) next[key] = query.get(key) ?? "";
      setDraft(next); setFilters(next);
      setOffset(Math.min(1_000_000, Math.max(0, Math.floor(Number(query.get("offset")) || 0))));
    }
    window.addEventListener("popstate", back);
    return () => window.removeEventListener("popstate", back);
  }, []);

  function apply(next: WorkFilters) { setDraft(next); setFilters({ ...next }); setOffset(0); }
  function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); apply(draft); }
  function field(key: keyof WorkFilters, value: string) { setDraft((current) => ({ ...current, [key]: value })); }

  return <section aria-labelledby="work-search-heading">
    <h2 id="work-search-heading" className={styles.sectionTitle}>Find a contribution to make</h2>
    <fieldset style={{ border: 0, padding: 0, margin: "16px 0" }}>
      <legend className={styles.small} style={{ marginBottom: 10 }}>Choose a work track</legend>
      <div className="tabs" style={{ marginBottom: 0 }}>
        <button type="button" className="tab" aria-pressed={filters.track === ""} onClick={() => apply({ ...draft, track: "" })}>All work</button>
        {WORK_TRACKS.map((track) => <button type="button" key={track} className="tab" aria-pressed={filters.track === track} onClick={() => apply({ ...draft, track })}>{TRACK_LABEL[track]}</button>)}
      </div>
    </fieldset>
    <form onSubmit={submit} role="search" aria-label="Search academic work">
      <div className={styles.filters}>
        <label className={styles.query} htmlFor="work-query"><span id="work-query-label">Search by title, identifier or topic</span>
          <input id="work-query" aria-labelledby="work-query-label" className="input" type="search" maxLength={200} placeholder="Search research questions, formal targets and benchmarks" value={draft.q} onChange={(event) => field("q", event.target.value)} />
        </label>
        <label htmlFor="work-discipline"><span id="work-discipline-label">Subject</span>
          <select id="work-discipline" aria-labelledby="work-discipline-label" className="select" value={draft.discipline} onChange={(event) => field("discipline", event.target.value)}>
            <option value="">All subjects</option>
            {disciplines.map((value) => <option value={value} key={value}>{label(DISCIPLINE_LABEL, value)}</option>)}
          </select>
        </label>
        <label htmlFor="work-source"><span id="work-source-label">Source catalogue</span>
          <select id="work-source" aria-labelledby="work-source-label" className="select" value={draft.source} onChange={(event) => field("source", event.target.value)}>
            <option value="">All sources</option>
            {sources.map((value) => <option value={value} key={value}>{value}</option>)}
          </select>
        </label>
        <label htmlFor="work-type"><span id="work-type-label">Record type</span>
          <select id="work-type" aria-labelledby="work-type-label" className="select" value={draft.recordType} onChange={(event) => field("recordType", event.target.value)}>
            <option value="">All record types</option>
            {Object.entries(RECORD_TYPE_LABEL).filter(([value]) => value !== "benchmark").map(([value, name]) => <option value={value} key={value}>{name}</option>)}
          </select>
        </label>
        <label htmlFor="work-status"><span id="work-status-label">Source-reported status</span>
          <select id="work-status" aria-labelledby="work-status-label" className="select" value={draft.researchStatus} onChange={(event) => field("researchStatus", event.target.value)}>
            <option value="">All source statuses</option>
            {Object.entries(RESEARCH_STATUS_LABEL).map(([value, name]) => <option value={value} key={value}>{name}</option>)}
          </select>
        </label>
      </div>
      <div className={styles.actions}>
        <button className="btn primary" type="submit">Search work</button>
        <button className="btn" type="button" onClick={() => apply({ ...EMPTY })}>Clear filters</button>
        <span className={styles.small}>Filters are kept in the page URL for sharing.</span>
      </div>
    </form>
    <p role="status" aria-live="polite" className="count" style={{ margin: "22px 0 12px" }}>
      {loading ? "Loading work records…" : result ? `${number(result.total)} matching catalogue records${result.total ? ` · showing ${number(result.offset + 1)}–${number(Math.min(result.offset + result.items.length, result.total))}` : ""}` : "Search unavailable"}
    </p>
    {error && <div className={`${styles.notice} ${styles.error}`} role="alert">
      <p style={{ marginTop: 0 }}>{error}</p><button className="btn" onClick={() => setRetry((value) => value + 1)} type="button">Try again</button>
    </div>}
    <div aria-busy={loading}>
      {result?.items.length === 0 && <div className="panel"><h3 style={{ marginTop: 0 }}>No records match these filters</h3><p style={{ marginBottom: 0 }}>Try another subject, source or task. Broader agendas can be developed through the specification track.</p></div>}
      {!!result?.items.length && <div className="results">
        {result.items.map(({ problem, profile }) => {
          const task = profile.tasks.find((candidate) => candidate.id === filters.track) ?? profile.tasks.find((candidate) => candidate.id === profile.defaultTrack)!;
          const href = `/work/${encodeURIComponent(problem.id)}?track=${task.id}`;
          return <article key={problem.id} className={styles.row}>
            <div>
              <h3><Link href={href}>{problem.title}</Link></h3>
              <div className={styles.badges}>
                {problem.disciplines.map((discipline) => <span className="badge" key={discipline}>{label(DISCIPLINE_LABEL, discipline)}</span>)}
                <span className="badge">{label(RECORD_TYPE_LABEL, problem.recordType)}</span>
                <span className="badge">Source: {label(RESEARCH_STATUS_LABEL, problem.researchStatus)}</span>
              </div>
              <p className={styles.muted}>{problem.source} · <code style={{ overflowWrap: "anywhere" }}>{problem.id}</code></p>
              <p className={styles.small}>{filters.track ? "Selected task" : "Suggested task"}: <strong>{task.label}</strong></p>
            </div>
            <Link className="btn" href={href} aria-label={`Open workspace for ${problem.title}`}>Open workspace →</Link>
          </article>;
        })}
      </div>}
      {result && result.total > LIMIT && <nav className={styles.pagination} aria-label="Work result pages">
        <button className="btn" type="button" disabled={loading || offset === 0} onClick={() => setOffset(Math.max(0, offset - LIMIT))}>← Previous</button>
        <span className={styles.small}>Page {number(Math.floor(result.offset / LIMIT) + 1)} of {number(Math.ceil(result.total / LIMIT))}</span>
        <button className="btn" type="button" disabled={loading || result.offset + result.items.length >= result.total} onClick={() => setOffset(offset + LIMIT)}>Next →</button>
      </nav>}
    </div>
  </section>;
}
