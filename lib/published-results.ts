import "server-only";
import catalogue from "@/data/published/openai-math.json";
import type { PublishedCatalogue } from "@/lib/published-results-core";

export const PUBLISHED_RESULTS = catalogue as unknown as PublishedCatalogue;
export const PUBLISHED_DISCIPLINES = [...new Set(PUBLISHED_RESULTS.manuscripts.flatMap((p) => p.disciplines))].sort();
