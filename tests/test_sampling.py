#!/usr/bin/env python3
"""Offline tests for the extended script. Run: python -m unittest discover -s tests -p 'test_*.py' -v."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "06_sample.py"


def synthetic_population():
    rows = []
    k = 0
    for year, count in [(1798, 2), (1804, 18), (1815, 60), (1915, 160)]:
        for i in range(count):
            k += 1
            rows.append({
                "canonical_poem_id": f"P{k:06d}",
                "canonical_first_publication_year": str(year),
                "poem_text": "Roses bloom at dawn. Rivers run beside the fields. " * (i % 10 + 1),
                "poet": f"Poet {(i % 8) + 1}",
                "author_id": f"A{(i % 8)+1:03d}",
                "country": "England" if i % 3 else "Ireland",
                "gutenberg_id": str(1000 + year),
                "genre": "poetry",
            })
    return pd.DataFrame(rows)


class SamplingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="sample-qa-")
        self.folder = Path(self.temp.name)
        self.input = self.folder / "ready.csv"
        synthetic_population().to_csv(self.input, index=False)

    def tearDown(self):
        self.temp.cleanup()

    def run_script(self, label, *extra, expect_ok=True):
        out = self.folder / label
        cmd = [sys.executable, str(SCRIPT), "--ready", str(self.input), "--outdir", str(out), *map(str, extra)]
        done = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
        if expect_ok:
            self.assertEqual(done.returncode, 0, done.stderr)
        else:
            self.assertNotEqual(done.returncode, 0, "Invalid input unexpectedly accepted")
        return out, done

    def test_three_allocations_weights_and_audit(self):
        for mode in ("proportional", "balanced", "partially-balanced"):
            with self.subTest(mode=mode):
                out, _ = self.run_script(mode, "--n", 120, "--mode", mode, "--balance-share", 0.5)
                sample = pd.read_csv(out/"sample_120.csv", keep_default_na=False)
                report = pd.read_csv(out/"sampling_report.csv")
                self.assertEqual(len(sample), 120)
                self.assertTrue(sample.canonical_poem_id.is_unique)
                self.assertEqual(len(report), 4)
                self.assertEqual(report.selected_poems.sum(), 120)
                self.assertTrue((report.selected_poems >= 1).all())
                self.assertTrue((report.selected_poems <= report.sampling_frame_poems).all())
                for row in report.itertuples():
                    self.assertAlmostEqual(row.inclusion_probability, row.selected_poems / row.sampling_frame_poems)
                    self.assertAlmostEqual(row.sampling_weight, row.sampling_frame_poems / row.selected_poems)
                sums = sample.groupby("sampling_period").sampling_weight.sum()
                for row in report.itertuples():
                    self.assertAlmostEqual(sums.loc[row.sampling_period], row.sampling_frame_poems)
                for required in ("sampling_author_report.csv", "sampling_country_report.csv", "sampling_length_report.csv",
                                 "sampling_source_report.csv", "sampling_form_report.csv", "author_concentration_by_period.csv",
                                 "sampling_config.json", "sampling_checks.json", "eligible_population.csv", "sampling_frame.csv"):
                    self.assertTrue((out/required).exists(), required)
                checks = json.loads((out/"sampling_checks.json").read_text())
                self.assertTrue(checks["conditional_weights_reconstruct_frame"])

    def test_reproducible_under_row_reordering(self):
        a, _ = self.run_script("first", "--n", 120, "--seed", 23)
        first = set(pd.read_csv(a/"sample_120.csv").canonical_poem_id)
        df = pd.read_csv(self.input)
        df.sample(frac=1, random_state=33).to_csv(self.input, index=False)
        b, _ = self.run_script("reordered", "--n", 120, "--seed", 23)
        second = set(pd.read_csv(b/"sample_120.csv").canonical_poem_id)
        self.assertEqual(first, second)

    def test_short_initial_period_can_be_merged(self):
        separate, _ = self.run_script("separate", "--n", 120)
        combined, _ = self.run_script("combined", "--n", 120, "--early-period", "merge-1800s")
        self.assertEqual(len(pd.read_csv(separate/"sampling_report.csv")), 4)
        self.assertEqual(len(pd.read_csv(combined/"sampling_report.csv")), 3)
        self.assertEqual(len(pd.read_csv(combined/"sample_120.csv")), 120)
        self.assertIn("1798-1809", set(pd.read_csv(combined/"sampling_report.csv").sampling_period))

    def test_author_cap_disables_original_frame_weights(self):
        out, _ = self.run_script("cap", "--n", 20, "--max-poems-per-author", 5)
        sample = pd.read_csv(out/"sample_20.csv", keep_default_na=False)
        full = pd.read_csv(out/"eligible_population.csv")
        frame = pd.read_csv(out/"sampling_frame.csv")
        self.assertEqual(len(full), 240)
        self.assertEqual(len(frame), 40)
        self.assertTrue((sample["sampling_weight"] == "").all())
        self.assertTrue((sample["inclusion_probability"] == "").all())
        self.assertTrue((sample.sampling_weight_conditional > 0).all())
        self.assertEqual(json.loads((out/"sampling_config.json").read_text())["weights_target"],"capped_sampling_frame_only")

    def test_small_pool_census_without_replacement(self):
        out, done = self.run_script("census", "--n", 5000)
        self.assertIn("sampled all without replacement", done.stderr)
        sample = pd.read_csv(out/"sample_240.csv")
        self.assertEqual(len(sample), 240)
        self.assertTrue((sample.inclusion_probability == 1).all())
        self.assertTrue((sample.sampling_weight == 1).all())

    def test_invalid_dates_and_duplicate_ids_fail(self):
        df = synthetic_population()
        df.loc[0, "canonical_first_publication_year"] = "1930"
        df.to_csv(self.input, index=False)
        self.run_script("invalid-year", "--n", 12, expect_ok=False)
        df = synthetic_population()
        df.loc[1, "canonical_poem_id"] = df.loc[0, "canonical_poem_id"]
        df.to_csv(self.input, index=False)
        self.run_script("duplicated-id", "--n", 12, expect_ok=False)

    def test_minimum_infeasible_and_zero_stratum_permission(self):
        self.run_script("too-few", "--n", 2, expect_ok=False)
        out, _ = self.run_script("allow-zero", "--n", 2, "--min-per-stratum", 0, "--allow-empty-strata")
        self.assertEqual(len(pd.read_csv(out/"sample_2.csv")), 2)
        self.assertTrue((pd.read_csv(out/"sampling_report.csv").selected_poems==0).any())


if __name__ == "__main__":
    unittest.main()
