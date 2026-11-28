import Link from "@/components/Link";
import { offersForProblem, offerIsOpen, PRIZE_STATUS_LABEL } from "@/lib/prize-registry";

export default function PrizeOffers({ problemId }: { problemId: string }) {
  const offers = offersForProblem(problemId);
  if (!offers.length) return null;
  return <section className="panel" aria-labelledby="research-prize-offers">
    <h4 id="research-prize-offers">Prize offers and conditions</h4>
    {offers.map((offer) => <article key={offer.id} style={{ margin: "16px 0", paddingBottom: 14, borderBottom: "1px solid var(--border)" }}>
      <strong>{offer.amount.display}</strong>
      <p style={{ margin: "5px 0" }}>{offer.title}</p>
      <p style={{ margin: "5px 0", fontSize: ".88rem", color: "var(--muted)" }}>
        {offerIsOpen(offer) ? "Open offer" : offer.availability === "open" ? "Deadline passed" : PRIZE_STATUS_LABEL[offer.availability]}
        {" · "}{offer.amount.scope.replace(/-/g, " ")}
      </p>
      <p style={{ margin: "6px 0", fontSize: ".88rem" }}>{offer.eligibility.summary}</p>
      {offer.conditions[0] && <p style={{ fontSize: ".88rem" }}>{offer.conditions[0]}</p>}
      <a href={offer.rulesUrl} target="_blank" rel="noopener noreferrer">Sponsor rules ↗</a>
      {" · "}<Link href={`/prizes?status=all&scope=all#${offer.id}`}>Full conditions</Link>
      <p style={{ color: "var(--muted)", fontSize: ".78rem", marginBottom: 0 }}>Checked {offer.checkedAt}. The sponsor decides eligibility and payment.</p>
    </article>)}
  </section>;
}
