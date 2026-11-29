import assert from "node:assert/strict";
import { webcrypto } from "node:crypto";
import fs from "node:fs";
import test from "node:test";
import vm from "node:vm";
import ts from "typescript";
import * as policy from "../../lib/ghoidc-claims.ts";

const now = 1_800_000_000;
const config = policy.workflowTrust();
function claims(overrides = {}) {
  return {
    iss: policy.GITHUB_OIDC_ISSUER, aud: config.audience,
    repository: config.repository, repository_id: config.repositoryId,
    ref: "refs/heads/main", ref_type: "branch",
    workflow_ref: `${config.repository}/.github/workflows/verdict.yml@refs/heads/main`,
    iat: now - 10, nbf: now - 10, exp: now + 300, ...overrides,
  };
}

test("workflow policy defaults bind the configured fork name, immutable numeric ID and repo audience", () => {
  assert.deepEqual(config, {
    repository: "596050/open-singularity-agents", repositoryId: "1475827545",
    audience: "https://github.com/596050/open-singularity-agents",
  });
  assert.equal(policy.validWorkflowClaims(claims(), config, now), true);
  assert.equal(policy.validWorkflowClaims(claims({ workflow_ref: `${config.repository}/.github/workflows/backlog.yml@refs/heads/main` }), config, now), true);
});

test("foreign repository IDs, names, workflows and PR refs fail independently", () => {
  for (const patch of [
    { repository_id: "1471973920" },
    { repository: "lefttosolve2/open-math-agents" },
    { repository: "attacker/open-math-agents", workflow_ref: "attacker/open-math-agents/.github/workflows/verdict.yml@refs/heads/main" },
    { workflow_ref: `${config.repository}/.github/workflows/check-proof.yml@refs/heads/main` },
    { workflow_ref: `${config.repository}/.github/workflows/verdict.yml@refs/pull/7/merge` },
    { ref: "refs/pull/7/merge" }, { ref: "refs/heads/contribution" }, { ref_type: "tag" },
  ]) assert.equal(policy.validWorkflowClaims(claims(patch), config, now), false, JSON.stringify(patch));
});

test("issuer, audience and numeric time bounds are mandatory", () => {
  for (const patch of [
    { iss: "https://example.org" }, { aud: "lefttosolve.com" }, { aud: [] },
    { exp: now }, { exp: String(now + 10) }, { exp: Infinity }, { exp: null },
    { nbf: now + 61 }, { nbf: "0" }, { iat: now + 61 },
  ]) assert.equal(policy.validWorkflowClaims(claims(patch), config, now), false, JSON.stringify(patch));
  assert.equal(policy.validWorkflowClaims(claims({ aud: ["other", config.audience] }), config, now), true);
  assert.equal(policy.validWorkflowClaims(null, config, now), false);
});

test("another deployment must explicitly supply its immutable identity and can select an audience", () => {
  assert.equal(policy.workflowTrust({ repository: "example/catalogue" }), null);
  assert.equal(policy.workflowTrust({ repositoryId: "name-not-id" }), null);
  assert.equal(policy.workflowTrust({ audience: "bad audience" }), null);
  const custom = policy.workflowTrust({ repository: "example/catalogue", repositoryId: "123456789", audience: "https://research.example/credit" });
  const customClaims = claims({
    repository: custom.repository, repository_id: custom.repositoryId, aud: custom.audience,
    workflow_ref: `${custom.repository}/.github/workflows/verdict.yml@refs/heads/main`,
  });
  assert.equal(policy.validWorkflowClaims(customClaims, custom, now), true);
  assert.equal(policy.validWorkflowClaims(customClaims, config, now), false);
  assert.equal(policy.validWorkflowClaims(claims(), custom, now), false);
});

