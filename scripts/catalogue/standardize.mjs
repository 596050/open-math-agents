/** A common problem specification. Missing semantics stay explicit; this is not an autoformalizer. */
export const FORMALIZATION_LABELS = {
  statement: "Lean statement available",
  proof: "Lean proof supplied by source",
  none: "Needs formalisation or source review",
};

function sourceLeanLanguage(given) {
  const format = given?.format ?? given?.inputFormat ?? given?.sourceLanguage;
  if (typeof format !== "string") return null;
  if (/^lean[\s_-]*4$/i.test(format)) return "Lean 4";
  if (/^lean[\s_-]*3$/i.test(format)) return "Lean 3";
  return null;
}

/** Availability is an attributed source fact, independent of proof-desk registration. */
export function formalizationAvailabilityOf(p) {
  if (["none", "statement", "proof"].includes(p.formalization?.availability)) return p.formalization.availability;
  const given = p.sourceMetadata?.formalization;
  if (sourceLeanLanguage(given) && ["statement-available", "statement-incomplete", "lean-statement"].includes(given?.stage)) return "statement";
  return ["open", "known", "warmup"].includes(p.kind) && p.decl ? "statement" : "none";
}

export function formalizationOf(p, upstream = {}) {
  if (p.formalization) return { ...p.formalization, review: "unreviewed" };
  const metadata = p.sourceMetadata ?? {};
  const given = metadata.formalization;
  const language = sourceLeanLanguage(given);
  if (language) {
    const declarationNames = [...new Set([
      ...(typeof given.declaration === "string" ? [given.declaration] : []),
      ...(Array.isArray(given.declarations) ? given.declarations.filter((d) => typeof d === "string" && d.trim()) : []),
    ])];
    const sourceUrl = given.sourceUrl ?? p.sourceUrl;
    let url = null;
    try { const parsed = new URL(sourceUrl); if (["http:", "https:"].includes(parsed.protocol)) url = parsed.href; } catch { /* No usable source URL. */ }
    const incomplete = given.stage === "statement-incomplete" || metadata.statementUsableAsResearchTarget === false;
    const notes = [metadata.scopeNote, metadata.relationNote, metadata.formalizationNote, given.note]
      .filter((note) => typeof note === "string" && note.trim());
    if (incomplete) notes.push("The source identifies an incomplete target; repair its definitions and hypotheses before using it for the named research question.");
    notes.push("Source-reported Lean material; no compilation, local proof verification, semantic-equivalence check or proof-desk registration was performed by this import.");
    return {
      language, availability: formalizationAvailabilityOf(p), review: "unreviewed",
      scope: declarationNames.length ? "selected-statements" : "not-assessed",
      files: typeof given.file === "string" && given.file && url ? [{ path: given.file, url, role: "statement" }] : [],
      // Declaration names and source locations are metadata. Goal/source text is
      // deliberately not copied from nested metadata, irrespective of licence.
      targets: declarationNames.map((declaration) => ({ declaration, role: "statement" })),
      ...(typeof given.toolchain === "string" ? { toolchain: given.toolchain } : {}),
      sourceStage: given.stage ?? null, statementIncomplete: incomplete,
      ...(incomplete ? { statementUsableAsResearchTarget: false } : {}),
      compiled: false, semanticAlignment: "unreviewed", proofDispatchReady: false,
      registration: "source-only", scopeNote: [...new Set(notes)].join(" "),
    };
  }
  if (["open", "known", "warmup"].includes(p.kind) && p.decl && p.lean) {
    const base = p.formalizedHere ? upstream.catalogueRepository : upstream.upstream;
    const revision = p.formalizedHere ? upstream.catalogueRevision : upstream.upstreamCommit;
    return {
      language: "Lean 4", availability: "statement", review: "unreviewed", scope: "full-source-question",
      files: p.file && base && revision ? [{ path: p.file, url: `${base}/blob/${revision}/${p.file}`, role: "statement" }] : [],
      targets: [{ declaration: p.decl, statement: p.lean, role: "statement" }],
      module: p.module || null, libraryRevision: upstream.upstreamCommit ?? null,
      registration: "existing-lean-desk", scopeNote: "The existing catalogue's registered statement; its correspondence to the informal question is reviewed separately.",
    };
  }
  return { language: null, availability: "none", files: [], targets: [], scope: "not-assessed", review: "unreviewed" };
}

export function standardizeProblem(p, upstream = {}) {
  const formalization = formalizationOf(p, upstream);
  const format = p.statementFormat ?? (p.statement ? "markdown" : p.lean ? "lean" : "text");
  const text = p.rights?.mode === "metadata-only" ? null : p.statement || p.lean || null;
  const sourceUrl = p.sourceUrl || p.ref || formalization.files?.[0]?.url || null;
  const embedded = formalization.availability !== "none" && formalization.targets?.some((t) => t.statement);
  const components = () => ({ state: embedded ? "embedded-in-formal-statement" : "not-extracted", items: [] });
  return {
    schemaVersion: 1,
    formalization,
    problemSpec: {
      statement: { text, format, sourceUrl, extraction: text ? "source-preserved" : "link-only" },
      // Empty items mean unextracted, never that a theorem has no hypotheses or definitions.
      assumptions: components(), definitions: components(), quantifiers: components(), parameters: components(),
      goal: { kind: p.recordType === "benchmark" ? "benchmark" : p.recordType === "research-agenda" ? "research-programme" : "source-defined", text: null, state: "read-source-statement" },
      resolution: { state: "source-defined", sourceUrl, localVerifier: ["open", "known", "warmup"].includes(p.kind) ? "existing-lean-desk" : null },
      dependencies: formalization.files?.filter((f) => ["definitions", "context", "metadata"].includes(f.role)) ?? [],
      review: {
        state: "needs-semantic-review",
        required: ["Confirm the exact scope and current research status", "Identify every assumption, definition and quantifier", "Check equivalence between the informal question and any formal target"],
        note: "Normalization preserves source assertions; it does not certify novelty, mathematical correctness, Lean compilation, or equivalence to a source headline.",
      },
    },
  };
}
