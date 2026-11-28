import { NextRequest, NextResponse } from "next/server";
import { currentPrizeOffers, PRIZE_OFFERS, PRIZE_REGISTRY_CHECKED } from "@/lib/prize-registry";

export const revalidate = 300;
export async function GET(request: NextRequest) {
  const q = request.nextUrl.searchParams, id = q.get("id");
  const offers = id ? PRIZE_OFFERS.filter((o) => o.id === id) : currentPrizeOffers({
    status: q.get("status") ?? "all", globalOnly: q.get("scope") === "global", currency: q.get("currency") ?? "all",
  });
  if (id && !offers.length) return NextResponse.json({ error: "Unknown prize offer" }, { status: 404 });
  return NextResponse.json({ schemaVersion: "1.0.0", checkedAt: PRIZE_REGISTRY_CHECKED, total: offers.length, offers }, {
    headers: { "Cache-Control": "public, max-age=300", "X-Content-Type-Options": "nosniff" },
  });
}
