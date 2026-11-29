"use client";

import { useEffect, useState, type FormEvent } from "react";
import { TRACK_LABEL, type WorkContribution, type WorkTrack } from "@/lib/workflow-core";
import styles from "@/components/WorkStyles.module.css";

type Lease = { id: string; problemId: string; track: WorkTrack; handle: string; agent: string; createdAt: string; expiresAt: string };
type WorkNote = { id: string; problemId: string; track: WorkTrack; handle: string; text: string; createdAt: string };
type Reservation = { token: string; lease: Lease };
type TemplateLinks = { submissionTemplate: string; reportTemplate: string };
type Detail = {
  activity: { available: boolean; leases: Lease[]; notes: WorkNote[] };
  contributions: WorkContribution[];
  links: TemplateLinks & { brief: string; repository: string; native: string | null };
};
const REVIEW_LABEL = {
  recorded: "Recorded · awaiting review", "accepted-contribution": "Contribution accepted after review",
  "needs-revision": "Revision requested", rejected: "Contribution rejected", withdrawn: "Contribution withdrawn",
};
const HANDLE = /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$/;
function validReservation(value: unknown): value is Reservation {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Reservation;
  return typeof candidate.token === "string" && /^[0-9a-f]{64}$/.test(candidate.token)
    && !!candidate.lease && ["id", "problemId", "track", "handle", "agent", "createdAt", "expiresAt"].every((key) => typeof candidate.lease[key as keyof Lease] === "string")
    && Number.isFinite(Date.parse(candidate.lease.expiresAt));
}
const date = (value: string) => {
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? value : `${parsed.toLocaleString("en-GB", { timeZone: "UTC", year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })} UTC`;
};
function webUrl(value: string | undefined): string | null {
  if (!value) return null;
  try { const url = new URL(value); return ["https:", "http:"].includes(url.protocol) ? url.href : null; } catch { return null; }
}
function repositoryFile(repository: string, path: string): string | null {
  if (!path.startsWith("work/") || path.split("/").some((part) => !part || part === "." || part === ".." || part.includes("\\"))) return null;
  return `${repository}/blob/main/${path.split("/").map(encodeURIComponent).join("/")}`;
}
function templateUrl(path: string, handle: string): string | null {
  if (!path.startsWith("/api/work/")) return null;
  const url = new URL(path, "https://workspace.invalid");
  if (HANDLE.test(handle.trim())) url.searchParams.set("handle", handle.trim());
  return `${url.pathname}${url.search}`;
}
function errorMessage(code: unknown): string {
  if (code === "work_reserved") return "This task already has an active reservation. Refresh the activity to see who is working on it.";
  if (code === "lease_expired_or_unknown") return "This reservation has expired or is no longer available. Make a new reservation to continue posting notes.";
  if (code === "work_store_unavailable") return "The coordination service could not store this action. Your work can continue locally; try again when the service is available.";
  return "The action could not be confirmed as stored. Check the details and try again.";
}

function Contribution({ item, repositoryUrl }: { item: WorkContribution; repositoryUrl: string }) {
  const report = repositoryFile(repositoryUrl, item.reportPath);
  const manifest = repositoryFile(repositoryUrl, item.path);
  const packagePath = item.path.slice(0, item.path.lastIndexOf("/") + 1);
  return <article className={styles.contribution}>
    <h3>{report ? <a href={report} target="_blank" rel="noopener noreferrer">{item.title} ↗</a> : item.title}</h3>
    <div className={styles.badges}>
      <span className="badge">{TRACK_LABEL[item.track]}</span>
      <span className="badge">{REVIEW_LABEL[item.state] ?? item.state}</span>
      <span className="badge">Claim: proposed</span>
    </div>
    <p className={styles.small}>By @{item.author} · <time dateTime={item.createdAt}>{date(item.createdAt)}</time></p>
    <p>{item.summary}</p>
    <p><strong>Scope:</strong> {item.claim.scope}</p>
    {!!item.evidence?.length && <details className={styles.details}>
      <summary>Evidence and artifacts ({item.evidence.length})</summary>
      <ul className={styles.list}>{item.evidence.map((entry, index) => {
        const href = entry.url ? webUrl(entry.url) : entry.path ? repositoryFile(repositoryUrl, `${packagePath}${entry.path}`) : null;
        return <li key={index}>
          {href ? <a href={href} target="_blank" rel="noopener noreferrer">{entry.label} ↗</a> : entry.label}
          <span className={styles.small}> · {entry.kind}</span>
          {entry.sha256 && <div className={styles.small}>SHA-256: <code className={styles.code}>{entry.sha256}</code></div>}
        </li>;
      })}</ul>
    </details>}
    {item.reviews?.map((review) => <details className={styles.details} key={review.id}>
      <summary>{REVIEW_LABEL[review.verdict]} · @{review.reviewer}</summary>
      <p className={styles.small}><time dateTime={review.createdAt}>{date(review.createdAt)}</time> · review of this exact submission digest</p>
      <p><strong>Review scope:</strong> {review.scope}</p>
      <p>{review.rationale}</p>
      {!!review.evidence?.length && <ul className={styles.list}>{review.evidence.map((entry, index) => {
        const href = webUrl(entry.url);
        return <li key={index}>{href ? <a href={href} target="_blank" rel="noopener noreferrer">{entry.label} ↗</a> : entry.label}</li>;
      })}</ul>}
    </details>)}
    <details className={styles.details}>
      <summary>Submission record and integrity</summary>
      <p className={styles.small}>Manifest SHA-256: <code className={styles.code}>{item.submissionSha256}</code></p>
      <div className={styles.actions}>
        {manifest && <a href={manifest} target="_blank" rel="noopener noreferrer">Read manifest ↗</a>}
        {report && <a href={report} target="_blank" rel="noopener noreferrer">Read report ↗</a>}
      </div>
    </details>
  </article>;
}

