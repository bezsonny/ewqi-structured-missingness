"""Verify all 37 expected CSV outputs with one strict numerical policy."""
from pathlib import Path
import pandas as pd

RTOL = 1e-9
ATOL = 1e-11
DIAGNOSTIC_FILE = 'prior_validated/ewqi7/results.csv'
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
        strict_equal(pd.read_csv(old), pd.read_csv(new))
        return {**report, 'status': 'match'}
    except Exception as exc:
        return {**report, 'status': 'mismatch', 'detail': str(exc)[:1500]}


def verify_tables(source, primary, main, extra):
    destinations = dict(zip(EXPECTED, (primary, main, extra)))
    return [compare_csv(f'{group}/{name}', Path(source)/group/name,
                        Path(destinations[group])/name)
            for group, names in EXPECTED.items() for name in names]