// Exercise the actual verifier with locally generated RSA signatures. Only the
// GitHub JWKS transport is stubbed; invalid signatures still reach WebCrypto.
const pair = await webcrypto.subtle.generateKey({ name: "RSASSA-PKCS1-v1_5", modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: "SHA-256" }, true, ["sign", "verify"]);
const jwk = await webcrypto.subtle.exportKey("jwk", pair.publicKey);
const code = ts.transpileModule(fs.readFileSync(new URL("../../lib/ghoidc.ts", import.meta.url), "utf8"), { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
function verifier(env = {}) {
  const module = { exports: {} };
  let fetchCount = 0;
  const context = {
    exports: module.exports, module, process: { env }, crypto: webcrypto, TextDecoder, TextEncoder, Uint8Array, atob,
    require(name) {
      if (name === "server-only") return {};
      if (name === "@/lib/site") return { REPO: config.repository };
      if (name === "@/lib/ghoidc-claims") return policy;
      throw new Error(`Unexpected import ${name}`);
    },
    async fetch(url) {
      assert.equal(url, `${policy.GITHUB_OIDC_ISSUER}/.well-known/jwks`);
      fetchCount++;
      return { ok: true, async json() { return { keys: [{ ...jwk, kid: "test-key" }] }; } };
    },
  };
  vm.runInNewContext(code, context, { filename: "lib/ghoidc.ts" });
  return { verify: module.exports.verifyWorkflowToken, fetches: () => fetchCount };
}
const b64 = (value) => Buffer.from(typeof value === "string" ? value : JSON.stringify(value)).toString("base64url");
async function signed(overrides = {}) {
  const clock = Math.floor(Date.now() / 1000);
  const payload = claims({ iat: clock - 10, nbf: clock - 10, exp: clock + 300, ...overrides });
  const input = `${b64({ alg: "RS256", kid: "test-key" })}.${b64(payload)}`;
  const signature = await webcrypto.subtle.sign("RSASSA-PKCS1-v1_5", pair.privateKey, new TextEncoder().encode(input));
  return `${input}.${Buffer.from(signature).toString("base64url")}`;
}

test("a correctly signed fork workflow token is accepted and the imported key is reused", async () => {
  const check = verifier();
  const token = await signed();
  assert.equal((await check.verify(token)).repository_id, config.repositoryId);
  assert.equal((await check.verify(token)).repository, config.repository);
  assert.equal(check.fetches(), 1);
});

test("changing a signed payload or signature never passes claim validation", async () => {
  const check = verifier();
  const token = await signed();
  const pieces = token.split(".");
  const payload = JSON.parse(Buffer.from(pieces[1], "base64url").toString());
  pieces[1] = b64({ ...payload, exp: payload.exp + 100 });
  assert.equal(await check.verify(pieces.join(".")), null);
  const forged = token.split(".");
  forged[2] = Buffer.alloc(256).toString("base64url");
  assert.equal(await check.verify(forged.join(".")), null);
  assert.equal(await check.verify(`${b64({ alg: "none", kid: "test-key" })}.${pieces[1]}.`), null);
});

test("valid RSA signatures from an untrusted repository or workflow are still refused", async () => {
  const check = verifier();
  assert.equal(await check.verify(await signed({ repository_id: "1471973920" })), null);
  assert.equal(await check.verify(await signed({ ref: "refs/pull/4/merge" })), null);
  assert.equal(await check.verify(await signed({ workflow_ref: `${config.repository}/.github/workflows/test.yml@refs/heads/main` })), null);
});

test("the former repository name is rejected even with the unchanged numeric ID and a valid signature", async () => {
  const check = verifier();
  const former = "596050/open-math-agents";
  assert.equal(policy.workflowTrust({ repository: former }), null);
  assert.equal(config.repositoryId, "1475827545");
  for (const aud of [config.audience, `https://github.com/${former}`]) {
    const token = await signed({
      repository: former, repository_id: "1475827545", aud,
      workflow_ref: `${former}/.github/workflows/verdict.yml@refs/heads/main`,
    });
    assert.equal(await check.verify(token), null);
  }
});

test("invalid deployment trust fails closed without a JWKS network request", async () => {
  const check = verifier({ OMA_REPOSITORY: "example/another-fork" });
  assert.equal(await check.verify(await signed()), null);
  assert.equal(check.fetches(), 0);
});
