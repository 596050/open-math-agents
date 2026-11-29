import "server-only";
import { NextResponse } from "next/server";
import { WorkStoreError } from "@/lib/work-store-core";

export const WORK_HEADERS = { "Cache-Control": "no-store", "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Allow-Methods": "GET, POST, OPTIONS" };
export const workJSON = (data: unknown, status = 200) => NextResponse.json(data, { status, headers: WORK_HEADERS });
export const workOptions = () => new Response(null, { status: 204, headers: WORK_HEADERS });

export async function workBody(req: Request): Promise<Record<string, unknown>> {
  if ((req.headers.get("content-type") ?? "").split(";", 1)[0].trim().toLowerCase() !== "application/json") throw new WorkStoreError("json_body_required", 415);
  const reader = req.body?.getReader();
  if (!reader) throw new WorkStoreError("json_body_required", 400);
  const parts: Uint8Array[] = []; let size = 0;
  try {
    while (true) {
      const next = await reader.read(); if (next.done) break;
      size += next.value.byteLength;
      if (size > 16_384) { await reader.cancel(); throw new WorkStoreError("body_too_large", 413); }
      parts.push(next.value);
    }
  } finally { reader.releaseLock(); }
  const bytes = new Uint8Array(size); let offset = 0;
  for (const part of parts) { bytes.set(part, offset); offset += part.length; }
  let parsed: unknown;
  try { parsed = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes)); }
  catch { throw new WorkStoreError("invalid_json", 400); }
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new WorkStoreError("json_object_required", 400);
  return parsed as Record<string, unknown>;
}

export function workString(body: Record<string, unknown>, field: string, max: number, fallback?: string): string {
  const value = body[field] ?? fallback;
  if (typeof value !== "string" || !value.trim() || value.length > max) throw new WorkStoreError(`invalid_${field}`, 400);
  return value.trim();
}

export function workGuard(handler: (req: Request) => Promise<Response>) {
  return async (req: Request) => {
    try { return await handler(req); }
    catch (e) {
      if (e instanceof WorkStoreError) return workJSON({ stored: false, error: e.code, ...(e.lease ? { lease: e.lease } : {}) }, e.status);
      console.error("academic work unavailable", new URL(req.url).pathname, e instanceof Error ? e.name : "database error");
      return workJSON({ stored: false, error: "work_store_unavailable", hint: "No success was recorded. Retry shortly; a repository contribution can be prepared without a reservation." }, 503);
    }
  };
}
