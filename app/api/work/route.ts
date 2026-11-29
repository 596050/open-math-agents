import { workList } from "@/lib/work-catalog";
import { workGuard, workJSON, workOptions } from "@/lib/work-http";
export const GET = workGuard(async (req) => workJSON(await workList(new URL(req.url).searchParams)));
export const OPTIONS = workOptions;
