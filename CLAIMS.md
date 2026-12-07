# Claims

Every sentence and number for the site or the email. Machine copy: claims.json.

- C1. On the mixed family, per-block predictor selection coded fewer bytes than the per-field control on 30 of 30 fields at NRMSE 1e-5, with a mean saving of 4.2% (95% interval 4.05% to 4.35%). Evidence: results/analysis-eval-1.json /primary/mixed; results/eval-1-validation.json; results/rerun.json.
- C2. The blocks that chose no prediction matched the noisy half of the volume with a mean agreement of 1.0 over 30 fields. Evidence: results/analysis-eval-1.json /primary/agreement_mean.
- C3. On the smooth family the mean saving was -0.02%, inside the 0.5% tie margin, with 0 of 30 fields above zero. Evidence: results/analysis-eval-1.json /primary/smooth.
- C4. Mixed family savings at the other targets were 5.75% at NRMSE 1e-4 and 3.31% at 1e-6, 30 of 30 fields above zero at each. Evidence: results/analysis-eval-1.json /secondary.
- C5. LBRC beat the PCA stand-in for GAE by 3.0% to 7.0% on all 6 family and target cells; the paper reports 30% to 60% against the real GAE, so the ordering matches and the size does not. Evidence: results/analysis-eval-1.json /lbrc_over_pca; BASELINE_FIDELITY.md.
- C6. 0 of 180 rows had a block over its NRMSE target. Evidence: results/analysis-eval-1.json /target_violations.
- C7. An independent validator passed 16 of 16 checks and rejected 6 of 6 planted corruptions; a clean rerun gave all 180 rows identical. Evidence: results/eval-1-validation.json; results/rerun.json.
- C8. Verdict under the sealed rules: mechanism supported, on synthetic 64 by 64 by 64 fields only. Evidence: results/analysis-eval-1.json /verdict; PROTOCOL.md.
