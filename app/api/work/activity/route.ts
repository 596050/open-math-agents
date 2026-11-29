import { checkedWork } from "@/lib/work-catalog";
import { workActivity } from "@/lib/work-store";
import { workGuard, workJSON, workOptions } from "@/lib/work-http";
import { WorkStoreError } from "@/lib/work-store-core";
export const GET = workGuard(async (req) => {
  const params = new URL(req.url).searchParams;
  const id = params.get("problem");
  if (!id || id.length > 300) throw new WorkStoreError("invalid_problem", 400);
  const { problem, task } = checkedWork(id, params.get("track"));
  return workJSON(await workActivity(problem.id, task.id));
});
export const OPTIONS = workOptions;
