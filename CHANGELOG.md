# Changelog

## 1.0.0-rc1
- Preserve original experiments and archived numerical results.
- Add unified runner with dataset hash and strict CSV verification.
- Add descriptive complete/partial selection comparison, known/new Post_ID errors and paired cluster comparisons.
- Revise conceptual architecture to include measured-parameter checks.
- Document the two small rank-correlation diagnostic discrepancies observed in the reproduction run.

### Verification maintenance (private staging)
- Require all 37 expected tables; missing archived or generated outputs fail verification.
- Keep strict comparison tolerances except for two explicitly identified Spearman diagnostics, with an absolute tolerance of 5e-6 and exact differences logged.
- Add nine regression tests of the verifier. No changes to scientific algorithms or archived numerical results.

### Rank-diagnostic stabilization (private staging)
- Colab reproduced 36 of 37 tables; the remaining mismatch was confined to the auxiliary Spearman columns.
- Identical local and Colab diagnostics at 8, 10 and 12 decimal places support rounding Spearman inputs to 10 places only. Recalculate those two archived columns from the matching evidence, preserving the original table and diagnostic protocol.
- Remove the special diagnostic exception; require strict numerical agreement on all 37 tables. Primary scientific results and other archived numerical fields are unchanged. A new full Colab verification is required.
