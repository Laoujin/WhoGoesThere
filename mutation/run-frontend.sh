#!/usr/bin/env bash
# Mutates the frontend once per chunk with the vitest suite. Rerun to resume: chunks with a report are skipped.
set -euo pipefail -o noglob

here=$(cd "$(dirname "$0")" && pwd)
frontend=${BACKOFFICE_FRONTEND:-/home/wouter/projects/BackOffice/.claude/worktrees/mutation-frontend/frontend}
out=$here/out/frontend
tmp=$here/tmp

mkdir -p "$out" "$tmp"
while read -r chunk globs <&3; do
  [[ -z $chunk || $chunk == \#* ]] && continue
  [[ -f $out/$chunk/reports/mutation-report.json ]] && continue

  work=$tmp/frontend-$chunk
  rm -rf "$work"
  mkdir -p "$work"
  jq -n --arg work "$work" --args '{
    testRunner: "vitest",
    plugins: ["@stryker-mutator/vitest-runner"],
    coverageAnalysis: "perTest",
    # Static mutants (module-level constants) would rerun every related test file per mutant.
    ignoreStatic: true,
    concurrency: 16,
    # The full vitest suite alone takes ~6 minutes; the default is 5.
    dryRunTimeoutMinutes: 30,
    mutate: ($ARGS.positional + ["!src/**/*.test.{ts,tsx}", "!src/**/*test-kit*"]),
    reporters: ["json", "html", "progress"],
    jsonReporter: {fileName: ($work + "/reports/mutation-report.json")},
    htmlReporter: {fileName: ($work + "/reports/mutation-report.html")},
    # vite.config.ts reads ../extension/manifest.json, which a sandbox copy of frontend/ lacks.
    inPlace: true
  }' $globs > "$work/stryker.config.json"

  echo "$(date +%T) frontend/$chunk"
  # inPlace mutants a crashed run left behind
  git -C "$frontend" checkout -- src
  (cd "$frontend" && bunx stryker run "$work/stryker.config.json") > "$out/$chunk.log" 2>&1
  mkdir -p "$out/$chunk"
  mv "$work/reports" "$out/$chunk/reports"
  python3 "$here/merge.py" "$here/out"
done 3< "$here/chunks-frontend.txt"
