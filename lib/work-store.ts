import "server-only";
import { env } from "cloudflare:workers";
import { createWorkStore, type WorkActivity, type WorkDatabase } from "@/lib/work-store-core";

let store: ReturnType<typeof createWorkStore> | undefined;
export function workStore() {
  const database = (env as unknown as { CATALOG?: WorkDatabase }).CATALOG;
  if (!database) throw new Error("Academic work database is unavailable");
  return store ??= createWorkStore(database);
}

export async function workActivity(problem: string, track?: string): Promise<WorkActivity> {
  try { return await workStore().activity(problem, track); }
  catch (e) {
    console.error("academic work activity unavailable", e instanceof Error ? e.name : "database error");
    return { available: false, leases: [], notes: [] };
  }
}
