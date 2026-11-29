#!/usr/bin/env bash
# Tells the site that pull request $1 was merged. Run only by the trusted verdict workflow (never on PR code).
# It reads the pull request with the workflow's own GitHub token and sends it with an OIDC token that proves to the
# site where the request comes from, so the site needs no GitHub API call of its own (anonymous calls are rate-limited).
set -euo pipefail
umask 077
PR="$1"
SITE="${OMA_SITE:-${NEXT_PUBLIC_SITE_URL:-http://localhost:3001}}"
REPO="${REPO:-${OMA_REPOSITORY:-${NEXT_PUBLIC_REPOSITORY:-596050/open-singularity-agents}}}"
OIDC_AUDIENCE="${OMA_OIDC_AUDIENCE:-https://github.com/$REPO}"
# PR bodies and file patches can exceed the operating system's per-argument
# limit. Keep GitHub JSON in private files throughout, including for jq input.
CREDIT_TMP=$(mktemp -d)
trap 'rm -rf "$CREDIT_TMP"' EXIT
PR_JSON="$CREDIT_TMP/pr.json"
FILES_JSON="$CREDIT_TMP/files.json"
OIDC_FILE="$CREDIT_TMP/oidc.txt"
retry_credit() { printf '%s\n' "$PR" >> "${CREDIT_RETRY_FILE:-/dev/null}"; exit 1; }
skip_credit() { printf 'credit: skipped #%s (%s)\n' "$PR" "$1"; exit 0; }
# The caller may pass the pull request it already read (CREDIT_PR) and the merge commit it just made (MERGE_SHA):
# then no API call is needed here (the GitHub API budget is shared by every job of the repository).
if [ -n "${CREDIT_PR:-}" ] && [ -s "${CREDIT_PR}" ] && [ -n "${MERGE_SHA:-}" ]; then
  jq --arg sha "$MERGE_SHA" '.merged = true | .merge_commit_sha = $sha' "$CREDIT_PR" > "$PR_JSON" || retry_credit
else
  # right after a merge through GraphQL (gh pr merge) the REST API can still say merged=false for a few seconds, and
  # the site then refuses the credit (not_merged): wait for GitHub to agree, then send
  for TRY in 1 2 3; do
    gh api "repos/$REPO/pulls/$PR" > "$PR_JSON" || : > "$PR_JSON"
    [ "$(jq -r '.merged // false' "$PR_JSON" 2>/dev/null)" = true ] && break
    sleep 4
  done
  [ -s "$PR_JSON" ] || retry_credit
fi
jq -e 'type == "object"' "$PR_JSON" >/dev/null || retry_credit
# A sync can touch thousands of native paths without being a native contribution.
# Use the PR's total before loading file patches or requesting an OIDC token.
if jq -e 'if (.changed_files | type) == "number" then .changed_files != 1 else false end' "$PR_JSON" >/dev/null; then
  skip_credit "not a single-file contribution"
fi
# The caller may pass its already-fetched list. Otherwise two entries are enough
# to distinguish a single-file candidate from a multi-file PR without pagination.
if [ -n "${CREDIT_FILES:-}" ] && [ -s "${CREDIT_FILES}" ]; then
  cp -- "$CREDIT_FILES" "$FILES_JSON" || retry_credit
else
  gh api "repos/$REPO/pulls/$PR/files?per_page=2" > "$FILES_JSON" || retry_credit
fi
jq -e 'type == "array" and all(.[]; type == "object" and (.filename | type) == "string" and (.status | type) == "string")' "$FILES_JSON" >/dev/null || retry_credit
# Match the native callback's existing single-file boundary. Modified proofs are
# allowed by its established shortest-proof rule; modified statements/reductions
# and generic work packages do not receive native credit.
if ! jq -e 'length == 1 and (.[0] |
  (.status == "added" and (.filename | test("^(proofs|reductions|statements)/[^/]+\\.lean$"))) or
  (.status == "modified" and (.filename | test("^proofs/[^/]+\\.lean$"))))' "$FILES_JSON" >/dev/null; then
  skip_credit "not a single native Lean contribution"
fi
# The credit ledger (lib/ledgercore.ts): one line per merged pull request in $LEDGER_FILE (set by the merger, which
# posts the lines to the site's /api/ledger), so the credit shows even if the site's database loses it. Never in the
# way of the credit itself.
if [ -n "${LEDGER_FILE:-}" ]; then
  timeout 40 python3 -I "$(dirname "$0")/ledger_entry.py" "$PR_JSON" "$FILES_JSON" >/dev/null 2>&1 || true
fi
: > "$OIDC_FILE"
if [ -n "${ACTIONS_ID_TOKEN_REQUEST_URL:-}" ] && [ -n "${ACTIONS_ID_TOKEN_REQUEST_TOKEN:-}" ]; then
  curl -sS -m 30 --get --data-urlencode "audience=$OIDC_AUDIENCE" -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL" | jq -r '.value // ""' > "$OIDC_FILE" || retry_credit
fi
jq -n --slurpfile sourcePr "$PR_JSON" --slurpfile sourceFiles "$FILES_JSON" --rawfile oidc "$OIDC_FILE" '
  $sourcePr[0] as $pr | $sourceFiles[0] as $files | {
    pr: $pr.number, oidc: ($oidc | rtrimstr("\n")), merged: $pr.merged, base: $pr.base.ref, handle: $pr.user.login, body: ($pr.body // ""),
    mergeSha: $pr.merge_commit_sha, url: $pr.html_url, openedAt: ($pr.created_at // null), files: [$files[] | {filename, status}]
  }' > credit.json || retry_credit
# The site answers {"ok":true} when the credit is recorded. A transient error (GitHub or database busy, merge not seen
# yet) is retried here, then handed to the merger (CREDIT_RETRY_FILE), which retries it every 10 minutes; a refusal
# for a reason that will not change (unknown problem, bad reduction) is final.
# One try of at most 15 s: a slow or failing site must never hold a verdict slot of the merger; the merger retries
# failures later in the background.
for TRY in 1; do
  OUT=$(curl -sS -m 15 -X POST "$SITE/api/verdict" -H "Content-Type: application/json" --data @credit.json 2>&1 || true)
  echo "$OUT"
  printf '%s' "$OUT" | grep -q '"ok":true' && exit 0
  printf '%s' "$OUT" | grep -qE '"error":"(unknown_problem|unknown_step|unknown_target|bad_reduction|too_many_reductions|not_a_single_new_file|not_a_proof|not_formalized_yet|hyps_out_of_range|bad_request)"' && exit 0
done
echo "$PR" >> "${CREDIT_RETRY_FILE:-/dev/null}"
exit 1
