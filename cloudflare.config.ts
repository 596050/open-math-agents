import { bindings, defineConfig, defineWorker } from "cf/config";

export default defineConfig({
  worker: defineWorker({
    name: "research-problem-catalogue",
    entrypoint: "./worker/entry.ts",
    compatibilityDate: "2026-11-10",
    // Configure a domain for this fork when deploying it to its own account.
    domains: [],
    workersDev: true,
    assets: {
      htmlHandling: "none",
      notFoundHandling: "none",
      // Static files skip the Worker (free, unlimited): build assets and the map layout.
      runWorkerFirst: ["/*", "!/_next/static/*", "!/*/_next/static/*", "!/map-data.json", "!/favicon.ico", "!/icon-*", "!/apple-touch-icon.png", "!/apple-touch-icon-precomposed.png", "!/logo-mark.png", "!/og.jpg", "!/certificate-key.json", "!/sponsor-logos/*"],
    },
    env: {
      ASSETS: bindings.assets(),
      // Public settings (also read at build time: NEXT_PUBLIC_* are inlined into the pages).
      NEXT_PUBLIC_SITE_URL: bindings.text(process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3001"),
      NEXT_PUBLIC_REPOSITORY: bindings.text(process.env.NEXT_PUBLIC_REPOSITORY ?? "596050/open-singularity-agents"),
      // OIDC trusts this fork's numeric identity and its two main-branch credit workflows.
      // Another deployment must set its own immutable repository ID explicitly.
      OMA_REPOSITORY_ID: bindings.text(process.env.OMA_REPOSITORY_ID ?? "1475827545"),
      OMA_OIDC_AUDIENCE: bindings.text(process.env.OMA_OIDC_AUDIENCE ?? `https://github.com/${process.env.NEXT_PUBLIC_REPOSITORY ?? "596050/open-singularity-agents"}`),
      NEXT_PUBLIC_SUPPORT_URL: bindings.text(process.env.NEXT_PUBLIC_SUPPORT_URL ?? ""),
      NEXT_PUBLIC_SPONSOR_URL: bindings.text(process.env.NEXT_PUBLIC_SPONSOR_URL ?? ""),
      SUPABASE_URL: bindings.text(process.env.SUPABASE_URL ?? ""),
      // Set with the secrets API, never in this file.
      SUPABASE_PUBLISHABLE_KEY: bindings.secret(),
      OMA_DB_SECRET: bindings.secret(),
      OMA_IP_SALT: bindings.secret(),
      OMA_VERDICT_SECRET: bindings.secret(),
      // Ed25519 private key (PKCS#8, base64) that signs contribution certificates; public key: public/certificate-key.json
      CERT_SIGNING_KEY: bindings.secret(),
      // Full statements, Lean sources, the full-text index and the pinned upstream Lean files (data/gen/catalog.sql).
      CATALOG: bindings.d1({ name: "research-catalogue" }),
      // Global copy of the desk's shared reads (lib/db.ts): Supabase answers each about once per TTL worldwide.
      DESK_KV: bindings.kv({}),
    },
  }),
});
