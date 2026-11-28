/** Source-reported publications are independent of the local Lean proof/credit ledger. */
export type PublicationStatus = "published_claim" | "withdrawn" | "superseded" | "uncatalogued_artifact";

export type PublishedFamily = {
  id: string;
  title: string;
  discipline: string;
  sourceUrl: string;
  summary: string;
  manuscriptIds: string[];
  leanEvidence: {
    documentationUrl: string | null;
    scope: string;
    statementUrls: string[];
    configurationUrls: string[];
  };
};

export type PublishedManuscript = {
  id: string;
  sourceId: string;
  title: string;
  familyIds: string[];
  disciplines: string[];
  active: boolean;
  sourceStatus: PublicationStatus;
  sourceUrl: string;
  readmeUrl: string | null;
  pdfUrls: string[];
  date: string | null;
  abstract: string;
  hasAssociatedLean: boolean;
  statusEvidence: { url: string; note: string }[];
  publicationHistory: { type: string; targetId: string; targetUrl: string }[];
  leanEvidence: {
    documentationUrls: string[];
    statementUrls: string[];
    configurationUrls: string[];
    association: "family-level" | "none";
    directlyNamedInCoverage: boolean;
    sourceCatalogueListed: boolean;
    formalizationCatalogueUrl: string | null;
  };
  verification: { state: "not-run"; certificate: null; checkedHere: false };
};

export type PublishedCatalogue = {
  schemaVersion: 1;
  source: {
    id: string;
    name: string;
    repositoryUrl: string;
    revision: string;
    commitDate: string;
    retrievedAt: string;
    catalogueUrl: string;
    license: string;
    licenseUrl: string;
    attribution: string;
    reviewStatus: string;
  };
  counts: {
    activeManuscripts: number;
    families: number;
    historicalArtifacts: number;
    activeManuscriptsWithAssociatedLean: number;
    familiesWithLeanDocumentation: number;
    locallyVerified: 0;
  };
  families: PublishedFamily[];
  manuscripts: PublishedManuscript[];
};

export type PublicationQuery = {
  q: string;
  discipline: string;
  evidence: "all" | "lean" | "manuscript";
  status: "active" | "all" | "withdrawn" | "superseded" | "uncatalogued_artifact";
  page: number;
  limit: number;
};

/** Reject non-finite/fractional pagination; query strings never change verification state. */
export function publicationQuery(params: URLSearchParams, defaultLimit = 25): PublicationQuery {
  const integer = (name: string, fallback: number, maximum: number) => {
    const raw = params.get(name);
    if (!raw || !/^\d+$/.test(raw)) return fallback;
    const n = Number(raw);
    return Number.isSafeInteger(n) && n > 0 ? Math.min(n, maximum) : fallback;
  };
  const evidence = params.get("evidence");
  const status = params.get("status");
  return {
    q: (params.get("q") ?? "").trim().slice(0, 256),
    discipline: (params.get("discipline") ?? "").trim().slice(0, 160),
    evidence: evidence === "lean" || evidence === "manuscript" ? evidence : "all",
    status: status === "all" || status === "withdrawn" || status === "superseded" || status === "uncatalogued_artifact" ? status : "active",
    page: integer("page", 1, 1_000_000),
    limit: integer("limit", defaultLimit, 100),
  };
}

export function searchPublications(catalogue: PublishedCatalogue, query: PublicationQuery) {
  const families = new Map(catalogue.families.map((f) => [f.id, f]));
  const needle = query.q.toLocaleLowerCase("en");
  const matches = catalogue.manuscripts.filter((p) => {
    if (query.status === "active" && !p.active) return false;
    if (query.status !== "active" && query.status !== "all" && p.sourceStatus !== query.status) return false;
    if (query.discipline && !p.disciplines.includes(query.discipline)) return false;
    if (query.evidence === "lean" && !p.hasAssociatedLean) return false;
    if (query.evidence === "manuscript" && p.hasAssociatedLean) return false;
    if (needle && ![p.title, p.sourceId, p.abstract, ...p.familyIds.flatMap((id) => {
      const f = families.get(id);
      return f ? [f.id, f.title] : [id];
    })].join(" ").toLocaleLowerCase("en").includes(needle)) return false;
    return true;
  });
  const pages = Math.max(1, Math.ceil(matches.length / query.limit));
  const page = Math.min(query.page, pages);
  const rows = matches.slice((page - 1) * query.limit, page * query.limit);
  const familyIds = new Set(rows.flatMap((r) => r.familyIds));
  return {
    query: { ...query, page }, total: matches.length, pages, rows,
    families: catalogue.families.filter((f) => familyIds.has(f.id)),
  };
}

export const PUBLICATION_STATUS_LABEL: Record<PublicationStatus, string> = {
  published_claim: "Published research claim",
  withdrawn: "Withdrawn by the source",
  superseded: "Superseded source artifact",
  uncatalogued_artifact: "Artifact outside the active catalogue",
};
