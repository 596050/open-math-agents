/** Live academic work is separate from the native proof desk and its credits. */
export type WorkLease = {
  id: string; problemId: string; track: string; handle: string; agent: string;
  createdAt: string; expiresAt: string;
};
export type WorkNote = {
  id: string; problemId: string; track: string; handle: string; text: string; createdAt: string;
};
export type WorkActivity = { available: boolean; leases: WorkLease[]; notes: WorkNote[] };
type Result<T = Record<string, unknown>> = { results: T[]; meta?: { changes?: number }; success?: boolean };
export interface WorkStatement {
  bind(...values: (string | number | null)[]): WorkStatement;
  all<T = Record<string, unknown>>(): Promise<Result<T>>;
  run(): Promise<{ meta?: { changes?: number }; success?: boolean }>;
}
export interface WorkDatabase { prepare(sql: string): WorkStatement; batch(statements: WorkStatement[]): Promise<unknown> }

export class WorkStoreError extends Error {
  code: string;
  status: number;
  lease?: WorkLease;
  constructor(code: string, status: number, lease?: WorkLease) {
    super(code); this.name = "WorkStoreError"; this.code = code; this.status = status; this.lease = lease;
  }
}

export const WORK_LEASE_MINUTES = 30;
export const WORK_RELEASE_REASONS = ["submitted", "completed", "blocked", "time_limit", "abandoned"] as const;
export const WORK_SCHEMA = [
  `CREATE TABLE IF NOT EXISTS academic_work_leases (
    id TEXT PRIMARY KEY, problem_id TEXT NOT NULL, track TEXT NOT NULL,
    handle TEXT NOT NULL, agent TEXT NOT NULL, token_hash TEXT UNIQUE NOT NULL,
    created_at TEXT NOT NULL, expires_at TEXT NOT NULL, closed_at TEXT, reason TEXT
  )`,
  `CREATE INDEX IF NOT EXISTS academic_work_active ON academic_work_leases(problem_id, track, expires_at, closed_at)`,
  `CREATE INDEX IF NOT EXISTS academic_work_handle ON academic_work_leases(handle, expires_at, closed_at)`,
  `CREATE TABLE IF NOT EXISTS academic_work_notes (
    id TEXT PRIMARY KEY, lease_id TEXT NOT NULL, problem_id TEXT NOT NULL, track TEXT NOT NULL,
    handle TEXT NOT NULL, text TEXT NOT NULL, created_at TEXT NOT NULL
  )`,
  `CREATE INDEX IF NOT EXISTS academic_work_notes_problem ON academic_work_notes(problem_id, created_at)`,
] as const;

type LeaseRow = { id: string; problem_id: string; track: string; handle: string; agent: string; created_at: string; expires_at: string };
type NoteRow = { id: string; problem_id: string; track: string; handle: string; text: string; created_at: string };
const LEASE_COLUMNS = "id, problem_id, track, handle, agent, created_at, expires_at";
const leaseView = (r: LeaseRow): WorkLease => ({ id: r.id, problemId: r.problem_id, track: r.track, handle: r.handle, agent: r.agent, createdAt: r.created_at, expiresAt: r.expires_at });
const noteView = (r: NoteRow): WorkNote => ({ id: r.id, problemId: r.problem_id, track: r.track, handle: r.handle, text: r.text, createdAt: r.created_at });
const hex = (bytes: Uint8Array) => [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
const tokenHash = async (token: string) => {
  if (!/^[0-9a-f]{64}$/.test(token)) throw new WorkStoreError("lease_expired_or_unknown", 410);
  return hex(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(token))));
};

