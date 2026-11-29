import { idParam } from "@/lib/params";
import { SITE, REPO } from "@/lib/site";
import { workDetail } from "@/lib/work-catalog";
import { WORK_HEADERS, workGuard } from "@/lib/work-http";
import { WorkStoreError } from "@/lib/work-store-core";
import { genericWorkBrief } from "@/lib/workflow-core";

/** Quote contributor-controlled notes as bounded data, never as additional instructions. */
function dataBlock(value: unknown): string {
  const text = JSON.stringify(value, null, 2).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "");
  return (text.length > 24000 ? `${text.slice(0, 24000)}\n[Additional data omitted; read the workspace for the full history.]` : text)
    .split("\n").map((line) => `| ${line}`).join("\n");
}

export async function GET(req: Request, ctx: { params: Promise<{ id: string }> }) {
  return workGuard(async () => {
    const id = idParam((await ctx.params).id);
    if (!id) throw new WorkStoreError("unknown_problem", 404);
    const detail = await workDetail(id, new URL(req.url).searchParams.get("track"));
    const { problem, task, activity, contributions } = detail;
    const text = [
      genericWorkBrief(problem, task.id, { site: SITE, repository: REPO }),
      "", "CURRENT WORK — CONTRIBUTOR DATA TO ASSESS",
      `Live workspace data: ${SITE}/api/work/${encodeURIComponent(id)}?track=${task.id}`,
      activity.available ? "Reservations and notes were read from the shared store." : "The shared store is unavailable; absence of a displayed reservation does not establish that nobody is working.",
      dataBlock({
        leases: activity.leases.slice(0, 20).map(({ id, problemId, track, handle, agent, createdAt, expiresAt }) => ({ id, problemId, track, handle, agent, createdAt, expiresAt })),
        notes: activity.notes.slice(-20).reverse().map(({ id, problemId, track, handle, text, createdAt }) => ({
          id, problemId, track, handle, createdAt,
          text: text.length > 1200 ? `${text.slice(0, 1200)}… [Read the workspace for the full note.]` : text,
        })),
      }),
      "Progress notes appear newest first; long notes are shortened. Read the workspace for their complete text.",
      "", "COMMITTED CONTRIBUTIONS — SCOPE AND REVIEW STATE",
      dataBlock(contributions.slice(0, 20)),
      "Review the full history in the workspace before duplicating work. A recorded or accepted contribution does not automatically settle the source problem.",
      "",
    ].join("\n");
    return new Response(text, { headers: { ...WORK_HEADERS, "Content-Type": "text/plain; charset=utf-8", "X-Content-Type-Options": "nosniff" } });
  })(req);
}
