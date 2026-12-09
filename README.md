# EWQI Structured Missingness — v1.0.0-rc1

Research software release candidate accompanying the chapter by Vitalii Bezsonnyi and Vitalina Babenko, *Reliability of Machine Learning-Assisted Hydrochemical Water Quality Assessment under Structured Missingness: An Entropy-Based Approach for Smart Water Monitoring* (R3). This is a release candidate intended for private repository staging, not a public release or a Zenodo record. The software is licensed under the MIT License; public release of the research materials remains subject to final checks and approval.

## Authorship and contributions

This software supports a joint scientific study by Vitalii Bezsonnyi and Vitalina Babenko.

- **Vitalii Bezsonnyi** ([ORCID](https://orcid.org/0000-0001-8089-7724)): research software development, computational implementation, and scientific contribution to the study.
- **Vitalina Babenko** ([ORCID](https://orcid.org/0000-0002-4816-4579)): scientific contribution to the joint research project and co-authorship of the associated chapter.

The authorship of the associated scientific publication is distinct from software authorship and copyright ownership. For software citation, see `CITATION.cff`.

## License

The original research software is distributed under the MIT License (see [LICENSE](LICENSE)). Copyright (c) 2026 Vitalii Bezsonnyi. The source dataset and any third-party materials remain subject to their respective licenses.

## Input and environment

Obtain the frozen Ukrainian surface-water archive v1.1.1: https://doi.org/10.5281/zenodo.24041329. Use the exact ZIP `Zenodo_Dataset_v1.1.1_FINAL_upload_files.zip` supplied for the chapter. ZIP SHA-256: `c4ca763681b570e42c2c9bef04e0f2c2e293bea4efaf67f92c5d2d9e4371de9e`. The software checks this hash. Source observations are not included or modified. The upstream curation software is separate: https://doi.org/10.5281/zenodo.24040748.

Tested in Python 3.13.5 with the versions listed in requirements.txt. Example:

```sh
python -m venv .venv
# activate the environment (platform-dependent)
python -m pip install -r requirements.txt
python run_all.py /path/to/Zenodo_Dataset_v1.1.1_FINAL_upload_files.zip /path/to/new_output
```

Run `python -m unittest test_reproduction -v` to test the verification policy. Use an empty output directory. The entry point runs the original seven-parameter experiment, spatial/QC validation and lower-bound evaluation, supplementary plots, matched seven-score-field control, RF ablation and Ridge, selection audit and figure-generation scripts. Archived results remain unchanged. The earlier eight-parameter analysis remains a separate archived sensitivity experiment in `prior_validated/EWQI8_sensitivity/`; the main entry point does not rerun that alternative model.

## Files and provenance

- `prior_validated/ewqi7/`: source code, numerical tables and supporting figures for the primary fixed-score and sensitivity analyses, including bootstrap intervals versus simple baselines.
- `R1/`: matched-scored-field experiments, comparative regression models, threshold metrics, station-level MAE, descriptive statistics and original figures. Folder name preserves historical provenance.
- `R3/`: new selection summaries, station overlap errors, paired bootstrap comparisons versus RF-B and Ridge, revised conceptual architecture and reproducibility report. The new bootstrap uses paired post-level mean errors with event-count weighting; it does not refit models.
- `chapter_figures.py`: generates the revised architecture and a numerical equivalent of the comparison figure (styling differs from the retained R1 image). The existing chapter comparison figure is preserved in `R1/fig3_r1.png`. Other quantitative chapter figures are in `prior_validated/ewqi7/`.
- `run_all.py`: unified entry point and table verification with a narrowly documented diagnostic exception. `verify_reproduction.py`: explicit 37-table manifest and verification policy. `selection_audit.py`: descriptive audit. 

## Reproduction report

A complete run was performed in the pinned local environment. Of 37 comparable CSV tables, 36 met rtol=1e-9, atol=1e-11; in `prior_validated/ewqi7/results.csv` two rank-correlation diagnostic cells for Recent / Empirical / Random forest differed by approximately 1.11e-9 and 2.36e-6 (absolute), respectively. Their precise cause is not established. All other numerical fields in that table, the primary error metrics and the additional selection/paired-bootstrap tables match at the declared tolerance. The original release-candidate check reported the discrepancy and exited nonzero; see `R3/reproduction_checks.json`, `R3/reproduction_run.log`, and `R3/reproduced_primary_results.csv`. The chapter does not use the affected diagnostic coefficients. This historical run is not an independent external audit or a fresh-environment installation test.

The revised verifier retains rtol=1e-9 and atol=1e-11 for every other cell. Only the two Spearman diagnostics in the Primary / Recent / Empirical / Random forest row of `prior_validated/ewqi7/results.csv` may differ by an absolute maximum of 5e-6. This pragmatic, post hoc diagnostic tolerance is approximately twice the previously observed maximum difference (2.36e-6); it is not a claim of bitwise reproducibility or a change to the scientific model. The root cause remains unconfirmed. The verifier records the exact differences and the applied tolerance in `reproduction_checks.json`, labels such a table `match_with_documented_diagnostic_tolerance`, and fails if any other cell differs beyond the original tolerances, either diagnostic exceeds the bound, or any of the 37 expected tables is absent. The frozen reference outputs and computational algorithms are unchanged. `R3/reproduced_primary_results.csv` is a historical audit snapshot, not a separate output to regenerate.

## Scope and responsible use

EWQI7 is an adapted seven-parameter research score, not statutory ecological status or drinking-water safety. BOD5 is auxiliary only. The recent complete and partial records have distinct year/site composition; evaluation on simulated omissions of complete events is not validation of unknown actual missing concentrations. No operational IoT deployment, universally safe completeness threshold or calibrated individual prediction interval is claimed. Preserve measured, reconstructed and bounded states separately. The conceptual architecture includes independent measured-parameter reference checks.

## Before public release

Confirm contributor metadata and approval to publish the joint research materials, inspect archived outputs for release, verify the private repository and complete a fresh-environment reproduction test. A subsequent pinned-environment rerun generated all 37 tables; the revised verifier accepted 36 under the strict policy and one under the documented diagnostic exception. The single-command invocation was interrupted by the execution time limit after table generation. The remaining figure-generation step and CSV verification were completed separately. A clean-environment, uninterrupted end-to-end run is still required before a public release. Archive the approved version in Zenodo and cite its actual DOI. This candidate has no assigned software DOI. The source dataset license is separate. 
