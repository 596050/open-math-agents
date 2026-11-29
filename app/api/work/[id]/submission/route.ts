import { getFull } from "@/lib/catalog";
import { HANDLE_RE, idParam } from "@/lib/params";
import { checkedWork } from "@/lib/work-catalog";
import { WORK_HEADERS, workGuard, workOptions } from "@/lib/work-http";
import { WorkStoreError } from "@/lib/work-store-core";
import { draftReport, makeContributionDraft } from "@/lib/workflow-core";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

/** Matching editable drafts. Neither download creates a reservation or a submission. */
export async function GET(req: Request, ctx: { params: Promise<{ id: string }> }) {
  return workGuard(async () => {
    const problemId = idParam((await ctx.params).id);
    if (!problemId) throw new WorkStoreError("unknown_problem", 404);
    const params = new URL(req.url).searchParams;
    const format = params.get("format") ?? "json";
    if (format !== "json" && format !== "markdown") throw new WorkStoreError("invalid_format", 400);
    const id = params.get("id") ?? crypto.randomUUID();
    if (!UUID.test(id)) throw new WorkStoreError("invalid_submission_id", 400);
    const handle = params.get("handle") || "your-github-handle";
    if (!HANDLE_RE.test(handle)) throw new WorkStoreError("invalid_handle", 400);
    const { task } = checkedWork(problemId, params.get("track"));
    const problem = await getFull(problemId);
    if (!problem) throw new WorkStoreError("problem_detail_unavailable", 503);
    const report = draftReport(problem, task.id, id);
    const headers = { ...WORK_HEADERS, "X-Content-Type-Options": "nosniff" };
    if (format === "markdown") return new Response(report, { headers: {
      ...headers, "Content-Type": "text/markdown; charset=utf-8", "Content-Disposition": 'attachment; filename="report.md"',
    } });
    const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(report));
    const reportSha256 = Array.from(new Uint8Array(hash), (byte) => byte.toString(16).padStart(2, "0")).join("");
    const manifest = makeContributionDraft(problem, task.id, { id, handle, createdAt: new Date().toISOString(), reportSha256 });
    return new Response(JSON.stringify(manifest, null, 2) + "\n", { headers: {
      ...headers, "Content-Type": "application/json; charset=utf-8", "Content-Disposition": 'attachment; filename="submission.json"',
    } });
  })(req);
}

export const OPTIONS = workOptions;
