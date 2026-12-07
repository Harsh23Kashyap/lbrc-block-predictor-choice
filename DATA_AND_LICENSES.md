# Data and licenses

## Data

- All fields are synthetic Gaussian random fields generated from NumPy seeds by `src/families.py` (evaluation seeds 0 to 29 per family; development seeds 1000 and 1001). No dataset is downloaded. Generated outputs in `results/` are released under the MIT license with the code.
- The paper's datasets (E3SM, JHTDB, ERA5) were not used.

## Paper

- arXiv 2606.05389v2, under the arXiv non-exclusive distribution license 1.0. The PDF is kept out of the public release; only short factual statements and figures quoted with their location are used.

## Software

| Package | Version | License | Use |
|---|---|---|---|
| numpy | 2.3.5 | BSD 3-Clause | coder and field generation |
| pytest | 8.4.2 | MIT | tests only |
| vite | 7.3.8 | MIT | website build only, not shipped |
| typescript | 5.9.3 | Apache 2.0 | website build only, not shipped |

Our code: MIT (`LICENSE`). No dependency requires a different license.
