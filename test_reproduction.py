"""Regression tests of strict verification and rank-diagnostic provenance."""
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

    def check(self, data):
        data.to_csv(self.new, index=False)
        return compare_csv(DIAGNOSTIC_FILE, self.old, self.new)['status']

    def test_expected_count(self):
        self.assertEqual(sum(len(v) for v in EXPECTED.values()), 37)

    def test_strict(self):
        self.assertEqual(self.check(self.a), 'match')

    def test_rank_diagnostic_change_fails(self):
        self.a.loc[0,'spearman_weight'] += 4e-6
        self.assertEqual(self.check(self.a), 'mismatch')

    def test_primary_metric_change_fails(self):
        self.a.loc[0,'MAE'] += 4e-6
        self.assertEqual(self.check(self.a), 'mismatch')

    def test_missing_file_fails(self):
        self.assertEqual(compare_csv(DIAGNOSTIC_FILE, self.old, self.new)['status'], 'missing')

    def test_nonfinite_diagnostic_fails(self):
        self.a.loc[0,'spearman_weight'] = float('nan')
        self.assertEqual(self.check(self.a), 'mismatch')

    def test_missing_row_fails(self):
        self.assertEqual(self.check(self.a.iloc[1:]), 'mismatch')

    def test_primary_results_preserved(self):
        original = pd.read_csv(ROOT/'R3/original_primary_results.csv')
        cols = ['spearman_count','spearman_weight']
        pd.testing.assert_frame_equal(self.a.drop(columns=cols), original.drop(columns=cols), check_exact=True)

    def test_stabilized_diagnostics(self):
        keys = ['test','scenario','method']
        cols = ['spearman_count','spearman_weight']
        evidence = pd.read_csv(ROOT/'R3/rank_diagnostics.csv')
        a = evidence[evidence.decimals==10].set_index(keys)[cols].sort_index()
        b = evidence[evidence.decimals==12].set_index(keys)[cols].sort_index()
        pd.testing.assert_frame_equal(a,b,check_exact=True)
        pd.testing.assert_frame_equal(a,self.a.set_index(keys)[cols].sort_index(),check_exact=True)

if __name__ == '__main__':
    unittest.main()
