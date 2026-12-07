# Paper selection

Speed-first shortlist of 2 candidates, both from the professor's recent arXiv output (listed through OpenAlex author A5059870257, University of Florida, checked 2026-12-02). The first candidate passes the feasibility gate, so no further papers were examined.

## Candidate 1: Residual Modeling for High-Fidelity Learned Compression of Scientific Data

- Venue and year: arXiv:2606.05389, v2 of 13 Aug 2026 (OpenAlex lists it as IEEE eScience 2026)
- Authors: Liangji Zhu, Sanjay Ranka, Anand Rangarajan (professor is last author of 3); all three give the University of Florida CISE address on page 1
- Open access: https://arxiv.org/abs/2606.05389 (arXiv non-exclusive distribution license 1.0)
- Code: none released. The arXiv page, the paper text and a web search found no repository. The paper's LBRC coder is training-free and fully specified in Section III-B (Eqs. 5 to 7), so it can be reimplemented from the text.
- Data: E3SM, JHTDB and ERA5, 1 GB each (Table I). JHTDB needs an access token and ERA5 needs a Copernicus account, so the paper's exact data is not used. Plan: synthetic Gaussian random fields with power-law spectra generated in NumPy with fixed seeds (no license issue), at a size where the residual still carries local structure.

Feasibility gate:

| Check | Result |
|---|---|
| Authorship | Pass: professor is a co-author with UF affiliation |
| Access | Pass: open PDF on arXiv |
| Artifact | Partial: no released code; LBRC is reimplementable in NumPy from Section III-B; the GAE baseline is replaced by a per-block PCA residual correction (the CAESAR-style post-processing the paper describes in Sections I and II), which is a stated deviation |
| Data | Pass with substitution: synthetic fields; paper data needs accounts |
| Compute fit | Pass: NumPy plus a stdlib entropy coder (zlib or lzma) on a few 64 by 64 by 64 float32 fields; estimated under 5 minutes per run on CPU, about 10 minutes with the clean rerun. The learned CAESAR-V base model (GPU training) is replaced by a training-free base reconstruction (block-mean or low-rank), so NGLR is out of scope |
| Scale | Pass: the claim (local Lorenzo coding of the residual beats per-block basis correction, with the gap widening as NRMSE tightens from 1e-4 to 1e-6) is a property of the residual coder and should show on small blocks |

Substance scores: scientific value 22/30, centrality 22/25, headroom 14/20, scale invariance 11/15, application and fit 8/10. Total 77/100.

## Candidate 2: Attention Based Machine Learning Methods for Data Reduction with Guaranteed Error Bounds

- Venue and year: arXiv:2409.05357 (submitted 9 Sep 2024), IEEE BigData 2024
- Authors: Xiao Li, Jaemoon Lee, Anand Rangarajan, Sanjay Ranka (professor is third of 4)
- Open access: https://arxiv.org/abs/2409.05357 (arXiv non-exclusive distribution license 1.0)
- Code: none found on the arXiv page
- Data: large CFD and climate simulation tensors (per the abstract)

Feasibility gate: authorship pass, access pass, artifact fail (no code; the result depends on training an attention-based hyper-block autoencoder), compute fit fail (training on large simulation data does not fit a 15-minute CPU run), scale uncertain. Not scored further.

## Chosen paper

Chosen paper: Candidate 1, "Residual Modeling for High-Fidelity Learned Compression of Scientific Data" (arXiv:2606.05389v2). It is the first candidate to pass the gate. Its central LBRC claim (CR over GAE up 30 to 60% at block-level NRMSE 1e-6 to 1e-4) rests on a training-free, deterministic coder that runs in NumPy on CPU. What is reproduced is the residual-coder comparison on a training-free base reconstruction, not the paper's CAESAR-V pipeline, and not NGLR; both deviations will be stated beside every result.
