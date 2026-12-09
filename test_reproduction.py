"""Regression tests for the reproducibility verification policy."""
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from verify_reproduction import compare_csv, DIAGNOSTIC_FILE, EXPECTED

ROOT = Path(__file__).resolve().parent

class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.old = ROOT / DIAGNOSTIC_FILE
        self.new = Path(self.temp.name) / 'results.csv'
        self.a = pd.read_csv(self.old)
        self.idx = self.a.index[(self.a.test == 'Recent') & (self.a.scenario == 'Empirical') & (self.a.method == 'Random forest')][0]

    def check(self, data):
        data.to_csv(self.new, index=False)
        return compare_csv(DIAGNOSTIC_FILE, self.old, self.new)['status']

    def test_expected_count(self):
        self.assertEqual(sum(len(v) for v in EXPECTED.values()), 37)

    def test_strict(self):
        self.assertEqual(compare_csv(DIAGNOSTIC_FILE, self.old, self.old)['status'], 'match')

    def test_historical_diagnostic_snapshot(self):
        report = compare_csv(DIAGNOSTIC_FILE, self.old, ROOT/'R3/reproduced_primary_results.csv')
        self.assertEqual(report['status'], 'match_with_documented_diagnostic_tolerance')

    def test_diagnostic_within_limit(self):
        self.a.loc[self.idx,'spearman_weight'] += 4e-6
        self.assertEqual(self.check(self.a), 'match_with_documented_diagnostic_tolerance')

    def test_diagnostic_above_limit(self):
        self.a.loc[self.idx,'spearman_weight'] += 6e-6
        self.assertEqual(self.check(self.a), 'mismatch')

    def test_primary_metric_change_fails(self):
        self.a.loc[self.idx,'spearman_weight'] += 4e-6
        self.a.loc[self.idx,'MAE'] += 4e-6
        self.assertEqual(self.check(self.a), 'mismatch')

    def test_other_diagnostic_row_fails(self):
        self.a.loc[0,'spearman_weight'] += 4e-6
        self.assertEqual(self.check(self.a), 'mismatch')

    def test_missing_file_fails(self):
        self.assertEqual(compare_csv(DIAGNOSTIC_FILE, self.old, self.new)['status'], 'missing')

    def test_nonfinite_diagnostic_fails(self):
        self.a.loc[self.idx,'spearman_weight'] = float('nan')
        self.assertEqual(self.check(self.a), 'mismatch')

if __name__ == '__main__':
    unittest.main()
