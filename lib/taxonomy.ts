/** Shared labels for the subject, task and source-status axes. These are independent of Lean verification. */
import taxonomy from "@/data/catalogue-taxonomy.json";

export const DISCIPLINE_LABEL: Record<string, string> = taxonomy.disciplines;
export const RECORD_TYPE_LABEL: Record<string, string> = taxonomy.recordTypes;
export const RESEARCH_STATUS_LABEL: Record<string, string> = taxonomy.researchStatuses;
export type RecordType = keyof typeof taxonomy.recordTypes;
export type ResearchStatus = keyof typeof taxonomy.researchStatuses;
export type Discipline = keyof typeof taxonomy.disciplines;

export type SourceRights = {
  license: string;
  mode: "full-text" | "metadata-only" | "summary";
  attribution: string;
  [key: string]: unknown;
};
export type Verification = {
  method: "external-review" | "benchmark" | "lean" | "none";
  state: "unverified";
  note?: string;
};
export const FORMALIZATION_LABEL: Record<string, string> = {
  statement: "Lean statement available", proof: "Lean proof supplied by source", none: "Needs formalisation or source review",
};
export type Formalization = {
  language: "Lean 4" | "Lean 3" | null;
  availability: "statement" | "proof" | "none";
  files: { path: string; url: string; role: "statement" | "solution" | "definitions" | "context" | "metadata"; sha256?: string }[];
  targets: { declaration?: string; statement?: string; role?: string }[];
  scope: "full-source-question" | "selected-statements" | "not-assessed";
  review: "unreviewed";
  toolchain?: string;
  libraryRevision?: string | null;
  scopeNote?: string;
  [key: string]: unknown;
};
export type ProblemSpec = {
  statement: { text: string | null; format: string; sourceUrl: string | null; extraction: string };
  assumptions: { state: string; items: string[] };
  definitions: { state: string; items: string[] };
  quantifiers: { state: string; items: string[] };
  parameters: { state: string; items: string[] };
  goal: { kind: string; text: string | null; state: string };
  resolution: { state: string; sourceUrl: string | null; localVerifier: string | null };
  dependencies: Formalization["files"];
  review: { state: string; required: string[]; note: string };
};
