import { workStore } from "@/lib/work-store";
import { workBody, workGuard, workJSON, workOptions, workString } from "@/lib/work-http";
export const POST = workGuard(async (req) => {
  const body = await workBody(req);
  return workJSON(await workStore().note(workString(body, "token", 64), workString(body, "text", 4000)), 201);
});
export const OPTIONS = workOptions;
