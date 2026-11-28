"use client";
import { useEffect, useRef, useState } from "react";
import ProblemRow, { type RowData } from "./ProblemRow";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL, RESEARCH_STATUS_LABEL, FORMALIZATION_LABEL } from "@/lib/taxonomy";

type Props = { sources: string[]; fields: string[]; disciplines?: string[]; initial: { total: number; items: RowData[] }; counts: Record<string, number>; initialSource?: string; initialKind?: string; initialDiscipline?: string };

const KINDS = [
  ["all", "Everything"],
  ["external", "Research catalogues"],
  ["open", "Open problems: find a proof"],
  ["unformalized", "Open, not yet in Lean"],
  ["known", "Known results: formalize the proof"],
  ["warmup", "Warm-ups"],
] as const;
const FILTER_LABEL_STYLE = { display: "grid", gap: 5, minWidth: 0, color: "var(--muted)", fontSize: ".8rem" } as const;

export default function Search({ sources, fields, disciplines = Object.keys(DISCIPLINE_LABEL), initial, counts, initialSource, initialKind, initialDiscipline }: Props) {
  const [q, setQ] = useState("");
  const [kind, setKind] = useState(initialKind ?? "all");
  const [source, setSource] = useState(initialSource ?? "all");
  const [discipline, setDiscipline] = useState(initialDiscipline ?? "all");
  const [field, setField] = useState("all");
  const [recordType, setRecordType] = useState("all");
  const [researchStatus, setResearchStatus] = useState("all");
  const [formalization, setFormalization] = useState("all");
  const [sort, setSort] = useState("default");
  const [data, setData] = useState(initial);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const first = useRef(true);
  const latestQuery = useRef("");

  function params(offset: number) {
    const sp = new URLSearchParams({ kind, source, discipline, field, recordType, researchStatus, formalization, limit: "30", offset: String(offset) });
    if (q.trim()) sp.set("q", q.trim());
    if (sort !== "default") sp.set("sort", sort);
    return sp.toString();
  }
  latestQuery.current = params(0);

  useEffect(() => {
    if (first.current) { first.current = false; return; }
    const ctl = new AbortController();
    const t = setTimeout(async () => {
      setLoading(true);
      setError("");
      try {
        const r = await fetch(`/api/problems?${params(0)}`, { signal: ctl.signal });
        if (!r.ok) throw new Error("Search request failed");
        const j = await r.json();
        setData({ total: j.total, items: j.items });
      } catch {
        if (!ctl.signal.aborted) setError("The catalogue could not be loaded. Please try changing a filter or searching again.");
      } finally {
        if (!ctl.signal.aborted) setLoading(false);
      }
    }, 180);
    return () => { clearTimeout(t); ctl.abort(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q, kind, source, discipline, field, recordType, researchStatus, formalization, sort]);

  async function more() {
    const query = params(0);
    setLoading(true);
    setError("");
    try {
      const r = await fetch(`/api/problems?${params(data.items.length)}`);
      if (!r.ok) throw new Error("Search request failed");
      const j = await r.json();
      if (query === latestQuery.current) setData((d) => ({ total: j.total, items: [...d.items, ...j.items] }));
    } catch {
      if (query === latestQuery.current) setError("More entries could not be loaded. Please try again.");
    } finally {
      if (query === latestQuery.current) setLoading(false);
    }
  }

  return (
    <div>
      <div className="searchbar">
        <input className="input q" type="search" placeholder="Search problems, quantum physics, learning theory, biology, databases…"
          value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search problems" />
        <label style={FILTER_LABEL_STYLE}><span>Subject</span>
          <select className="select" value={discipline} onChange={(e) => { setDiscipline(e.target.value); setField("all"); }} aria-label="Subject">
            <option value="all">All subjects</option>
            {disciplines.map((s) => <option key={s} value={s}>{DISCIPLINE_LABEL[s] ?? s}</option>)}
          </select>
        </label>
        <label style={FILTER_LABEL_STYLE}><span>Topic</span>
          <select className="select" value={field} onChange={(e) => setField(e.target.value)} aria-label="Topic">
            <option value="all">All topics</option>
            {fields.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </label>
        <label style={FILTER_LABEL_STYLE}><span>Source</span>
          <select className="select" value={source} onChange={(e) => setSource(e.target.value)} aria-label="Source">
            <option value="all">All sources</option>
            {sources.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </label>
        <label style={FILTER_LABEL_STYLE}><span>Entry type</span>
          <select className="select" value={recordType} onChange={(e) => setRecordType(e.target.value)} aria-label="Entry type">
            <option value="all">All entry types</option>
            {Object.entries(RECORD_TYPE_LABEL).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
        <label style={FILTER_LABEL_STYLE}><span>Source status</span>
          <select className="select" value={researchStatus} onChange={(e) => setResearchStatus(e.target.value)} aria-label="Source status">
            <option value="all">All source statuses</option>
            {Object.entries(RESEARCH_STATUS_LABEL).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
        <label style={FILTER_LABEL_STYLE}><span>Lean availability</span>
          <select className="select" value={formalization} onChange={(e) => setFormalization(e.target.value)} aria-label="Lean availability">
            <option value="all">All records</option>
            <option value="available">Any Lean source available</option>
            {Object.entries(FORMALIZATION_LABEL).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
        <label style={FILTER_LABEL_STYLE}><span>Sort</span>
          <select className="select" value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Sort">
            <option value="default">{q ? "Most relevant" : kind === "external" ? "Catalogue order" : "Most famous first"}</option>
            {kind !== "external" && <>
              {(q || sort === "famous") && <option value="famous">Most famous first</option>}
              <option value="active">Most agents now</option>
              <option value="easiest">Easiest proof tasks first</option>
              <option value="hardest">Hardest proof tasks first</option>
              <option value="prize">Biggest prize</option>
            </>}
          </select>
        </label>
      </div>
      <div className="tabs" role="group" aria-label="Catalogue section">
        {KINDS.map(([k, label]) => (
          <button key={k} className="tab" aria-pressed={kind === k} onClick={() => { setKind(k); if (k === "external") setSort("default"); }}>
            {label}{k !== "all" && counts[k] ? ` · ${counts[k].toLocaleString("en-US")}` : ""}
          </button>
        ))}
      </div>
      <div className="count">{loading ? "Searching…" : `${data.total.toLocaleString("en-US")} results`}</div>
      {error && <p role="alert" style={{ color: "var(--muted)" }}>{error}</p>}
      <div className="results">
        {data.items.map((p) => <ProblemRow key={p.id} p={p} />)}
        {data.items.length === 0 && !loading && <div className="row"><div><h3>Nothing matches.</h3><p>Try fewer words or another filter.</p></div></div>}
      </div>
      {data.items.length < data.total && (
        <button className="btn more" onClick={more} disabled={loading}>{loading ? "Loading…" : "Show 30 more"}</button>
      )}
    </div>
  );
}
