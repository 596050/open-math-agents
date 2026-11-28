import { PUBLISHED_RESULTS } from "@/lib/published-results";
import { publicationQuery, searchPublications } from "@/lib/published-results-core";

/** Published source evidence; this endpoint never writes to the verified-solutions ledger. */
export async function GET(request: Request) {
  const result = searchPublications(PUBLISHED_RESULTS, publicationQuery(new URL(request.url).searchParams));
  return Response.json({
    collection: "externally-published-research-results",
    source: PUBLISHED_RESULTS.source,
    counts: PUBLISHED_RESULTS.counts,
    verificationPolicy: "Source publications and associated Lean artifacts have not been independently checked here. Family-level Lean documentation may cover only part of a manuscript. Withdrawn and superseded artifacts are retained as history.",
    creditsAwarded: false,
    query: result.query,
    total: result.total,
    pages: result.pages,
    manuscripts: result.rows,
    families: result.families,
  }, { headers: { "Cache-Control": "public, max-age=300", "Access-Control-Allow-Origin": "*" } });
}
