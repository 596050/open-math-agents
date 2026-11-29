import { workStore } from "@/lib/work-store";
import { workBody, workGuard, workJSON, workOptions, workString } from "@/lib/work-http";
export const POST = workGuard(async (req) => workJSON(await workStore().beat(workString(await workBody(req), "token", 64))));
export const OPTIONS = workOptions;
