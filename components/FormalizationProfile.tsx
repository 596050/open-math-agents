type Profile = Record<string, unknown>;

function string(value: unknown): string | null {
  return typeof value === "string" && value.trim() ? value : null;
}

function safeUrl(value: unknown): string | null {
  if (typeof value !== "string") return null;
  try { const u = new URL(value); return ["https:", "http:"].includes(u.protocol) ? u.href : null; }
  catch { return null; }
}

/** Show source readiness without granting admission to the repository's proof checker. */
export default function FormalizationProfile({ metadata }: { metadata?: Profile }) {
  const raw = metadata?.formalization;
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const f = raw as Profile;
  const stage = string(f.stage) ?? string(f.readiness) ?? "Unreviewed source specification";
  const format = string(f.format) ?? string(f.sourceLanguage) ?? "Not specified";
  const target = string(f.declaration);
  const toolchain = string(f.toolchain);
  const url = safeUrl(f.sourceUrl);
  const assumptions = Array.isArray(f.assumptions) ? f.assumptions.filter((s): s is string => typeof s === "string") : [];
  const inactive = string(metadata?.taskAvailability) ?? string(metadata?.availabilityNote);
  const incomplete = metadata?.statementUsableAsResearchTarget === false || f.stage === "statement-incomplete";
  return <section className="panel" aria-labelledby="formalization-profile">
    <h4 id="formalization-profile">Formalisation profile</h4>
    <dl style={{ fontSize: ".9rem" }}>
      <dt>Source representation</dt><dd style={{ margin: "3px 0 12px" }}>{format}</dd>
      <dt>Readiness reported by the source</dt><dd style={{ margin: "3px 0 12px" }}>{stage.replace(/-/g, " ")}</dd>
      {target && <><dt>Lean declaration</dt><dd style={{ margin: "3px 0 12px", overflowWrap: "anywhere" }}><code>{target}</code></dd></>}
      {toolchain && <><dt>Pinned toolchain</dt><dd style={{ margin: "3px 0 12px" }}><code>{toolchain}</code></dd></>}
    </dl>
    {incomplete && <p><strong>The source formulation is incomplete.</strong> Its missing definitions or hypotheses need review before it can serve as a research target.</p>}
    <p style={{ fontSize: ".88rem", color: "var(--muted)" }}>This import has not compiled the target or checked its equivalence to the original academic question.</p>
    {inactive && <p style={{ fontSize: ".88rem" }}>{inactive.replace(/-/g, " ")}</p>}
    {string(f.note) && <p style={{ fontSize: ".88rem" }}>{string(f.note)}</p>}
    {assumptions.length > 0 && <details><summary>Assumptions to preserve</summary><ul>{assumptions.map((a) => <li key={a}>{a}</li>)}</ul></details>}
    {url && <p><a href={url} target="_blank" rel="noopener noreferrer">Read the formal source ↗</a></p>}
  </section>;
}
