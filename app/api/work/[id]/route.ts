import { idParam } from "@/lib/params";
import { workDetail } from "@/lib/work-catalog";
import { workGuard, workJSON, workOptions } from "@/lib/work-http";
import { WorkStoreError } from "@/lib/work-store-core";
export async function GET(req: Request, ctx: { params: Promise<{ id: string }> }) {
  return workGuard(async () => {
    const id = idParam((await ctx.params).id);
    if (!id) throw new WorkStoreError("unknown_problem", 404);
    return workJSON(await workDetail(id, new URL(req.url).searchParams.get("track")));
  })(req);
}
export const OPTIONS = workOptions;
