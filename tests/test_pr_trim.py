# -*- coding: utf-8 -*-
import json
import os
import tempfile
import unittest
import pr_trim


class TestPRTrim(unittest.TestCase):
    def test_dry_run_preserves_files_and_exports_report(self):
        with tempfile.TemporaryDirectory() as td:
            cache_dir = os.path.join(td, "mock_cache")
            os.makedirs(cache_dir, exist_ok=True)
            f1 = os.path.join(cache_dir, "clip1.cfa")
            f2 = os.path.join(cache_dir, "clip1.pek")
            with open(f1, "wb") as fh:
                fh.write(b"0" * 4096)
            with open(f2, "wb") as fh:
                fh.write(b"1" * 2048)

            report_json = os.path.join(td, "plan.json")
            rc = pr_trim.run_cli(["--dry-run", "--cache-root", cache_dir, "--report", report_json])
            self.assertEqual(rc, 0)
            # Dry-run must NOT delete files
            self.assertTrue(os.path.isfile(f1))
            self.assertTrue(os.path.isfile(f2))
            self.assertTrue(os.path.isfile(report_json))
            with open(report_json, encoding="utf-8") as rf:
                rep = json.load(rf)
            self.assertTrue(rep.get("dry_run"))
            self.assertGreaterEqual(rep.get("planned_files", 0), 2)

    def test_helpers_and_easter(self):
        self.assertEqual(pr_trim.format_size(100), "100 B")
        self.assertIn("GB", pr_trim.format_size(2 * 1024**3))
        self.assertEqual(pr_trim.run_cli(["--easter"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
