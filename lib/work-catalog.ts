import "server-only";
import { WORK_DISCIPLINES, getWorkFull, getWorkProblem, ProblemDetailUnavailable, search, type Query } from "@/lib/catalog";
import { DISCIPLINE_LABEL, RECORD_TYPE_LABEL, RESEARCH_STATUS_LABEL } from "@/lib/taxonomy";
import { isWorkTrack, taskFor, workProfile, TRACK_LABEL, type WorkContributionIndex } from "@/lib/workflow-core";
import { workActivity } from "@/lib/work-store";
import { WorkStoreError } from "@/lib/work-store-core";
import { REPO_URL } from "@/lib/site";
import rawContributions from "@/data/gen/work-contributions.json";

const index = rawContributions as unknown as WorkContributionIndex;
export function contributionsFor(problem: string) { return index.submissions.filter((entry) => entry.problemId === problem); }

function numberParam(value: string | null, fallback: number, min: number, max: number) {
  if (value === null || value === "") return fallback;
  const n = Number(value);
  if (!Number.isInteger(n) || n < min || n > max) throw new WorkStoreError("invalid_pagination", 400);
  return n;
}
export function workQuery(params: URLSearchParams): Query {
  const pick = (key: string, max = 200) => {
    const s = params.get(key)?.trim();
    if (s && s.length > max) throw new WorkStoreError(`invalid_${key}`, 400);
    return s && s !== "all" ? s : undefined;
  };
  const track = pick("track", 40);
  if (track && !isWorkTrack(track)) throw new WorkStoreError("invalid_track", 400);
  const sort = pick("sort", 20);
  if (sort && !["relevance", "famous", "hardest", "easiest", "prize"].includes(sort)) throw new WorkStoreError("invalid_sort", 400);
  return {
    scope: "all",
    q: pick("q"), discipline: pick("discipline", 80), source: pick("source"),
    recordType: pick("recordType", 60), researchStatus: pick("researchStatus", 60),
    formalization: pick("formalization", 30), workTrack: track,
    sort: sort as Query["sort"],
    limit: numberParam(params.get("limit"), 30, 1, 100), offset: numberParam(params.get("offset"), 0, 0, 1_000_000),
  };
}

export async function workList(params: URLSearchParams) {
  const query = workQuery(params);
  const result = await search(query);
  return {
    schemaVersion: "1.0.0", total: result.total, limit: query.limit, offset: query.offset,
    facets: {
      tracks: TRACK_LABEL,
      disciplines: WORK_DISCIPLINES.map((id) => ({ id, label: DISCIPLINE_LABEL[id] ?? id })),
      recordTypes: Object.fromEntries(Object.entries(RECORD_TYPE_LABEL).filter(([id]) => id !== "benchmark")),
      researchStatuses: RESEARCH_STATUS_LABEL,
    },
    items: result.items.map((problem) => {
      const profile = workProfile(problem); const track = query.workTrack ?? profile.defaultTrack;
      return { problem, profile, url: `/work/${encodeURIComponent(problem.id)}?track=${track}`, briefUrl: `/work/${encodeURIComponent(problem.id)}/agent.txt?track=${track}` };
    }),
  };
}

export function checkedWork(problemId: string, requestedTrack?: string | null) {
  const problem = getWorkProblem(problemId);
  if (!problem) throw new WorkStoreError("unknown_problem", 404);
  const task = taskFor(problem, requestedTrack);
  if (!task) throw new WorkStoreError("unsupported_track", 400);
  return { problem, task };
}

/** Strict source reads are shared by details, briefs and paired draft downloads. */
export async function workSource(problemId: string) {
  try {
    const problem = await getWorkFull(problemId);
    if (!problem) throw new WorkStoreError("unknown_problem", 404);
    return problem;
  } catch (error) {
    if (error instanceof ProblemDetailUnavailable) throw new WorkStoreError("problem_detail_unavailable", 503);
    throw error;
  }
}

export async function workDetail(problemId: string, requestedTrack?: string | null) {
  const { task } = checkedWork(problemId, requestedTrack);
  const problem = await workSource(problemId);
  const profile = workProfile(problem);
  const contributionId = crypto.randomUUID();
  const query = new URLSearchParams({ track: task.id, id: contributionId });
  const base = `/api/work/${encodeURIComponent(problem.id)}/submission?${query}`;
  return {
    schemaVersion: "1.0.0", problem, profile, task,
    activity: await workActivity(problem.id, task.id), contributions: contributionsFor(problem.id),
    links: {
      brief: `/work/${encodeURIComponent(problem.id)}/agent.txt?track=${task.id}`,
      submissionTemplate: `${base}&format=json`, reportTemplate: `${base}&format=markdown`,
      repository: REPO_URL, native: profile.native.url,
    },
  };
}
