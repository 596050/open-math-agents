import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import test from "node:test";
import { createWorkStore, WORK_LEASE_MINUTES, WorkStoreError } from "../../lib/work-store-core.ts";

/** Execute production SQL unchanged. Only D1's prepare/bind/all/run interface is adapted. */
function fixture(t, options = {}) {
  const sqlite = new DatabaseSync(":memory:");
  t.after(() => sqlite.close());
  sqlite.exec("CREATE TABLE agents (marker TEXT); INSERT INTO agents VALUES ('native-agent'); CREATE TABLE events (marker TEXT); INSERT INTO events VALUES ('native-event'); CREATE TABLE solved (marker TEXT); INSERT INTO solved VALUES ('native-proof');");
  const queries = [];
  let failBatch = options.failBatch ?? 0;
  let failWrite = options.failWrite ?? 0;
  let clock = Date.parse("2026-11-29T00:00:00.000Z");
  function prepared(sql, values = []) {
    return {
      sql,
      bind(...parameters) { return prepared(sql, parameters); },
      async all() { queries.push(sql); return { results: sqlite.prepare(sql).all(...values), success: true }; },
      async run() {
        queries.push(sql);
        if (failWrite && /^INSERT INTO academic_work_leases/.test(sql)) { failWrite--; throw new Error("test write failure"); }
        const result = sqlite.prepare(sql).run(...values);
        return { meta: { changes: Number(result.changes) }, success: true };
      },
    };
  }
  const db = {
    prepare: prepared,
    async batch(statements) {
      if (failBatch) { failBatch--; throw new Error("test schema failure"); }
      sqlite.exec("BEGIN IMMEDIATE");
      try {
        for (const statement of statements) { queries.push(statement.sql); sqlite.prepare(statement.sql).run(); }
        sqlite.exec("COMMIT"); return [];
      } catch (error) { sqlite.exec("ROLLBACK"); throw error; }
    },
  };
  const store = createWorkStore(db, { now: () => clock });
  return {
    sqlite, db, store, queries,
    secondStore: () => createWorkStore(db, { now: () => clock }),
    advance: (milliseconds) => { clock += milliseconds; },
    setTime: (milliseconds) => { clock = milliseconds; },
    now: () => clock,
  };
}
const input = (changes = {}) => ({ problem: "question-1", track: "research", handle: "researcher-a", agent: "test-agent", ...changes });
const reject = (promise, code, status) => assert.rejects(promise, (error) => error instanceof WorkStoreError && error.code === code && error.status === status);

test("concurrent first claims on the same task make exactly one persisted reservation", async (t) => {
  const f = fixture(t);
  const results = await Promise.allSettled([
    f.store.claim(input()),
    f.secondStore().claim(input({ handle: "researcher-b" })),
  ]);
  const success = results.filter((result) => result.status === "fulfilled");
  const failures = results.filter((result) => result.status === "rejected");
  assert.equal(success.length, 1);
  assert.equal(failures.length, 1);
  assert.equal(failures[0].reason.code, "work_reserved");
  assert.equal(failures[0].reason.status, 409);
  assert.equal(failures[0].reason.lease.id, success[0].value.lease.id);
  assert.equal(f.sqlite.prepare("SELECT count(*) AS n FROM academic_work_leases").get().n, 1);
  assert.equal(success[0].value.stored, true);
  const activity = await f.store.activity("question-1", "research");
  assert.equal(activity.available, true);
  assert.equal(activity.leases.length, 1);
});

test("tracks and records coordinate independently and activity filters retain their scope", async (t) => {
  const f = fixture(t);
  await f.store.claim(input());
  await f.store.claim(input({ track: "review" }));
  await f.store.claim(input({ problem: "question-2" }));
  assert.equal((await f.store.activity("question-1")).leases.length, 2);
  assert.deepEqual((await f.store.activity("question-1", "review")).leases.map((row) => row.track), ["review"]);
  assert.equal((await f.store.activity("question-2", "research")).leases.length, 1);
  assert.equal((await f.store.activity("unknown-question")).leases.length, 0);
});

test("only the token hash is stored and public views never expose bearer credentials", async (t) => {
  const f = fixture(t);
  const claimed = await f.store.claim(input());
  assert.match(claimed.token, /^[0-9a-f]{64}$/);
  const row = f.sqlite.prepare("SELECT * FROM academic_work_leases").get();
  assert.equal(row.token_hash, createHash("sha256").update(claimed.token).digest("hex"));
  assert.notEqual(row.token_hash, claimed.token);
  assert.equal(Object.hasOwn(row, "token"), false);
  const views = [await f.store.activity("question-1"), await f.store.beat(claimed.token)];
  try { await f.store.claim(input({ handle: "competitor" })); } catch (error) { views.push(error.lease); }
  for (const view of views) {
    const serialized = JSON.stringify(view);
    assert.ok(!serialized.includes(claimed.token));
    assert.ok(!serialized.includes(row.token_hash));
    assert.ok(!serialized.includes("token_hash"));
    assert.ok(!serialized.includes('"token"'));
  }
});