export default function WorkControls({ problemId, track, repositoryUrl }: { problemId: string; track: WorkTrack; repositoryUrl: string }) {
  const storageKey = `academic-work:${problemId}:${track}`;
  const [detail, setDetail] = useState<Detail | null>(null);
  // Keep the first template pair together even when activity is refreshed after a reservation or note.
  const [templates, setTemplates] = useState<TemplateLinks | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [refresh, setRefresh] = useState(0);
  const [own, setOwn] = useState<Reservation | null>(null);
  const [handle, setHandle] = useState("");
  const [agent, setAgent] = useState("");
  const [text, setText] = useState("");
  const [reason, setReason] = useState("completed");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [storageNotice, setStorageNotice] = useState("");

  function saveReservation(value: Reservation | null) {
    setOwn(value);
    try {
      if (value) sessionStorage.setItem(storageKey, JSON.stringify(value));
      else sessionStorage.removeItem(storageKey);
    } catch {
      setStorageNotice("This browser cannot keep the reservation token for a reload. Keep this page open while using it.");
    }
  }

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(storageKey);
      if (!raw) return;
      const stored: unknown = JSON.parse(raw);
      if (!validReservation(stored) || stored.lease.problemId !== problemId || stored.lease.track !== track || Date.parse(stored.lease.expiresAt) <= Date.now()) {
        sessionStorage.removeItem(storageKey); return;
      }
      setOwn(stored); setHandle(stored.lease.handle); setAgent(stored.lease.agent);
    } catch { /* A malformed or unavailable session store does not prevent reading or contributing. */ }
  }, [storageKey, problemId, track]);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true); setLoadError("");
    (async () => {
      try {
        const response = await fetch(`/api/work/${encodeURIComponent(problemId)}?track=${track}`, { signal: controller.signal, cache: "no-store", headers: { Accept: "application/json" } });
        if (!response.ok) throw new Error("Current activity and contributions could not be loaded. You can still read the source and use the agent brief.");
        const data: Detail = await response.json();
        if (!data.activity || !Array.isArray(data.activity.leases) || !Array.isArray(data.contributions)) throw new Error("The workspace returned an incomplete activity response. Please refresh.");
        if (!controller.signal.aborted) {
          setDetail(data);
          setTemplates((current) => current ?? { submissionTemplate: data.links.submissionTemplate, reportTemplate: data.links.reportTemplate });
        }
      } catch (cause) {
        if (!controller.signal.aborted) setLoadError(cause instanceof Error ? cause.message : "Workspace activity is unavailable.");
      } finally { if (!controller.signal.aborted) setLoading(false); }
    })();
    return () => controller.abort();
  }, [problemId, track, refresh]);

  async function post(action: "claim" | "beat" | "note" | "release", body: Record<string, string>) {
    setBusy(true); setMessage(""); setError("");
    try {
      const response = await fetch(`/api/work/${action}`, {
        method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(body),
      });
      const data = await response.json();
      if (!response.ok || data.stored !== true) {
        if (response.status === 410) saveReservation(null);
        if (response.status === 409 || response.status === 410) setRefresh((value) => value + 1);
        throw new Error(errorMessage(data.error));
      }
      setRefresh((value) => value + 1);
      return data;
    } catch (cause) {
      setError(cause instanceof Error && !/fetch|network|json/i.test(cause.message) ? cause.message : "The action could not be confirmed as stored. Refresh the activity before trying again.");
      return null;
    } finally { setBusy(false); }
  }

  async function claim(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = await post("claim", { problem: problemId, track, handle: handle.trim(), agent: agent.trim() });
    if (data && validReservation(data)) {
      saveReservation({ token: data.token, lease: data.lease }); setMessage("Reservation stored. This tab holds its management token.");
    } else if (data) setError("The response did not include a usable reservation token. Refresh the activity before trying again.");
  }
  async function beat() {
    if (!own) return;
    const data = await post("beat", { token: own.token });
    if (data?.lease) { saveReservation({ token: own.token, lease: data.lease }); setMessage("Reservation extended and stored."); }
  }
  async function note(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!own) return;
    const data = await post("note", { token: own.token, text: text.trim() });
    if (data?.note) { setText(""); setMessage("Progress note stored."); }
  }
  async function release() {
    if (!own) return;
    const data = await post("release", { token: own.token, reason: reason.trim() });
    if (data?.released === true) { saveReservation(null); setReason("completed"); setMessage("Reservation released."); }
  }

  const leases = detail?.activity.leases.filter((lease) => lease.track === track) ?? [];
  const notes = detail?.activity.notes.filter((entry) => entry.track === track) ?? [];
  const manifest = templates ? templateUrl(templates.submissionTemplate, handle) : null;
  const report = templates ? templateUrl(templates.reportTemplate, handle) : null;
  const templateId = manifest ? new URL(manifest, "https://workspace.invalid").searchParams.get("id") : null;

  return <>
    <section className={`panel ${styles.anchor}`} id="work-coordinate" aria-labelledby="work-coordinate-title">
      <div className={styles.actions} style={{ justifyContent: "space-between" }}>
        <h2 className={styles.sectionTitle} id="work-coordinate-title" style={{ marginBottom: 0 }}>Coordinate this task</h2>
        <button type="button" className="btn" disabled={loading || busy} onClick={() => setRefresh((value) => value + 1)}>{loading ? "Refreshing…" : "Refresh activity"}</button>
      </div>
      <p className={styles.small}>Optional reservations help people avoid overlapping work on <strong>{TRACK_LABEL[track].toLowerCase()}</strong>. Handles are self-reported; a reservation establishes no authorship or exclusive right.</p>
      {loadError && <p role="alert" className={`${styles.notice} ${styles.error}`}>{loadError}</p>}
      {detail?.activity.available === false && <p role="status" className={styles.notice}>Live coordination is currently unavailable. Source material, the agent brief and contribution templates remain usable.</p>}
      {detail?.activity.available && <div aria-live="polite">
        {!leases.length && <p className={styles.small}>No active reservation is recorded for this task.</p>}
        <ul className={styles.activityList}>{leases.map((lease) => <li key={lease.id}>
          <strong>@{lease.handle}</strong> · {lease.agent}
          {own?.lease.id === lease.id && <span className="badge" style={{ marginLeft: 8 }}>Managed in this tab</span>}
          <div className={styles.small}>Expires <time dateTime={lease.expiresAt}>{date(lease.expiresAt)}</time></div>
        </li>)}</ul>
      </div>}
      <p role="status" className={styles.small} style={{ margin: message ? "12px 0" : 0 }}>{message}</p>
      {error && <p role="alert" className={`${styles.notice} ${styles.error}`}>{error}</p>}
      {storageNotice && <p role="status" className={styles.notice}>{storageNotice}</p>}
      {own ? <>
        <p className={styles.small}>This tab holds a token for @{own.lease.handle}; its last stored expiry is {date(own.lease.expiresAt)}.</p>
        <form className={styles.form} onSubmit={note}>
          <label htmlFor="work-note">Leave a public progress note
            <textarea className="input" id="work-note" value={text} onChange={(event) => setText(event.target.value)} maxLength={2000} required placeholder="Record what you tried, evidence or useful next steps. Keep private information out of public notes." />
          </label>
          <div className={styles.actions}>
            <button className="btn primary" type="submit" disabled={busy || !text.trim()}>Save progress note</button>
            <button className="btn" type="button" disabled={busy} onClick={beat}>Extend reservation</button>
          </div>
        </form>
        <details className={styles.details}>
          <summary>Hand this task back</summary>
          <div className={styles.form}>
            <label htmlFor="work-release-reason"><span id="work-release-reason-label">Handoff reason</span>
              <select className="select" id="work-release-reason" aria-labelledby="work-release-reason-label" value={reason} onChange={(event) => setReason(event.target.value)}>
                <option value="completed">Finished this work session</option>
                <option value="submitted">Submitted a contribution</option>
                <option value="blocked">Blocked on a dependency or question</option>
                <option value="time_limit">Reached a time limit</option>
                <option value="abandoned">Leaving this task available</option>
              </select>
            </label>
            <div><button type="button" className="btn" disabled={busy} onClick={release}>Release reservation</button></div>
          </div>
        </details>
      </> : <form className={styles.form} onSubmit={claim}>
        <label htmlFor="work-handle">Your GitHub handle
          <input className="input" id="work-handle" value={handle} onChange={(event) => setHandle(event.target.value)} autoComplete="username" maxLength={39} pattern="[A-Za-z0-9][A-Za-z0-9-]{0,38}" required placeholder="Handle without @" />
        </label>
        <label htmlFor="work-agent">Agent or working setup
          <input className="input" id="work-agent" value={agent} onChange={(event) => setAgent(event.target.value)} maxLength={100} required placeholder="For example: local research agent, or manual work" />
        </label>
        <div><button className="btn" type="submit" disabled={busy || loading || (detail?.activity.available === true && leases.length > 0)}>{busy ? "Saving…" : "Reserve this task"}</button></div>
      </form>}
      <details className={styles.details} open={notes.length > 0}>
        <summary>Public progress notes ({notes.length})</summary>
        {!notes.length && <p className={styles.small}>{detail?.activity.available ? "No notes are recorded for this task yet." : "Notes are unavailable until activity can be loaded."}</p>}
        <ul className={styles.activityList}>{notes.map((entry) => <li key={entry.id}>
          <div className={styles.small}>@{entry.handle} · <time dateTime={entry.createdAt}>{date(entry.createdAt)}</time></div>
          <p className={styles.note}>{entry.text}</p>
        </li>)}</ul>
      </details>
    </section>

    <section className={`panel ${styles.anchor}`} id="work-contribute" aria-labelledby="work-contribute-title">
      <h2 className={styles.sectionTitle} id="work-contribute-title">Prepare a contribution for review</h2>
      <p className={styles.muted}>The package pairs a structured manifest with a readable report. Describe the exact claim, include evidence and limitations, and link any artifacts to their hashes.</p>
      <div className={styles.actions}>
        {manifest && <a className="btn" href={manifest} download="submission.json">Download manifest template</a>}
        {report && <a className="btn" href={report} download="report.md">Download report template</a>}
      </div>
      {templateId && <p className={styles.small}>Save both files under <code className={styles.code}>work/submissions/{templateId}/</code>. These are editable drafts; complete the required evidence before validation.</p>}
      {!templates && <p className={styles.small}>{loading ? "Loading the paired templates…" : "Template downloads are unavailable. Package initialization needs the catalogue service; keep research notes locally and refresh when it is available."}</p>}
      <ol className={styles.list}>
        <li>Initialize a package with the repository tool, or use the paired templates above.</li>
        <li>Complete its scoped claim and report. Put optional files under <code>artifacts/</code>, and update report and artifact SHA-256 values after editing.</li>
        <li>Validate the package, then submit its files as a pull request for review.</li>
      </ol>
      <pre className={`lean ${styles.code}`}>{`python3 tools/work.py init ${JSON.stringify(problemId)} --track ${track}\npython3 tools/work.py check <UUID> --refresh-hashes\npython3 tools/work.py submit <UUID>`}</pre>
      <p className={styles.small}>Run these commands from your checkout. Replace <code>&lt;UUID&gt;</code> with the package identifier. The tool’s submit command opens a pull request; a reservation is optional.</p>
      <p className={styles.small}>Validation checks the package structure, source, paths and hashes. Declared experiment or build commands are documentation. Scientific assessment and independent checks appear as separate review evidence.</p>
      <p className={styles.small}>After a package has been reviewed, preserve its files and review history. Prepare any revision under a new submission UUID and link the earlier submission.</p>
      <a href={`${repositoryUrl}/tree/main/work`} target="_blank" rel="noopener noreferrer">Read contribution and review guidance ↗</a>
    </section>

    <section className={`panel ${styles.anchor}`} id="work-contributions" aria-labelledby="work-contributions-title">
      <h2 className={styles.sectionTitle} id="work-contributions-title">Recorded contributions and reviews</h2>
      <p className={styles.small}>This history includes committed contributions across this record’s tasks. Acceptance applies to the review’s stated scope and submission digest. It does not by itself settle the source problem, award a prize, or enter a proof in the native checker.</p>
      {!detail && <p role="status" className={styles.small}>{loading ? "Loading contribution history…" : "Contribution history is unavailable; refresh the activity to retry."}</p>}
      {detail?.contributions.length === 0 && <p className={styles.muted}>No committed contributions are recorded here yet. Live notes and open pull requests are separate from this history.</p>}
      {detail?.contributions.map((item) => <Contribution key={item.id} item={item} repositoryUrl={repositoryUrl} />)}
    </section>
  </>;
}
