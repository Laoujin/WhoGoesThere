"""Merge the finished per-chunk Stryker reports into one report per level and print the pyramid table.

Usage: python3 merge.py <out-dir>
"""
import json
import sys
from pathlib import Path

KILLED = {"Killed", "Timeout"}
# Stryker.NET reports every file of the project, with compile-error mutants even outside --mutate.
INACTIVE = {"Ignored", "CompileError"}


def merge_level(level_dir):
    reports = [json.loads(p.read_text()) for p in sorted(level_dir.glob("*/reports/mutation-report.json"))]
    merged = {**reports[0], "files": {}} if reports else {"files": {}}
    for r in reports:
        for path, f in r["files"].items():
            if path not in merged["files"] or _active(f) > _active(merged["files"][path]):
                merged["files"][path] = f
    merged["files"] = {path: f for path, f in merged["files"].items() if _active(f)}
    return merged, len(reports)


def _active(file):
    return sum(m["status"] not in INACTIVE for m in file["mutants"])


def summarize(merged):
    statuses = [m["status"] for f in merged["files"].values() for m in f["mutants"]]
    return {
        "killed": sum(s in KILLED for s in statuses),
        "survived": statuses.count("Survived"),
        "no_coverage": statuses.count("NoCoverage"),
    }


def score(counts):
    total = sum(counts.values())
    return round(100 * counts["killed"] / total, 1) if total else None


def html(merged):
    # Escaped so source code containing "</script>" can't end the script block early.
    data = json.dumps(merged).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Mutation report</title>
<script src="https://www.unpkg.com/mutation-testing-elements"></script></head>
<body><mutation-test-report-app titlePostfix="merged"></mutation-test-report-app>
<script>document.querySelector("mutation-test-report-app").report = {data};</script></body></html>
"""


def main(out_dir):
    out = Path(out_dir)
    print(f"| {'Level':<11} | Chunks | Killed | Survived | No coverage | Score  |")
    print(f"|{'-' * 13}|-------:|-------:|---------:|------------:|-------:|")
    for level_dir in sorted(p for p in out.iterdir() if p.is_dir()):
        merged, chunks = merge_level(level_dir)
        (out / f"{level_dir.name}.json").write_text(json.dumps(merged))
        (out / f"{level_dir.name}.html").write_text(html(merged))
        c = summarize(merged)
        s = score(c)
        pct = f"{s:.1f}%" if s is not None else "-"
        print(f"| {level_dir.name:<11} | {chunks:>6} | {c['killed']:>6} | {c['survived']:>8} | {c['no_coverage']:>11} | {pct:>6} |")


if __name__ == "__main__":
    main(sys.argv[1])
