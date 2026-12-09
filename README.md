# EWQI Structured Missingness — v1.0.0

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25022051.svg)](https://doi.org/10.5281/zenodo.25022051)
Research software accompanying the chapter by Vitalii Bezsonnyi and Vitalina Babenko, *Reliability of Machine Learning-Assisted Hydrochemical Water Quality Assessment under Structured Missingness: An Entropy-Based Approach for Smart Water Monitoring*. Version 1.0.0 was published on 9 December 2026 and is archived in Zenodo at https://doi.org/10.5281/zenodo.25022051. The software is licensed under the MIT License.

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

Run `python -m unittest test_reproduction -v` to test the verification policy. Use an empty output directory. The entry point runs the original seven-parameter experiment, spatial/QC validation and lower-bound evaluation, supplementary plots, matched seven-score-field control, RF ablation and Ridge, selection audit and figure-generation scripts. Primary archived metrics remain unchanged; the two auxiliary Spearman columns are recalculated with stabilized rank inputs, preserving the original table separately. The earlier eight-parameter analysis remains a separate archived sensitivity experiment in `prior_validated/EWQI8_sensitivity/`; the main entry point does not rerun that alternative model.

## Files and provenance

- `prior_validated/ewqi7/`: source code, numerical tables and supporting figures for the primary fixed-score and sensitivity analyses, including bootstrap intervals versus simple baselines.
- `R1/`: matched-scored-field experiments, comparative regression models, threshold metrics, station-level MAE, descriptive statistics and original figures. Folder name preserves historical provenance.
- `R3/`: new selection summaries, station overlap errors, paired bootstrap comparisons versus RF-B and Ridge, revised conceptual architecture and reproducibility report. The new bootstrap uses paired post-level mean errors with event-count weighting; it does not refit models.
- `chapter_figures.py`: generates the revised architecture and a numerical equivalent of the comparison figure (styling differs from the retained R1 image). The existing chapter comparison figure is preserved in `R1/fig3_r1.png`. Other quantitative chapter figures are in `prior_validated/ewqi7/`.
- `run_all.py`: unified entry point and strict table verification. `verify_reproduction.py`: explicit 37-table manifest and verification policy. `selection_audit.py`: descriptive audit. 

## Reproduction report

A complete run was performed in the pinned local environment. Of 37 comparable CSV tables, 36 met rtol=1e-9, atol=1e-11; in `prior_validated/ewqi7/results.csv` two rank-correlation diagnostic cells for Recent / Empirical / Random forest differed by approximately 1.11e-9 and 2.36e-6 (absolute), respectively. Their precise cause is not established. All other numerical fields in that table, the primary error metrics and the additional selection/paired-bootstrap tables match at the declared tolerance. The original release-candidate check reported the discrepancy and exited nonzero; see `R3/reproduction_checks.json`, `R3/reproduction_run.log`, and `R3/reproduced_primary_results.csv`. The chapter does not use the affected diagnostic coefficients. This historical run is not an independent external audit or a fresh-environment installation test.

A fresh Google Colab run on 9 December 2026 generated all 37 tables (36 strict matches; one mismatch in auxiliary Spearman columns). The original diagnostic exception was insufficient; the run exited with code 1. A follow-up diagnostic experiment rounded both input arrays of each Spearman calculation to 8, 10 or 12 decimal places before ranking. The 54-row, 108-coefficient CSV was byte-identical in the local and Colab environments (SHA-256 `016e8e2f1c37fe10284b5edfcd168efc4748a31187a854762e8ccc2ead16c055`); the 10- and 12-place results were identical. The primary analysis now rounds Spearman inputs to 10 places only. This stabilizes rankings in the tested environments, without claiming a fully identified root cause or universal platform independence. Predictions, index values, primary metrics and other calculations are not rounded by this change. `prior_validated/ewqi7/results.csv` contains the recalculated diagnostic columns; every other cell is preserved. `R3/original_primary_results.csv` preserves the original unrounded diagnostic snapshot; `R3/rank_diagnostics.csv` records the shared diagnostic evidence and `R3/rank_diagnostics_protocol.json` records the change. `R3/reproduced_primary_results.csv` and earlier audit logs are historical snapshots, not new reference outputs. The verifier now uses rtol=1e-9 and atol=1e-11 for every cell of all 37 expected tables; no special diagnostic exception remains. The stabilized unified pipeline subsequently passed an uninterrupted Google Colab run on 9 December 2026: 95/95 repository checksums, 9/9 automated tests, and 37/37 CSV tables matched at the declared tolerances (exit code 0). The run generated 10 PNG and 10 SVG files. Figure generation was verified, not image-level identity. See `REPRODUCTION_REPORT.json` for the tested archive hash, dependency versions, and per-table checks. The full execution protocol is retained by the authors. The version 1.0.0 preparation changed only documentation and metadata, not scientific code or reference results. The final release package passed 96/96 SHA-256 checks before publication.

## Scope and responsible use

EWQI7 is an adapted seven-parameter research score, not statutory ecological status or drinking-water safety. BOD5 is auxiliary only. The recent complete and partial records have distinct year/site composition; evaluation on simulated omissions of complete events is not validation of unknown actual missing concentrations. No operational IoT deployment, universally safe completeness threshold or calibrated individual prediction interval is claimed. Preserve measured, reconstructed and bounded states separately. The conceptual architecture includes independent measured-parameter reference checks.

## Citation and archiving

Cite the archived version 1.0.0: V. Bezsonnyi, *EWQI Structured Missingness: Reproducible Research Software*, version 1.0.0, Zenodo, 9 December 2026, https://doi.org/10.5281/zenodo.25022051. The [GitHub release](https://github.com/bezsonny/ewqi-structured-missingness/releases/tag/v1.0.0) and [Zenodo archive](https://doi.org/10.5281/zenodo.25022051) preserve the published version. The concept DOI (https://doi.org/10.5281/zenodo.25022050) identifies all versions; use the version-specific DOI for reproducibility. Cite the associated scientific chapter separately. The source dataset license is separate. The DOI and citation updates in `main` do not alter the published tag or archived release.
