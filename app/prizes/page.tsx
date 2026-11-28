import Link from "@/components/Link";
import Title from "@/components/Title";
import { getProblem } from "@/lib/catalog";
import { currentPrizeOffers, offerIsOpen, PRIZE_OFFERS, PRIZE_REGISTRY_CHECKED, PRIZE_STATUS_LABEL, type PrizeOffer } from "@/lib/prize-registry";

export const revalidate = 300;
export const metadata = {
  title: "Academic prize opportunities",
  description: "Research and computational prizes with original currencies, eligibility, deadlines, sponsor rules and dated evidence.",
};

const scopeLabel: Record<string, string> = {
  "per-problem": "For the complete problem", "shared-pool": "Shared programme pool",
  milestone: "Milestone reward", variable: "Variable reward under sponsor rules",
};

function Offer({ offer }: { offer: PrizeOffer }) {
  const problems = offer.problemIds.flatMap((id) => { const p = getProblem(id); return p ? [p] : []; });
  const status = offer.availability === "open" && !offerIsOpen(offer) ? "Deadline passed" : PRIZE_STATUS_LABEL[offer.availability];
  return <article id={offer.id} className="panel" style={{ scrollMarginTop: 90 }}>
    <div style={{ display: "flex", gap: 16, justifyContent: "space-between", alignItems: "baseline", flexWrap: "wrap" }}>
      <h2 style={{ margin: 0, fontSize: "1.2rem" }}>{offer.title}</h2>
      <strong style={{ fontSize: "1.2rem" }}>{offer.amount.display}</strong>
    </div>
    <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 12 }}>
      <span className="badge">{status}</span>
      <span className="badge">{offer.eligibility.scope === "global" ? "Worldwide eligibility" : offer.eligibility.scope === "restricted" ? "Eligibility restrictions" : "Geographic eligibility unspecified"}</span>
      <span className="badge">{scopeLabel[offer.amount.scope] ?? offer.amount.scope}</span>
    </div>
    <p>Offered by <b>{offer.sponsor}</b>.</p>
    <p style={{ color: "var(--muted)" }}>{offer.eligibility.summary}</p>
    <p><b>Deadline:</b> {offer.deadline ?? "No fixed date recorded"}{offer.deadlineNote ? ` — ${offer.deadlineNote}` : ""}</p>
    {offer.conditions.length > 0 && <details>
      <summary style={{ cursor: "pointer", fontWeight: 600 }}>Award and submission conditions</summary>
      <ul>{offer.conditions.map((condition, i) => <li key={i} style={{ margin: "7px 0" }}>{condition}</li>)}</ul>
    </details>}
    {offer.notes.length > 0 && <div style={{ fontSize: ".9rem", color: "var(--muted)" }}>{offer.notes.map((note, i) => <p key={i}>{note}</p>)}</div>}
    {problems.length > 0 && <details>
      <summary style={{ cursor: "pointer" }}>Catalogue statements and related formulations ({problems.length})</summary>
      <ul>{problems.map((p) => <li key={p.id}><Link href={`/p/${encodeURIComponent(p.id)}`}><Title id={p.id} title={p.title} /></Link></li>)}</ul>
      <p style={{ fontSize: ".85rem", color: "var(--muted)" }}>The sponsor's complete target and rules decide eligibility. Related formulations and special cases do not create separate rewards.</p>
    </details>}
    <p style={{ display: "flex", flexWrap: "wrap", gap: "8px 18px", alignItems: "center", marginBottom: 0 }}>
      <a href={offer.rulesUrl} target="_blank" rel="noopener noreferrer">Read sponsor rules ↗</a>
      <a href={`/api/prizes?id=${encodeURIComponent(offer.id)}`}>Download offer JSON</a>
      <span style={{ fontSize: ".82rem", color: "var(--muted)" }}>Evidence checked {offer.checkedAt}</span>
    </p>
    <details style={{ marginTop: 12, fontSize: ".84rem" }}><summary>Source evidence</summary><ul>{Array.from(new Set(offer.evidenceUrls)).map((url) => <li key={url} style={{ overflowWrap: "anywhere" }}><a href={url} target="_blank" rel="noopener noreferrer">{url}</a></li>)}</ul></details>
  </article>;
}

type Params = { status?: string; scope?: string; currency?: string };
export default async function Prizes({ searchParams }: { searchParams: Promise<Params> }) {
  const q = await searchParams;
  const status = q.status ?? "open", scope = q.scope ?? "global", currency = q.currency ?? "all";
  const offers = currentPrizeOffers({ status, globalOnly: scope === "global", currency });
  const open = PRIZE_OFFERS.filter((o) => offerIsOpen(o));
  const worldwide = open.filter((o) => o.eligibility.scope === "global");
  const currencies = [...new Set(PRIZE_OFFERS.flatMap((o) => o.amount.currency ? [o.amount.currency] : []))].sort();
  return <main className="wrap" style={{ maxWidth: 1040 }}>
    <div className="crumbs"><Link href="/fields">Research catalogue</Link> / Prizes</div>
    <h1>Academic prize opportunities</h1>
    <p style={{ fontSize: "1.12rem", maxWidth: "78ch" }}>
      Research problems and computational challenges with sponsor-linked cash offers, eligibility and award conditions.
      The registry records <b>{open.length} open offers</b>, including <b>{worldwide.length} with documented worldwide eligibility</b>.
    </p>
    <p style={{ color: "var(--muted)", maxWidth: "85ch" }}>
      Last evidence review: {PRIZE_REGISTRY_CHECKED}. Amounts stay in their original currencies.
      A programme pool is shared according to its rules. The sponsor decides whether a submission meets its requirements and receives an award.
    </p>
    <form method="get" className="panel" style={{ display: "flex", flexWrap: "wrap", gap: 16, alignItems: "end" }}>
      <label>Availability<br /><select name="status" defaultValue={status} style={{ padding: 8 }}>
        <option value="open">Open offers</option><option value="all">All recorded offers</option>
        {Object.entries(PRIZE_STATUS_LABEL).filter(([key]) => key !== "open").map(([key, label]) => <option key={key} value={key}>{label}</option>)}
      </select></label>
      <label>Eligibility<br /><select name="scope" defaultValue={scope} style={{ padding: 8 }}>
        <option value="global">Worldwide, documented</option><option value="all">All eligibility scopes</option>
      </select></label>
      <label>Currency<br /><select name="currency" defaultValue={currency} style={{ padding: 8 }}>
        <option value="all">All currencies</option>{currencies.map((c) => <option key={c} value={c}>{c}</option>)}
      </select></label>
      <button className="btn primary" type="submit">Apply filters</button>
      <a className="btn" href="/api/prizes">Download registry JSON</a>
    </form>
    <p style={{ color: "var(--muted)" }}>{offers.length} offers shown. Ordered within each currency; each sponsor offer appears once.</p>
    <div style={{ display: "grid", gap: 18 }}>{offers.map((offer) => <Offer key={offer.id} offer={offer} />)}</div>
    {offers.length === 0 && <p className="panel">No offers match these filters. <Link href="/prizes?status=all&scope=all">View the complete registry</Link>.</p>}
  </main>;
}
