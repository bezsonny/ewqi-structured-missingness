"""Verify the 37 explicitly expected CSV outputs against frozen research results.

Only two previously documented Spearman diagnostic cells have an absolute
exception (5e-6). No primary error metric or other cell uses that exception.
Missing files, non-finite exceptional values and other differences fail.
"""
from pathlib import Path
import math
import pandas as pd

RTOL = 1e-9
ATOL = 1e-11
DIAGNOSTIC_ATOL = 5e-6
DIAGNOSTIC_FILE = 'prior_validated/ewqi7/results.csv'
DIAGNOSTIC_COLUMNS = ('spearman_count', 'spearman_weight')
EXPECTED = {'prior_validated/ewqi7': ['cluster_bootstrap.csv', 'coverage.csv', 'coverage7.csv', 'empirical_masks.csv', 'lower_bound_actual_partial.csv', 'lower_bound_actual_summary.csv', 'lower_bound_simulation.csv', 'parameter_errors.csv', 'reference_values.csv', 'results.csv', 'risk_coverage.csv', 'sample_sizes.csv', 'single_parameter_omission.csv', 'validation_extension.csv', 'weighted_coverage_errors.csv', 'weights.csv'], 'R1': ['band_counts.csv', 'correlation_Historical.csv', 'correlation_Recent.csv', 'correlation_Train.csv', 'correlation_Transition.csv', 'distributions.csv', 'performance.csv', 'permutation_sensitivity.csv', 'post_errors.csv', 'threshold_metrics.csv', 'urban_Kharkiv_river_names.csv', 'urban_Lopan_names.csv', 'urban_Udy_names.csv', 'urban_city_named_posts.csv', 'urban_name_screen.csv', 'weight_reference_sensitivity.csv'], 'R3': ['additional_bootstrap.csv', 'post_overlap_errors.csv', 'recent_by_post.csv', 'recent_by_year.csv', 'recent_selection.csv']}


def strict_equal(old, new):
    pd.testing.assert_frame_equal(old, new, check_exact=False, rtol=RTOL,
                                  atol=ATOL, check_dtype=False)


def compare_csv(relative, old, new):
    report = {'file': relative}
    if not old.is_file() or not new.is_file():
        return {**report, 'status': 'missing', 'archive_present': old.is_file(),
                'generated_present': new.is_file()}
    try:
        a, b = pd.read_csv(old), pd.read_csv(new)
        try:
            strict_equal(a, b)
            return {**report, 'status': 'match'}
        except AssertionError:
            if relative != DIAGNOSTIC_FILE:
                raise
        # Do not allow shape, index, column, or row-identity discrepancies.
        if a.shape != b.shape or not a.columns.equals(b.columns) or not a.index.equals(b.index):
            raise AssertionError('Table structure differs')
        keys = {'configuration': 'Primary', 'test': 'Recent', 'scenario': 'Empirical',
                'method': 'Random forest'}
        mask_a = a[list(keys)].eq(pd.Series(keys)).all(axis=1)
        mask_b = b[list(keys)].eq(pd.Series(keys)).all(axis=1)
        if mask_a.sum() != 1 or not mask_a.equals(mask_b):
            raise AssertionError('Diagnostic row identity differs or is not unique')
        idx = a.index[mask_a][0]
        details = {}
        adjusted = b.copy()
        for col in DIAGNOSTIC_COLUMNS:
            before, after = float(a.at[idx, col]), float(b.at[idx, col])
            delta = abs(after - before)
            if not (math.isfinite(before) and math.isfinite(after) and delta <= DIAGNOSTIC_ATOL):
                raise AssertionError(f'{col}: diagnostic difference exceeds {DIAGNOSTIC_ATOL}')
            details[col] = {'archived': before, 'reproduced': after,
                            'absolute_difference': delta, 'absolute_tolerance': DIAGNOSTIC_ATOL}
            adjusted.at[idx, col] = a.at[idx, col]
        # The copy is used for comparison only; never overwrite the scientific output.
        strict_equal(a, adjusted)
        return {**report, 'status': 'match_with_documented_diagnostic_tolerance',
                'diagnostics': details}
    except Exception as exc:
        return {**report, 'status': 'mismatch', 'detail': str(exc)[:1500]}


def verify_tables(source, primary, main, extra):
    destinations = dict(zip(EXPECTED, (primary, main, extra)))
    return [compare_csv(f'{group}/{name}', Path(source)/group/name,
                        Path(destinations[group])/name)
            for group, names in EXPECTED.items() for name in names]
