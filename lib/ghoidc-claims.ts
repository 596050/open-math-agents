/** Pure trust policy. These checks are useful only AFTER an OIDC signature has been verified. */
export const GITHUB_OIDC_ISSUER = "https://token.actions.githubusercontent.com";
export const DEFAULT_WORKFLOW_REPOSITORY = "596050/open-singularity-agents";
export const DEFAULT_WORKFLOW_REPOSITORY_ID = "1475827545";
export const TRUSTED_WORKFLOW_FILES = ["verdict.yml", "backlog.yml"] as const;

export type WorkflowTrust = { repository: string; repositoryId: string; audience: string };

/** A different deployment must explicitly configure its immutable repository ID. */
export function workflowTrust(settings: { repository?: string; repositoryId?: string; audience?: string } = {}): WorkflowTrust | null {
  const repository = settings.repository || DEFAULT_WORKFLOW_REPOSITORY;
  if (!/^[A-Za-z0-9][A-Za-z0-9-]{0,38}\/[A-Za-z0-9_.-]+$/.test(repository) || [".", ".."].includes(repository.split("/")[1])) return null;
  const repositoryId = settings.repositoryId || (repository.toLowerCase() === DEFAULT_WORKFLOW_REPOSITORY.toLowerCase() ? DEFAULT_WORKFLOW_REPOSITORY_ID : "");
  const audience = settings.audience || `https://github.com/${repository}`;
  if (!/^[1-9][0-9]*$/.test(repositoryId) || audience.length > 512 || /\s/.test(audience)) return null;
  return { repository, repositoryId, audience };
}

/** Reject a signed token unless every deployment, time, repository and workflow bound matches. */
export function validWorkflowClaims(value: unknown, trust: WorkflowTrust | null, now = Date.now() / 1000): value is Record<string, unknown> {
  if (!trust || !value || typeof value !== "object" || Array.isArray(value) || !Number.isFinite(now)) return false;
  const c = value as Record<string, unknown>;
  const audience = Array.isArray(c.aud) ? c.aud : [c.aud];
  if (c.iss !== GITHUB_OIDC_ISSUER || !audience.includes(trust.audience)) return false;
  if (typeof c.exp !== "number" || !Number.isFinite(c.exp) || c.exp <= now) return false;
  if (c.nbf !== undefined && (typeof c.nbf !== "number" || !Number.isFinite(c.nbf) || c.nbf > now + 60)) return false;
  if (c.iat !== undefined && (typeof c.iat !== "number" || !Number.isFinite(c.iat) || c.iat > now + 60)) return false;
  if (String(c.repository_id) !== trust.repositoryId || typeof c.repository !== "string" || c.repository.toLowerCase() !== trust.repository.toLowerCase()) return false;
  if (c.ref !== "refs/heads/main" || (c.ref_type !== undefined && c.ref_type !== "branch")) return false;
  return TRUSTED_WORKFLOW_FILES.some((file) => c.workflow_ref === `${c.repository}/.github/workflows/${file}@refs/heads/main`);
}
