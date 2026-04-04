---
language:
  - en
license: other
tags:
  - information-retrieval
  - trec
  - text-retrieval
  - ranking
  - syscred
pipeline_tag: text2text-generation
---

# TREC_AP_88-90 Model

## Model Summary

This repository contains resources related to experiments on the **TREC AP 88–90** newswire collection.  
It is intended for research in information retrieval and evaluation of models trained or tested on the AP 1988–1990 subset of TREC.

A snapshot of this work is archived on Zenodo with the DOI: **10.5281/zenodo.17917839**.  
Please refer to the Zenodo record for a citable, versioned release of the code and experimental setup.

## Intended Use

- Evaluation of retrieval models on the AP 88–90 collection.  
- Reproducibility of experiments for IR research.  
- Analysis of ranking performance and credibility-related experiments (SysCRED context).

This repository is **not** a redistribution of the original Associated Press documents.  
Users must obtain the AP 88–90 collection from the official TREC/NIST source and comply with their license.

## Training Data

The experiments are based on the **TREC AP 88–90** newswire data.  
All copyrights for the underlying texts remain with the original rights holders (Associated Press / TREC).

## Files

This repository may contain:

- Configuration files, scripts, and notebooks used for the experiments.  
- Trained models or precomputed indexes derived from the AP 88–90 corpus (without redistributing the raw documents).

## Citation

If you use this repository or the associated Zenodo archive in academic work, please cite:

```bibtex
@dataset{loyer_trec_ap_88_90_zenodo,
  author       = {Dominique Loyer},
  title        = {TREC\_AP\_88-90 Resources},
  year         = {2025},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.17917839},
  url          = {https://doi.org/10.5281/zenodo.17917839}
}
```

## Limitations

- The original AP documents are not included here.  
- Usage is restricted to research and evaluation purposes.