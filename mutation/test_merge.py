import json
import tempfile
import unittest
from pathlib import Path

from merge import html, merge_level, score, summarize


def mutant(status):
    return {"id": "x", "mutatorName": "m", "status": status, "location": {}}


def report(files):
    return {
        "schemaVersion": "1",
        "thresholds": {"high": 80, "low": 60},
        "files": {path: {"language": "cs", "source": "", "mutants": [mutant(s) for s in statuses]}
                  for path, statuses in files.items()},
    }


def write(root, level, chunk, files):
    target = root / level / chunk / "reports" / "mutation-report.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps(report(files)))


class MergeTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def test_merges_finished_chunks_and_skips_unfinished_ones(self):
        write(self.root, "unit", "a", {"A.cs": ["Killed", "Survived"]})
        write(self.root, "unit", "b", {"B.cs": ["NoCoverage"]})
        (self.root / "unit" / "c").mkdir()

        merged, chunks = merge_level(self.root / "unit")

        self.assertEqual(sorted(merged["files"]), ["A.cs", "B.cs"])
        self.assertEqual(chunks, 2)

    def test_takes_each_file_from_the_chunk_that_mutated_it(self):
        write(self.root, "unit", "a", {"A.cs": ["Killed"], "B.cs": ["Ignored", "Ignored"]})
        write(self.root, "unit", "b", {"A.cs": ["Ignored"], "B.cs": ["Survived", "Ignored"]})

        merged, _ = merge_level(self.root / "unit")

        self.assertEqual([m["status"] for m in merged["files"]["A.cs"]["mutants"]], ["Killed"])
        self.assertEqual([m["status"] for m in merged["files"]["B.cs"]["mutants"]], ["Survived", "Ignored"])

    def test_drops_files_no_chunk_mutated(self):
        write(self.root, "unit", "a", {"A.cs": ["Killed"], "Other.cs": ["Ignored", "CompileError"]})

        merged, _ = merge_level(self.root / "unit")

        self.assertEqual(list(merged["files"]), ["A.cs"])

    def test_summary_counts_timeouts_as_kills_and_excludes_ignored_and_compile_errors(self):
        merged = report({"A.cs": ["Killed", "Timeout", "Survived", "NoCoverage", "Ignored", "CompileError"]})

        counts = summarize(merged)

        self.assertEqual(counts, {"killed": 2, "survived": 1, "no_coverage": 1})
        self.assertEqual(score(counts), 50.0)

    def test_score_of_nothing_is_none(self):
        self.assertIsNone(score({"killed": 0, "survived": 0, "no_coverage": 0}))

    def test_html_embeds_the_merged_report(self):
        merged = report({"A.cs": ["Killed"]})

        page = html(merged)

        self.assertIn("<mutation-test-report-app", page)
        self.assertIn(json.dumps(merged), page)


if __name__ == "__main__":
    unittest.main()
