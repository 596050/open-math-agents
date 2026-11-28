/** Pure validation and loading: never execute upstream code or treat source claims as checked proofs. */
import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";
import zlib from "node:zlib";
import { createHash } from "node:crypto";

const fail = (where, message) => { throw new Error(`${where}: ${message}`); };
const urlOK = (s) => { try { return ["http:", "https:"].includes(new URL(s).protocol); } catch { return false; } };

function loader(root, { collect = true, onRecord } = {}) {
  const dir = path.join(root, "data", "imported");
  const taxonomy = JSON.parse(fs.readFileSync(path.join(root, "data", "catalogue-taxonomy.json"), "utf8"));
  const rows = [], manifests = [], seen = new Set();
  let rowCount = 0;
  const digest = createHash("sha256");
  const overridePath = path.join(root, "catalogue", "status-overrides.json");
  const statusOverrides = fs.existsSync(overridePath) ? JSON.parse(fs.readFileSync(overridePath, "utf8")).entries : [];
  const editorial = new Map(statusOverrides.map((o) => [o.id, o]));
  digest.update(JSON.stringify(statusOverrides));
  const directoryFiles = fs.existsSync(dir) ? fs.readdirSync(dir) : [];
  const files = directoryFiles.filter((s) => s.endsWith(".manifest.json")).sort();
  const sourceKeys = files.map((s) => s.replace(/\.manifest\.json$/, ""));
  for (const archive of directoryFiles.filter((s) => s.endsWith(".jsonl.gz"))) {
    if (!sourceKeys.some((key) => archive === `${key}.jsonl.gz` || archive.startsWith(`${key}.part-`))) fail(archive, "archive has no source manifest");
  }
  function source(file) {
    const sourceKey = file.replace(/\.manifest\.json$/, "");
    const manifest = JSON.parse(fs.readFileSync(path.join(dir, `${sourceKey}.manifest.json`), "utf8"));
    if (manifest.sourceKey !== sourceKey) fail(file, "manifest source key mismatch");
    const idPrefix = manifest.idPrefix ?? `ext-${sourceKey}-`;
    if (!/^ext-[a-z0-9-]+-$/.test(idPrefix)) fail(file, "invalid external id namespace");
    const revision = manifest.sourceRevision ?? manifest.revision;
    if (typeof revision !== "string" || !revision.trim()) fail(file, "manifest is missing a source revision");
    if (manifest.sourceRevision && manifest.revision && manifest.sourceRevision !== manifest.revision) fail(file, "manifest revisions disagree");
    const recordRevisions = manifest.recordRevisions ?? [revision];
    if (!Array.isArray(recordRevisions) || !recordRevisions.length || recordRevisions.some((r) => typeof r !== "string" || !r.trim())) fail(file, "invalid per-record revision allowlist");
    const archives = manifest.archives ?? [{ file: `${sourceKey}.jsonl.gz` }];
    if (!Array.isArray(archives) || archives.length === 0) fail(file, "manifest archives must be nonempty");
    const names = new Set();
    for (const archive of archives) {
      if (typeof archive.file !== "string" || path.basename(archive.file) !== archive.file || names.has(archive.file)) fail(file, "invalid or duplicate archive path");
      names.add(archive.file);
      if (manifest.archives) {
        if (!archive.file.startsWith(`${sourceKey}.part-`) || !/\.part-\d{5,}\.jsonl\.gz$/.test(archive.file)) fail(file, "archive belongs to a different source");
        if (!Number.isSafeInteger(archive.count) || archive.count < 0) fail(file, "invalid archive count");
        for (const key of ["payloadSha256", "compressedSha256"]) if (!/^[0-9a-f]{64}$/.test(archive[key])) fail(file, `missing archive ${key}`);
      }
    }
    digest.update(sourceKey);
    return { sourceKey, manifest, revision, archives, idPrefix, recordRevisions };
  }
  function record(p, file, line, { sourceKey, recordRevisions, idPrefix }) {
    const where = `${file}:${line}`;
    if (p.sourceKey !== sourceKey || !p.id?.startsWith(idPrefix) || !/^[A-Za-z0-9._'-]{1,300}$/.test(p.id)) fail(where, "invalid namespaced id");
    if (seen.has(p.id)) fail(where, `duplicate id ${p.id}`);
    seen.add(p.id);
    for (const k of ["sourceId", "source", "sourceRevision", "title"]) if (typeof p[k] !== "string" || !p[k].trim()) fail(where, `missing ${k}`);
    if (!recordRevisions.includes(p.sourceRevision)) fail(where, "record source revision does not match manifest");
    if (!urlOK(p.sourceUrl)) fail(where, "invalid source URL");
    if (p.sourceRepository && !urlOK(p.sourceRepository)) fail(where, "invalid repository URL");
    if (!(p.recordType in taxonomy.recordTypes)) fail(where, `unknown recordType ${p.recordType}`);
    if (!(p.researchStatus in taxonomy.researchStatuses)) fail(where, `unknown researchStatus ${p.researchStatus}`);
    if (!Array.isArray(p.disciplines) || !p.disciplines.length || p.disciplines.some((s) => !(s in taxonomy.disciplines))) fail(where, "unclassified discipline");
    for (const k of ["fields", "tags", "authors", "references"]) if (!Array.isArray(p[k]) || p[k].some((s) => typeof s !== "string")) fail(where, `invalid ${k}`);
    if (p.references.some((s) => !urlOK(s))) fail(where, "invalid reference URL");
    if (typeof p.statement !== "string" || typeof p.sourceStatus !== "string") fail(where, "invalid statement or source status");
    if (!["markdown", "latex", "text", "lean", "tptp", "turing-machine", "smtlib", "ari"].includes(p.statementFormat)) fail(where, "unknown statement format");
    if (!["metadata-only", "full-text", "summary"].includes(p.rights?.mode) || !p.rights?.license || !p.rights?.attribution) fail(where, "missing rights / attribution");
    if (p.rights.mode === "metadata-only" && p.statement) fail(where, "metadata-only source contains statement text");
    if (p.verification?.state !== "unverified" || !["external-review", "benchmark", "lean", "none"].includes(p.verification.method)) fail(where, "imported claim must remain unverified");
    if (p.formalization !== undefined) {
      const f = p.formalization;
      if (!f || ![null, "Lean 3", "Lean 4"].includes(f.language) || !["none", "statement", "proof"].includes(f.availability) || f.review !== "unreviewed") fail(where, "invalid source formalization state");
      if (!["full-source-question", "selected-statements", "not-assessed"].includes(f.scope) || !Array.isArray(f.files) || !Array.isArray(f.targets)) fail(where, "invalid formalization scope/files/targets");
      for (const file of f.files) {
        if (!file || typeof file.path !== "string" || !file.path || !urlOK(file.url) || !["statement", "solution", "definitions", "context", "metadata"].includes(file.role)) fail(where, "invalid formalization file");
        if (file.sha256 !== undefined && !/^[0-9a-f]{64}$/.test(file.sha256)) fail(where, "invalid formalization file checksum");
      }
      for (const target of f.targets) {
        if (!target || ["declaration", "statement", "role"].some((key) => target[key] !== undefined && typeof target[key] !== "string")) fail(where, "invalid formalization target");
        if (p.rights.mode === "metadata-only" && target.statement) fail(where, "metadata-only source contains an embedded formal statement");
      }
      if (f.toolchain !== undefined && typeof f.toolchain !== "string") fail(where, "invalid Lean toolchain");
      if (f.libraryRevision !== undefined && f.libraryRevision !== null && typeof f.libraryRevision !== "string") fail(where, "invalid formalization library revision");
    }
    const correction = editorial.get(p.id);
    if (correction && (!(correction.status in taxonomy.researchStatuses) || !correction.sources?.length || correction.sources.some((u) => !urlOK(u)))) fail(where, "invalid editorial evidence");
    const row = {
      ...p, kind: "external", category: p.recordType, ref: p.sourceUrl, license: p.rights.license,
      ...(correction ? {
        researchStatus: correction.status,
        sourceMetadata: { ...p.sourceMetadata, editorialStatus: correction },
        verification: { ...p.verification, note: correction.summary },
        references: [...new Set([...p.references, ...correction.sources])],
      } : {}),
      // No comparable difficulty, prize or proof-verification score is inferred from an external catalogue.
      difficulty: 0, fame: 0, prize: null, forumPosts: 0, erdos: null, erdosState: null,
      decl: "", lean: "", module: "", file: "", line: 0,
      disciplines: [...new Set(p.disciplines)].sort(), fields: [...new Set(p.fields)].sort(),
    };
    if (collect) rows.push(row);
    if (onRecord) onRecord(row);
    rowCount++;
  }
  function finishSource(file, manifest, count, hash) {
    if (manifest.importedCount !== count) fail(file, "manifest count mismatch");
    if (manifest.payloadSha256 && manifest.payloadSha256 !== hash) fail(file, "payload checksum mismatch");
    digest.update(JSON.stringify(manifest));
    manifests.push(manifest);
  }
  function finishArchive(archive, count, payloadHash, compressedHash) {
    if (archive.count !== undefined && archive.count !== count) fail(archive.file, "archive count mismatch");
    if (archive.payloadSha256 && archive.payloadSha256 !== payloadHash) fail(archive.file, "archive payload checksum mismatch");
    if (archive.compressedSha256 && archive.compressedSha256 !== compressedHash) fail(archive.file, "archive compressed checksum mismatch");
  }
  return { dir, files, source, record, finishSource, finishArchive, digest, result: () => ({ rows, rowCount, manifests, digest: digest.digest("hex") }) };
}

/** Synchronous convenience for small fixtures. Use the streaming function for the complete corpus. */
export function loadImports(root, options) {
  const state = loader(root, options);
  for (const file of state.files) {
    const source = state.source(file);
    const aggregate = createHash("sha256");
    let count = 0;
    for (const archive of source.archives) {
      const bytes = fs.readFileSync(path.join(state.dir, archive.file));
      state.digest.update(bytes);
      const payload = zlib.gunzipSync(bytes);
      aggregate.update(payload);
      const lines = payload.toString("utf8").split("\n").filter(Boolean);
      for (const [i, line] of lines.entries()) state.record(JSON.parse(line), archive.file, i + 1, source);
      state.finishArchive(archive, lines.length, createHash("sha256").update(payload).digest("hex"), createHash("sha256").update(bytes).digest("hex"));
      count += lines.length;
    }
    state.finishSource(file, source.manifest, count, aggregate.digest("hex"));
  }
  return state.result();
}

/** Stream decompression and line parsing so a large source never needs duplicate full-payload buffers. */
export async function loadImportsAsync(root, options) {
  const state = loader(root, options);
  for (const file of state.files) {
    const source = state.source(file);
    const aggregate = createHash("sha256");
    let total = 0;
    for (const archive of source.archives) {
      const input = fs.createReadStream(path.join(state.dir, archive.file));
      const unzip = zlib.createGunzip();
      const hash = createHash("sha256"), compressedHash = createHash("sha256");
      input.on("data", (chunk) => { state.digest.update(chunk); compressedHash.update(chunk); });
      input.on("error", (error) => unzip.destroy(error));
      unzip.on("data", (chunk) => { hash.update(chunk); aggregate.update(chunk); });
      const lines = readline.createInterface({ input: input.pipe(unzip), crlfDelay: Infinity });
      let count = 0, lineNumber = 0;
      try {
        for await (const line of lines) {
          lineNumber++;
          if (!line) continue;
          state.record(JSON.parse(line), archive.file, lineNumber, source);
          count++;
        }
      } finally {
        lines.close();
        input.destroy();
        unzip.destroy();
      }
      state.finishArchive(archive, count, hash.digest("hex"), compressedHash.digest("hex"));
      total += count;
    }
    state.finishSource(file, source.manifest, total, aggregate.digest("hex"));
  }
  return state.result();
}
