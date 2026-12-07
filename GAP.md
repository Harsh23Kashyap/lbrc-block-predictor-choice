# Gap

## Demonstrated

arXiv 2606.05389v2 shows that, on top of a shared CAESAR-V learned base reconstruction, coding the residual with a training-free 3D Lorenzo coder (LBRC) gives 30 to 60% higher compression ratio than the GAE SVD-basis residual correction at block-level NRMSE targets 1e-6 to 1e-4, on 3 float32 collections of about 1 GB each (E3SM, JHTDB, ERA5). A learned bias predictor (NGLR) adds 10 to 40% over LBRC. Assumptions: the residual of a learned base still carries local spatial correlation, error is range-normalized RMSE per block (not pointwise), and NGLR training cost is not counted in CR.

## Reproducible here

The LBRC coder is fully specified (Eqs. 5 to 7) and runs in NumPy on CPU. Reproducible here: the LBRC versus basis-correction ordering on synthetic fields with a training-free base, with a PCA patch coder standing in for GAE. Not reproducible here: CAESAR-V, NGLR (GPU training), the paper's data (account-gated), and the exact GAE coefficient coding (not described in this paper).

## Weakness

LBRC applies one fixed 7-term Lorenzo stencil to every block. On a decorrelated residual the stencil adds the noise of 7 neighbors to each sample: for independent integer noise of variance s, the Lorenzo output has variance 8s, so the stream to be entropy coded gets wider, not narrower. The paper names this limit itself (ERA5 at 1e-6, "an intrinsic limit of any local predictor on a decorrelated residual") but does not test whether a per-block switch away from the stencil removes the loss. A learned base usually leaves residuals whose correlation varies across space (smooth where the model fits, noisy at fronts), so the loss can occur on some blocks of a field and not others.

## Prior work

SZ-family compressors already choose between predictors per block (for example SZ2 picks Lorenzo or linear regression per block, and SZ3 supports interpolation and Lorenzo predictors; this is recalled from those projects' papers and not re-checked at quick depth). The idea of predictor selection is therefore not new for raw data. What the paper does not test is selection inside the learned-residual coder, where the base has removed the smooth part that Lorenzo usually exploits. No literature search was run at quick depth.

## Outcomes

- Useful: per-block choice between Lorenzo and no prediction saves bytes on fields that mix correlated and decorrelated regions, beyond the best single choice per field, and the blocks that switch are the decorrelated ones.
- Tie: savings within plus or minus 0.5% of bytes; the per-field choice already captures what there is.
- Failure: no saving, or the switching blocks do not match the decorrelated region (the mechanism is not what drives the result).
