# EWQI7 revised chapter R1 — computational supplement

Input: `Zenodo_Dataset_v1.1.1_FINAL_upload_files.zip` (Bezsonnyi, Zenodo DOI 10.5281/zenodo.24041329). The original input is not modified or duplicated in this archive. Use the exact frozen source archive.

Run: `python r1_experiment.py /path/to/Zenodo_Dataset_v1.1.1_FINAL_upload_files.zip /path/to/output`.
The earlier validated experiment is included in `prior_validated/` for reproduction of empirical-mask baseline bootstrap, concentration error, selective assessment, QC/spatial holdout and lower-bound results. Its earlier random scenario matched eight inputs rather than scored fields; R1 supersedes that comparison. Follow the earlier README for its run instructions.

R1 includes the scored-field matched control, the RF-A/B/C augmentation ablation, Ridge comparison, threshold confusion counts and rates, test reference distributions, band counts, post-specific error, Spearman matrices, permutation diagnostics and numerical sensitivity to equal weights and doubled nitrite reference. All masks are simulated on complete recorded events. The urban screen is name-based; broad river-name search can include references to the river in another station description; only the explicit city/upstream subset is used for the urban chapter example. No operational IoT observations, inferred chemical measurements, or independently validated ecological status are claimed. The two new figures are derived from R1 results and a conceptual architecture respectively.

The alternative nitrite reference is a numerical perturbation, not a verified regulatory threshold. The original full-input RF-C empirical scores match R1 to displayed precision. R1 model rankings vs Ridge and RF-A/B are descriptive. No individual calibrated prediction intervals or universal thresholds are claimed.

The manuscript author list and affiliations require author approval, as does the external text-similarity check (editorial limit 12%). New references were checked using bibliographic records and abstracts, not uniformly by complete full texts.
