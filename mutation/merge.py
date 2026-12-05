"""Merge the finished per-chunk Stryker reports into one report per level and print the pyramid table.

Usage: python3 merge.py <out-dir>
"""
import json
import sys
from pathlib import Path

KILLED = {"Killed", "Timeout"}


def merge_level(level_dir):
    reports = [json.loads(p.read_text()) for p in sorted(level_dir.glob("*/reports/mutation-report.json"))]
    merged = {**reports[0], "files": {}} if reports else {"files": {}}
    for r in reports:
        # Stryker lists files outside --mutate with all mutants Ignored; keep the chunk that really mutated each file.
        for path, f in r["files"].items():
            if path not in merged["files"] or _active(f) > _active(merged["files"][path]):
                merged["files"][path] = f
    return merged, len(reports)


def _active(file):
    return sum(m["status"] != "Ignored" for m in file["mutants"])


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


def main(out_dir):
    out = Path(out_dir)
    print(f"| {'Level':<11} | Chunks | Killed | Survived | No coverage | Score  |")
    print(f"|{'-' * 13}|-------:|-------:|---------:|------------:|-------:|")
    for level_dir in sorted(p for p in out.iterdir() if p.is_dir()):
        merged, chunks = merge_level(level_dir)
        (out / f"{level_dir.name}.json").write_text(json.dumps(merged))
        c = summarize(merged)
        s = score(c)
        pct = f"{s:.1f}%" if s is not None else "-"
        print(f"| {level_dir.name:<11} | {chunks:>6} | {c['killed']:>6} | {c['survived']:>8} | {c['no_coverage']:>11} | {pct:>6} |")


if __name__ == "__main__":
    main(sys.argv[1])
