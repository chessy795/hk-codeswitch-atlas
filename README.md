# English Insertions in Hong Kong Cantonese: A Diachronic Lexicon and Morphosyntactic Grammar Atlas of LIHKG Replies and Transcribed Speech (2016–2022)

- **Author:** Peter Pang ([ORCID 0009-0006-5503-0604](https://orcid.org/0009-0006-5503-0604))
- **Version:** v2.0 (2026-12-12) · **License:** CC BY 4.0
- **Zenodo Preprint & Bundle DOI:** [10.5281/zenodo.25097275](https://doi.org/10.5281/zenodo.25097275)
- **Hugging Face Dataset:** [https://huggingface.co/datasets/chessy795/hk-codeswitch-atlas](https://huggingface.co/datasets/chessy795/hk-codeswitch-atlas)
- **GitHub Repository:** [https://github.com/chessy795/hk-codeswitch-atlas](https://github.com/chessy795/hk-codeswitch-atlas)
- **Preprint PDF:** `Pang_hk_codeswitch_diachronic_preprint_v2.0.pdf`

## Summary
Zero-raw-text aggregate lexicon, morphosyntactic decompositions, analysis scripts, portable XeLaTeX source, and preprint PDF measuring exact surface matches from an 805-word English inventory across seven prioritized Cantonese grammatical frames in 2,595,184 LIHKG forum replies (2016–2022) and 1,020,378 Whisper spoken Cantonese segments. Documents lexicalized classifier specialization (隻 game 79.1%, 條 link 89.3%, 個 post 92.6%), plural 啲 vs. singular generic 個 (+3.80 pp raw flipping to -0.39 pp ex-game, yet stable spoken singular lead across all leave-one-out checks and 462 shared nouns), strong verb–aspect association (Cramér's V = 0.596), declining clause-edge discourse tags (adjusted q = 0.0028), and blind 3-model audit validity (99.32% unweighted, 98.14% hit-weighted, Fleiss kappa = 0.811).

## Repository & Archive Contents
- `Pang_hk_codeswitch_diachronic_preprint_v2.0.pdf`: Compiled preprint PDF
- `hk_codeswitch_diachronic_v2.0.md` & `paper_v2_house.tex`: Manuscript Markdown and portable XeLaTeX source
- `figs_house/`: Publication figures
### Data (`data/`)
- `data/hk_codeswitch_diachronic_lexicon_v1.csv`
- `data/diachronic_summary_v1.json`
- `data/classifier_selection_v2.csv`
- `data/aspect_aktionsart_v2.csv`
- `data/degree_intensifier_v2.csv`
- `data/table_llm_precision_v2.csv`
- `data/morphosyntax_deep_v2.json`
- `data/linguistic_highlights_v2.json`
- `data/llm_precision_audit_summary_v2.json`
- `data/references_verified_v2.json`

### Analysis & Audit Code (`code/`)
- `code/analyze_morphosyntax_v2.py`
- `code/verify_morphosyntax_v2.py`
- `code/mine_linguistic_highlights_v2.py`
- `code/build_house_figs_a.py`
- `code/build_v2_paper.py`
- `code/audit_v2.py`
- `code/slot_rules.py`

## Citation
```bibtex
@misc{pang2026hkcodeswitch,
  author = {Pang, Peter},
  title = {English Insertions in Hong Kong Cantonese: A Diachronic Lexicon and Morphosyntactic Grammar Atlas of LIHKG Replies and Transcribed Speech (2016–2022)},
  year = {2026},
  doi = {10.5281/zenodo.25097275},
  url = {https://doi.org/10.5281/zenodo.25097275}
}
```
