# src

- `codec.py`: the LBRC residual coder (Lorenzo stencil per 16 cubed block, uniform quantization to a block-level NRMSE target, LZMA2), the per-block predictor selection, and the PCA stand-in for GAE.
- `families.py`: the synthetic smooth and mixed Gaussian random fields (64 by 64 by 64) and the Fourier low-pass base.

Both files are sealed in `results/freeze.json`; do not edit them.
