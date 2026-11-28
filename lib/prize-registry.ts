import prizeRegistry from "@/catalogue/prizes.json";

/** A sponsor's offer is distinct from a problem and from any Lean formulation. */
export type PrizeOffer = {
  id: string;
  title: string;
  sponsor: string;
  problemIds: string[];
  amount: { value: number | null; currency: string | null; scope: string; display: string };
  availability: "open" | "claimed" | "awarded" | "closed" | "paused" | "unconfirmed";
  eligibility: { scope: "global" | "restricted" | "unspecified"; summary: string; evidenceUrls: string[] };
  deadline: string | null;
  deadlineNote: string;
  conditions: string[];
  rulesUrl: string;
  evidenceUrls: string[];
  checkedAt: string;
  notes: string[];
};

export const PRIZE_REGISTRY_CHECKED = prizeRegistry.checkedAt;
export const PRIZE_OFFERS = prizeRegistry.offers as unknown as PrizeOffer[];
export const PRIZE_STATUS_LABEL: Record<PrizeOffer["availability"], string> = {
  open: "Open offer",
  claimed: "Solution claimed / award under review",
  awarded: "Awarded",
  closed: "Closed or withdrawn",
  paused: "Paused",
  unconfirmed: "Availability unconfirmed",
};

const byProblem = new Map<string, PrizeOffer[]>();
for (const offer of PRIZE_OFFERS) {
  for (const id of new Set(offer.problemIds)) {
    byProblem.set(id, [...(byProblem.get(id) ?? []), offer]);
  }
}

export function offersForProblem(id: string): PrizeOffer[] {
  const direct = byProblem.get(id);
  if (direct?.length) return direct;
  // A variant inherits the original offer's availability, never a separate
  // entitlement. This also prevents old source badges reviving closed offers.
  const erdos = /^Erdos(\d+)(?:\.|$)/.exec(id) ?? /^erdos-(\d+)$/.exec(id);
  return erdos ? PRIZE_OFFERS.filter((o) => o.id === `erdos-${erdos[1]}`) : [];
}

export function offerIsOpen(offer: PrizeOffer, at = new Date()): boolean {
  if (offer.availability !== "open") return false;
  if (!offer.deadline) return true;
  // Date-only sponsor deadlines remain inclusive through their displayed day.
  const value = /^\d{4}-\d{2}-\d{2}$/.test(offer.deadline)
    ? `${offer.deadline}T23:59:59.999Z` : offer.deadline;
  const end = Date.parse(value);
  return Number.isFinite(end) && end >= at.getTime();
}

export function currentPrizeOffers(options: { globalOnly?: boolean; status?: string; currency?: string; at?: Date } = {}): PrizeOffer[] {
  return PRIZE_OFFERS.filter((offer) => {
    if (options.status && options.status !== "all") {
      if (options.status === "open" ? !offerIsOpen(offer, options.at) : offer.availability !== options.status) return false;
    }
    if (options.globalOnly && offer.eligibility.scope !== "global") return false;
    if (options.currency && options.currency !== "all" && offer.amount.currency !== options.currency) return false;
    return true;
  }).sort((a, b) => {
    // Amounts in different currencies and shared pools are never added or converted.
    const ac = a.amount.currency ?? "ZZZ", bc = b.amount.currency ?? "ZZZ";
    return ac.localeCompare(bc) || (b.amount.value ?? -1) - (a.amount.value ?? -1) || a.title.localeCompare(b.title);
  });
}
