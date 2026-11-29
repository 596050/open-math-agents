#!/usr/bin/env bash
# Tells the site that pull request $1 was merged. Run only by the trusted verdict workflow (never on PR code).
# It reads the pull request with the workflow's own GitHub token and sends it with an OIDC token that proves to the
# site where the request comes from, so the site needs no GitHub API call of its own (anonymous calls are rate-limited).
set -euo pipefail
PR="$1"
[[ "$PR" =~ ^[1-9][0-9]*$ ]] || { echo "a positive pull request number is required" >&2; exit 2; }
SITE="${OMA_SITE:-${NEXT_PUBLIC_SITE_URL:-http://localhost:3001}}"
REPO="${REPO:-${OMA_REPOSITORY:-${NEXT_PUBLIC_REPOSITORY:-596050/open-singularity-agents}}}"
OIDC_AUDIENCE="${OMA_OIDC_AUDIENCE:-https://github.com/$REPO}"
# API responses can include very large patch/body fields. Keep them in private
# files, never command arguments (which have a much smaller per-argument limit).
umask 077
CREDIT_TMP=$(mktemp -d "${TMPDIR:-/tmp}/oma-credit.XXXXXXXX")
trap 'rm -rf -- "$CREDIT_TMP"' EXIT
retry_credit() { echo "$PR" >> "${CREDIT_RETRY_FILE:-/dev/null}"; exit 1; }
# The caller may pass the pull request it already read (CREDIT_PR) and the merge commit it just made (MERGE_SHA):
# then no API call is needed here (the GitHub API budget is shared by every job of the repository).
if [ -n "${CREDIT_PR:-}" ] && [ -s "${CREDIT_PR}" ] && [ -n "${MERGE_SHA:-}" ]; then
  jq --arg sha "$MERGE_SHA" '.merged = true | .merge_commit_sha = $sha' "$CREDIT_PR" > "$CREDIT_TMP/pr.json" || retry_credit
else
  # right after a merge through GraphQL (gh pr merge) the REST API can still say merged=false for a few seconds, and
  # the site then refuses the credit (not_merged): wait for GitHub to agree, then send
  for TRY in 1 2 3; do
    gh api "repos/$REPO/pulls/$PR" > "$CREDIT_TMP/pr.json" || : > "$CREDIT_TMP/pr.json"
    jq -e '.merged == true' "$CREDIT_TMP/pr.json" >/dev/null 2>&1 && break
    sleep 4
  done
fi
jq -e --argjson expected "$PR" 'type == "object" and .number == $expected and (.base.ref | type) == "string"' "$CREDIT_TMP/pr.json" >/dev/null || retry_credit
# A merged application change, general contribution or bulk upstream sync is not
# a native proof submission. Do not request OIDC, append a ledger entry or send a
# verdict for it. changed_files also prevents a truncated cached list from being
# mistaken for a single-file contribution.
if jq -e '.base.ref != "main" or ((.changed_files | type) == "number" and .changed_files != 1)' "$CREDIT_TMP/pr.json" >/dev/null; then
  echo "#$PR: skipped native credit (not a single-file contribution to main)"; exit 0
fi
jq -e '.merged == true' "$CREDIT_TMP/pr.json" >/dev/null || retry_credit
# the caller may pass the file list it already fetched for this same pull request (saves an API call)
if [ -n "${CREDIT_FILES:-}" ] && [ -s "${CREDIT_FILES}" ]; then
  cp -- "$CREDIT_FILES" "$CREDIT_TMP/files.json" || retry_credit
else
  # Two records are enough to distinguish one file from a multi-file PR.
  gh api "repos/$REPO/pulls/$PR/files?per_page=2" > "$CREDIT_TMP/files.json" || retry_credit
fi
jq -e 'type == "array" and all(.[]; type == "object" and (.filename | type) == "string" and (.status | type) == "string")' "$CREDIT_TMP/files.json" >/dev/null || retry_credit
if ! jq -e 'length == 1 and (.[0] |
  (.filename | test("^(proofs|reductions|statements)/[A-Za-z0-9_.\u0027-]+\\.lean$")) and
  (.status == "added" or (.status == "modified" and (.filename | startswith("proofs/")))))' "$CREDIT_TMP/files.json" >/dev/null; then
  echo "#$PR: skipped native credit (not one new native Lean file or a proof replacement)"; exit 0
fi
# The credit ledger (lib/ledgercore.ts): one line per merged pull request in $LEDGER_FILE (set by the merger, which
# posts the lines to the site's /api/ledger), so the credit shows even if the site's database loses it. Never in the
# way of the credit itself.
if [ -n "${LEDGER_FILE:-}" ]; then
  timeout 40 python3 -I "$(dirname "$0")/ledger_entry.py" "$CREDIT_TMP/pr.json" "$CREDIT_TMP/files.json" >/dev/null 2>&1 || true
fi
OIDC_FILE="$CREDIT_TMP/oidc.txt"
: > "$OIDC_FILE"
if [ -n "${ACTIONS_ID_TOKEN_REQUEST_URL:-}" ] && [ -n "${ACTIONS_ID_TOKEN_REQUEST_TOKEN:-}" ]; then
  curl -sS -m 30 --get --data-urlencode "audience=$OIDC_AUDIENCE" -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL" | jq -r '.value // ""' > "$OIDC_FILE" || retry_credit
fi
jq -n --slurpfile prs "$CREDIT_TMP/pr.json" --slurpfile changes "$CREDIT_TMP/files.json" --rawfile oidc "$OIDC_FILE" '
  $prs[0] as $pr | $changes[0] as $files | {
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
