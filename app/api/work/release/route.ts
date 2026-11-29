import { workStore } from "@/lib/work-store";
import { workBody, workGuard, workJSON, workOptions, workString } from "@/lib/work-http";
export const POST = workGuard(async (req) => {
  const body = await workBody(req);
  return workJSON(await workStore().release(workString(body, "token", 64), workString(body, "reason", 30)));
});
export const OPTIONS = workOptions;
