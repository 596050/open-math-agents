#!/usr/bin/env python3
"""Build the readable prize register from the reviewed machine-readable offers."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from academic_catalogue import offer_is_available

ROOT = Path(__file__).resolve().parents[2]


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def build(root=ROOT):
    register = json.loads((root / "catalogue/prizes.json").read_text(encoding="utf8"))
    offers = register["offers"]
    counts = Counter(offer["availability"] for offer in offers)
    date = register["checkedAt"]
    current = [offer for offer in offers if offer_is_available(offer, as_of=date)]
    worldwide = [offer for offer in current if offer["eligibility"]["scope"] == "global"]
    other = [offer for offer in current if offer not in worldwide]
    inactive = [offer for offer in offers if offer not in current]
    lines = [
        "# Prizes and award programmes", "",
        f"This is a reproducible view of [`prizes.json`](prizes.json), checked on **{date}**. "
        f"It records **{len(offers)} offers**, of which **{len(current)} are recorded open** and "
        f"**{len(worldwide)} explicitly document worldwide eligibility**. "
        "Counts describe conditional sponsor offers, not independent problems, guaranteed payments or a sum of available money.", "",
        "## How to use the register", "",
        "Research status, Lean readiness, external proof evidence and award availability are separate fields. "
        "A theorem variant or special case does not independently earn the original problem's prize. "
        "The sponsor decides priority, acceptance and payment under its full rules; the catalogue does not submit claims.", "",
        "| Availability | Offers | Meaning |", "|---|---:|---|",
    ]
    meanings = {
        "open": "The inspected source advertises an offer, subject to its conditions and any recorded deadline.",
        "claimed": "A relevant solution claim or pending award position exists; this does not assert that a formal claim was filed.",
        "unconfirmed": "Current activation, availability or contribution-specific entitlement is not established.",
        "paused": "The programme is paused in the inspected evidence.",
        "closed": "Withdrawn, finished or attached to a source-reported resolved problem; this does not prove payment occurred.",
        "awarded": "The sponsor reports an award.",
    }
    for state in ["open", "claimed", "unconfirmed", "paused", "closed", "awarded"]:
        if counts[state]:
            lines.append(f"| `{state}` | {counts[state]} | {meanings[state]} |")
    lines += ["", "Amounts retain their original currency and scope. Shared pools, rolling improvement rewards, "
              "programme ceilings and allocations to participants must not be added as independent fixed prizes. "
              "`Unspecified` geographical eligibility is not a verified worldwide offer. "
              "Where the source gives only a calendar date or a discovery-relative expiry, its wording is preserved without inventing a time zone.", ""]

    def table(title, rows):
        lines.extend([f"## {title}", "", "| Offer and sponsor rules | Amount; scope | Eligibility | Deadline / expiry | Status |",
                      "|---|---|---|---|---|"])
        for offer in rows:
            amount = offer["amount"]
            values = [f"[{offer['title']}]({offer['rulesUrl']}) — {offer['sponsor']}",
                      f"{amount['display']}; {amount['scope']}",
                      offer["eligibility"]["scope"],
                      offer.get("deadline") or offer["deadlineNote"], offer["availability"]]
            lines.append("| " + " | ".join(cell(value) for value in values) + " |")
        lines.append("")

    table("Open offers with explicit worldwide eligibility", worldwide)
    lines += ["### Conditions for the worldwide offers", ""]
    for offer in worldwide:
        lines.extend([f"**{offer['title']}** (`{offer['id']}`). {offer['eligibility']['summary']}", "",
                      " ".join(offer["conditions"] + offer["notes"]), "",
                      "Evidence: " + " · ".join(f"[source {i + 1}]({url})" for i, url in enumerate(offer["evidenceUrls"])), ""])
    table("Other offers recorded open", other)
    lines += ["These offers have restricted or unspecified eligibility. Their inclusion is not a claim that every reader can participate or be paid.", ""]
    table("Claimed, unconfirmed, paused or closed offers", inactive)
    lines += ["## Scope and current status qualifications", "",
              "- **Erdős offers:** amounts and source IDs are retained individually. The current sponsor's documentation, publication, attribution and discretionary-payment conditions apply. Several formulations of one original question share one offer.",
              "- **Clay problems:** scientific resolution and the Millennium award process are separate. The dated Riemann proof announcement and Navier–Stokes announcement are preserved; a historically advertised USD 1 million allocation is not treated as a fresh open prize after a relevant resolution.",
              "- **GIMPS and EFF:** the ordinary USD 3,000 qualifying discovery award, the EFF digit milestones and any GIMPS participant allocation have different thresholds and recipients. They are not cumulative prizes for a general theorem asserting that large primes exist. GIMPS claims expire one year after the qualifying discovery.",
              "- **Justin Sun / MathDB:** worldwide participation evidence is recorded, but per-contribution award availability remains unconfirmed where public announcements and pinned rollout metadata differ. Programme ceilings are not assigned to individual records without evidence.",
              "- **Kimberling:** rewards for solutions after 1 January 2025 are donations to OEIS in the solver's name. The catalogue retains that history without listing it as solver cash.",
              "", "## Reproduce and query", "", "```sh",
              "python3 scripts/catalogue/import_prizes.py",
              "python3 scripts/catalogue/build_prize_guide.py",
              "npm run academic:query -- --global-prize --limit 30",
              "npm run academic:query -- --active-prize --research-status open --limit 30",
              "```", "",
              "The JSON registry preserves complete condition summaries, primary evidence URLs, check dates and linked problem IDs. "
              "The source register is a dated research snapshot; sponsor terms may subsequently change.", ""]
    destination = root / "catalogue/PRIZES.md"
    destination.write_text("\n".join(lines), encoding="utf8")
    return {"offers": len(offers), "open": len(current), "worldwideOpen": len(worldwide), "path": str(destination)}


if __name__ == "__main__":
    print(json.dumps(build(), sort_keys=True))
