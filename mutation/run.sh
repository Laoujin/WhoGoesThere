#!/usr/bin/env bash
# Mutates Application/Matching once per chunk per level. Rerun to resume: chunks with a report are skipped.
# Usage: run.sh [level...]   (levels: unit integration; default both)
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
repo=${BACKOFFICE:-/home/wouter/projects/BackOffice/.claude/worktrees/mutation-pyramid}
out=$here/out
tmp=$here/tmp

declare -A test_project=([unit]=Itenium.BackOffice.Application.Tests [integration]=Itenium.BackOffice.Api.Tests)
# Api.Tests use one Postgres database per checkout: parallel test runners would write each other's rows.
declare -A concurrency=([unit]=$(nproc) [integration]=1)

levels=("$@")
[[ ${#levels[@]} -gt 0 ]] || levels=(unit integration)

for level in "${levels[@]}"; do
  mkdir -p "$out/$level" "$tmp"
  # Stryker.NET only mutates projects the test project references directly; Api.Tests reaches Application via Api.
  dotnet add "$repo/backend/${test_project[$level]}" reference "$repo/backend/Itenium.BackOffice.Application/Itenium.BackOffice.Application.csproj" > /dev/null
  while read -r chunk files <&3; do
    [[ -z $chunk || $chunk == \#* ]] && continue
    [[ -f $out/$level/$chunk/reports/mutation-report.json ]] && continue

    mutate=()
    for f in $files; do mutate+=(--mutate "**/Matching/$f"); done

    echo "$(date +%T) $level/$chunk"
    rm -rf "${tmp:?}/$level-$chunk"
    (cd "$repo/backend/${test_project[$level]}" && dotnet stryker \
      --project Itenium.BackOffice.Application.csproj "${mutate[@]}" \
      --concurrency "${concurrency[$level]}" --break-on-initial-test-failure \
      --reporter json --reporter html --reporter progress \
      --output "$tmp/$level-$chunk") > "$out/$level/$chunk.log" 2>&1
    mv "$tmp/$level-$chunk" "$out/$level/$chunk"
    python3 "$here/merge.py" "$out"
  done 3< "$here/chunks.txt"
done