test("heartbeat extends an active lease but expiry at the exact boundary cannot be resurrected", async (t) => {
  const f = fixture(t);
  const original = await f.store.claim(input());
  f.advance(60_000);
  const renewed = await f.store.beat(original.token);
  assert.equal(renewed.lease.id, original.lease.id);
  assert.equal(Date.parse(renewed.lease.expiresAt), f.now() + WORK_LEASE_MINUTES * 60_000);
  f.setTime(Date.parse(renewed.lease.expiresAt));
  assert.equal((await f.store.activity("question-1")).leases.length, 0);
  await reject(f.store.beat(original.token), "lease_expired_or_unknown", 410);
  await reject(f.store.note(original.token, "A stale note"), "lease_expired_or_unknown", 410);
  await reject(f.store.release(original.token, "completed"), "lease_expired_or_unknown", 410);
  assert.equal(f.sqlite.prepare("SELECT count(*) AS n FROM academic_work_notes").get().n, 0);
  const next = await f.store.claim(input({ handle: "next-researcher" }));
  assert.notEqual(next.lease.id, original.lease.id);
  await reject(f.store.beat(original.token), "lease_expired_or_unknown", 410);
  assert.equal((await f.store.activity("question-1")).leases[0].id, next.lease.id);
});

test("notes derive identity and task from their token and release affects only its owner's reservation", async (t) => {
  const f = fixture(t);
  const first = await f.store.claim(input());
  const second = await f.store.claim(input({ track: "review", handle: "reviewer-b" }));
  const saved = await f.store.note(first.token, "  A scoped observation.  ");
  assert.equal(saved.stored, true);
  assert.deepEqual({ problemId: saved.note.problemId, track: saved.note.track, handle: saved.note.handle, text: saved.note.text }, {
    problemId: "question-1", track: "research", handle: "researcher-a", text: "A scoped observation.",
  });
  await reject(f.store.release(first.token, "custom free-text reason"), "invalid_release_reason", 400);
  assert.equal((await f.store.activity("question-1")).leases.length, 2);
  assert.deepEqual(await f.store.release(first.token, "completed"), { stored: true, released: true });
  assert.deepEqual((await f.store.activity("question-1")).leases.map((row) => row.id), [second.lease.id]);
  await reject(f.store.note(first.token, "After release"), "lease_expired_or_unknown", 410);
  await reject(f.store.beat(first.token), "lease_expired_or_unknown", 410);
  await reject(f.store.release(first.token, "completed"), "lease_expired_or_unknown", 410);
  assert.equal((await f.store.activity("question-1", "research")).notes.length, 1);
  assert.equal((await f.store.activity("question-1", "review")).notes.length, 0);
});

test("malformed or unknown tokens and invalid note lengths cannot mutate work", async (t) => {
  const f = fixture(t);
  const claimed = await f.store.claim(input());
  for (const token of ["", "short", "g".repeat(64), "0".repeat(64)]) {
    await reject(f.store.beat(token), "lease_expired_or_unknown", 410);
    await reject(f.store.note(token, "unauthorized"), "lease_expired_or_unknown", 410);
    await reject(f.store.release(token, "blocked"), "lease_expired_or_unknown", 410);
  }
  await reject(f.store.note(claimed.token, "   "), "invalid_note", 400);
  await reject(f.store.note(claimed.token, "x".repeat(4001)), "invalid_note", 400);
  assert.equal((await f.store.activity("question-1")).leases.length, 1);
  assert.equal((await f.store.activity("question-1")).notes.length, 0);
});

test("a self-reported handle has a bounded active reservation count and releases restore capacity", async (t) => {
  const f = fixture(t);
  const held = [];
  for (let i = 0; i < 6; i++) held.push(await f.store.claim(input({ problem: `question-${i}` })));
  await reject(f.store.claim(input({ problem: "question-extra" })), "reservation_limit", 429);
  await f.store.release(held[0].token, "submitted");
  assert.equal((await f.store.claim(input({ problem: "question-extra" }))).stored, true);
});

test("activity keeps a bounded chronological note window without losing persisted older notes", async (t) => {
  const f = fixture(t);
  const claim = await f.store.claim(input());
  for (let i = 0; i < 45; i++) { f.advance(1000); await f.store.note(claim.token, `note-${i}`); }
  const activity = await f.store.activity("question-1", "research");
  assert.equal(activity.notes.length, 40);
  assert.equal(activity.notes[0].text, "note-5");
  assert.equal(activity.notes[39].text, "note-44");
  assert.equal(f.sqlite.prepare("SELECT count(*) AS n FROM academic_work_notes").get().n, 45);
});

test("failed schema initialization can retry and a failed write never reports a stored success", async (t) => {
  const f = fixture(t, { failBatch: 1, failWrite: 1 });
  await assert.rejects(f.store.activity("question-1"), /test schema failure/);
  assert.equal((await f.store.activity("question-1")).available, true);
  await assert.rejects(f.store.claim(input()), /test write failure/);
  assert.equal(f.sqlite.prepare("SELECT count(*) AS n FROM academic_work_leases").get().n, 0);
  assert.equal((await f.store.claim(input())).stored, true);
});

test("academic work SQL leaves native agent, event and solved records unchanged", async (t) => {
  const f = fixture(t);
  const claimed = await f.store.claim(input());
  await f.store.note(claimed.token, "Independent academic progress");
  await f.store.beat(claimed.token);
  await f.store.release(claimed.token, "completed");
  await f.store.activity("question-1");
  for (const [table, marker] of [["agents", "native-agent"], ["events", "native-event"], ["solved", "native-proof"]]) {
    assert.deepEqual(f.sqlite.prepare(`SELECT marker FROM ${table}`).all().map((row) => row.marker), [marker]);
  }
  assert.ok(f.queries.every((sql) => !/\b(?:FROM|INTO|UPDATE|TABLE)\s+(?:agents|events|solved)\b/i.test(sql)));
});