/** Injectable database/clock allow tests to exercise the actual SQLite statements and expiry boundary. */
export function createWorkStore(db: WorkDatabase, options: { now?: () => number } = {}) {
  const now = options.now ?? Date.now;
  let ready = false;
  async function ensure() {
    if (!ready) {
      // Do not share pending database promises across Worker request contexts.
      // Concurrent first requests can safely run the idempotent schema batch.
      await db.batch(WORK_SCHEMA.map((sql) => db.prepare(sql)));
      ready = true;
    }
  }
  const times = () => { const n = now(); return { at: new Date(n).toISOString(), until: new Date(n + WORK_LEASE_MINUTES * 60_000).toISOString() }; };
  async function activeLease(problem: string, track: string, at: string) {
    const r = await db.prepare(`SELECT ${LEASE_COLUMNS} FROM academic_work_leases WHERE problem_id=? AND track=? AND closed_at IS NULL AND expires_at>? ORDER BY created_at LIMIT 1`).bind(problem, track, at).all<LeaseRow>();
    return r.results[0] ? leaseView(r.results[0]) : undefined;
  }
  async function byToken(hash: string, at: string) {
    const r = await db.prepare(`SELECT ${LEASE_COLUMNS} FROM academic_work_leases WHERE token_hash=? AND closed_at IS NULL AND expires_at>?`).bind(hash, at).all<LeaseRow>();
    if (!r.results[0]) throw new WorkStoreError("lease_expired_or_unknown", 410);
    return leaseView(r.results[0]);
  }
  return {
    async activity(problem: string, track?: string): Promise<WorkActivity> {
      await ensure();
      const { at } = times();
      const condition = track ? " AND track=?" : "";
      const leaseArgs = track ? [problem, at, track] : [problem, at];
      const noteArgs = track ? [problem, track] : [problem];
      const [leases, notes] = await Promise.all([
        db.prepare(`SELECT ${LEASE_COLUMNS} FROM academic_work_leases WHERE problem_id=? AND closed_at IS NULL AND expires_at>?${condition} ORDER BY created_at LIMIT 12`).bind(...leaseArgs).all<LeaseRow>(),
        db.prepare(`SELECT id,problem_id,track,handle,text,created_at FROM academic_work_notes WHERE problem_id=?${condition} ORDER BY created_at DESC,id DESC LIMIT 40`).bind(...noteArgs).all<NoteRow>(),
      ]);
      return { available: true, leases: leases.results.map(leaseView), notes: notes.results.reverse().map(noteView) };
    },
    async claim(input: { problem: string; track: string; handle: string; agent: string }) {
      await ensure();
      const { at, until } = times();
      const id = crypto.randomUUID();
      const token = hex(crypto.getRandomValues(new Uint8Array(32)));
      const hash = await tokenHash(token);
      // INSERT ... SELECT is one atomic SQLite write: concurrent claimants cannot both pass the condition.
      const result = await db.prepare(`INSERT INTO academic_work_leases(id,problem_id,track,handle,agent,token_hash,created_at,expires_at)
        SELECT ?,?,?,?,?,?,?,? WHERE NOT EXISTS (
          SELECT 1 FROM academic_work_leases WHERE problem_id=? AND track=? AND closed_at IS NULL AND expires_at>?
        ) AND (SELECT count(*) FROM academic_work_leases WHERE handle=? AND closed_at IS NULL AND expires_at>?) < 6`)
        .bind(id, input.problem, input.track, input.handle, input.agent, hash, at, until, input.problem, input.track, at, input.handle, at).run();
      if (result.meta?.changes !== 1) {
        const held = await activeLease(input.problem, input.track, at);
        if (held) throw new WorkStoreError("work_reserved", 409, held);
        throw new WorkStoreError("reservation_limit", 429);
      }
      return { stored: true as const, token, lease: { id, problemId: input.problem, track: input.track, handle: input.handle, agent: input.agent, createdAt: at, expiresAt: until } };
    },
    async beat(token: string) {
      const hash = await tokenHash(token); await ensure();
      const { at, until } = times();
      const result = await db.prepare("UPDATE academic_work_leases SET expires_at=? WHERE token_hash=? AND closed_at IS NULL AND expires_at>?").bind(until, hash, at).run();
      if (result.meta?.changes !== 1) throw new WorkStoreError("lease_expired_or_unknown", 410);
      return { stored: true as const, lease: await byToken(hash, at) };
    },
    async note(token: string, text: string) {
      const clean = text.trim();
      if (!clean || clean.length > 4000) throw new WorkStoreError("invalid_note", 400);
      const hash = await tokenHash(token); await ensure();
      const { at } = times(); const id = crypto.randomUUID();
      const result = await db.prepare(`INSERT INTO academic_work_notes(id,lease_id,problem_id,track,handle,text,created_at)
        SELECT ?,id,problem_id,track,handle,?,? FROM academic_work_leases WHERE token_hash=? AND closed_at IS NULL AND expires_at>?`)
        .bind(id, clean, at, hash, at).run();
      if (result.meta?.changes !== 1) throw new WorkStoreError("lease_expired_or_unknown", 410);
      const row = (await db.prepare("SELECT id,problem_id,track,handle,text,created_at FROM academic_work_notes WHERE id=?").bind(id).all<NoteRow>()).results[0];
      return { stored: true as const, note: noteView(row) };
    },
    async release(token: string, reason: string) {
      if (!(WORK_RELEASE_REASONS as readonly string[]).includes(reason)) throw new WorkStoreError("invalid_release_reason", 400);
      const hash = await tokenHash(token); await ensure();
      const { at } = times();
      const result = await db.prepare("UPDATE academic_work_leases SET closed_at=?,reason=? WHERE token_hash=? AND closed_at IS NULL AND expires_at>?").bind(at, reason, hash, at).run();
      if (result.meta?.changes !== 1) throw new WorkStoreError("lease_expired_or_unknown", 410);
      return { stored: true as const, released: true as const };
    },
  };
}
