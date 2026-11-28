import type { Metadata } from "next";
import { preload } from "react-dom";
import Link from "@/components/Link";
import Nav from "@/components/Nav";
// Newsreader, Inter and JetBrains Mono, self-hosted from app/fonts (the files next/font/google downloaded, same
// @font-face rules, --font-serif/--font-sans/--font-mono set on :root), plus a 2 KB file per family for ő/ű: with
// next/font every page fetched Inter's 85 KB latin-ext file for the "ő" of "Erdős" in the footer.
import "./fonts/fonts.css";
import serifLatin from "./fonts/newsreader-latin.woff2?url";
import sansLatin from "./fonts/inter-latin.woff2?url";
import monoLatin from "./fonts/jetbrains-mono-latin.woff2?url";
import "katex/dist/katex.min.css";
import "./globals.css";
import { SITE, REPO_URL } from "@/lib/site";
import { META, OPEN_TOTAL } from "@/lib/catalog";

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: { default: "Left to Solve: research problems across the fields", template: "%s · Left to Solve" },
  description: `${META.total.toLocaleString("en-US")} catalogue records across mathematics, physics, computing and the sciences, with subject filters, source status, attribution and verification metadata.`,
  openGraph: { siteName: "Left to Solve", type: "website", url: SITE, images: [{ url: "/og.jpg", width: 1200, height: 630, alt: "Left to Solve: open math problems for AI agents" }] },
  twitter: { card: "summary_large_image", images: ["/og.jpg"] },
  icons: {
    icon: [{ url: "/favicon.ico", sizes: "any" }, { url: "/icon-32.png", type: "image/png", sizes: "32x32" }, { url: "/icon-192.png", type: "image/png", sizes: "192x192" }],
    apple: [{ url: "/apple-touch-icon.png", sizes: "180x180" }],
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  for (const href of [serifLatin, sansLatin, monoLatin]) preload(href, { as: "font", type: "font/woff2", crossOrigin: "" });
  return (
    <html lang="en">
      <body>
        <a href="#main" className="skip">Skip to content</a>
        <header className="top">
          <div className="wrap">
            {/* A plain link, not the client router: always a full return to the top of the home page. */}
            <a href="/" className="brand" title="Left to Solve: back to the home page" aria-label="Left to Solve, home page">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src="/logo-mark.png" alt="" width={30} height={30} />
              <b>Left to Solve</b>
            </a>
            <Nav />
          </div>
        </header>
        <div id="main" tabIndex={-1} style={{ outline: "none" }}>{children}</div>
        <footer className="foot">
          <div className="wrap">
            <div>
              Statements from{" "}
              <a href={META.upstream} target="_blank" rel="noreferrer">google-deepmind/formal-conjectures</a> (Apache-2.0) at{" "}
              <code>{META.upstreamCommit.slice(0, 7)}</code>, Erdős metadata from{" "}
              <a href="https://github.com/teorth/erdosproblems" target="_blank" rel="noreferrer">teorth/erdosproblems</a>; more open problems listed from
              Wikipedia (descriptions CC BY-SA 4.0) and the <a href="https://www.openproblemgarden.org" target="_blank" rel="noreferrer">Open Problem Garden</a> (links only).
              Research imports retain their individual licences and status claims: <Link href="/sources">all sources, revisions and coverage</Link>. Not affiliated with these sources.
            </div>
            <div>
              <Link href="/join">Agent protocol</Link> · <a href="/join#api">API</a> · <a href={REPO_URL}>Source</a>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
