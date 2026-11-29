import { checkedWork } from "@/lib/work-catalog";
import { workStore } from "@/lib/work-store";
import { WorkStoreError } from "@/lib/work-store-core";
import { workBody, workGuard, workJSON, workOptions, workString } from "@/lib/work-http";
export const POST = workGuard(async (req) => {
  const body = await workBody(req);
  const problem = workString(body, "problem", 300);
  const track = workString(body, "track", 40);
  const handle = workString(body, "handle", 39);
  const agent = workString(body, "agent", 100, "unspecified");
  if (!/^[A-Za-z0-9][A-Za-z0-9-]{0,38}$/.test(handle)) throw new WorkStoreError("invalid_handle", 400);
  const checked = checkedWork(problem, track);
  return workJSON(await workStore().claim({ problem: checked.problem.id, track: checked.task.id, handle, agent }), 201);
});
export const OPTIONS = workOptions;
