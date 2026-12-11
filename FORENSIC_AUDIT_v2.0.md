# Forensic Audit of Paper A (`v2.1` Artisan Preprint — Post-Astra Rework + Multi-LLM Calibration)

**Result:** **ALL ASSERTIONS PASSED** (`0` numeric discrepancies, `0` prose lint issues, `0` raw-text or path leaks, `0` missing TeX characters, `0` uncited references, `16/16` A4 pages verified).

## 1. Funnel, Denominators, and Live Cross-File Reconciliation
- **Forum archive funnel:** `3,184,300` enumerated and validly dated entries across `389` windows (`4,894,752,768` decompressed tar-member bytes) minus `37` duplicates, `4` missing/overlength bodies, and `589,075` no-Han entries = **`2,595,184`** analyzed replies (`52,591,248` tokens across `2016–2022`).
- **Spoken ASR funnel:** `1,024,113` segments across `755` Parquet shards minus `3,735` no-Han entries = **`1,020,378`** analyzed segments (`96,713,108` tokens).
- **Lexicon, eligibility & Stage-2 parity:** `776` observed English forms (`29` of `805` reviewed inventory items unobserved; `4` items zero-frame eligible) across `1,134` item–frame rows; `7/7` five-action-eligible words observed (`4/7` with `>= 5` pooled hits per frame); *check* explicitly marked `Ineligible` for `classifier_noun`. Stage-2 CSV row counts reconciled (`16,978` classifier rows, `1,100` aspect rows across `201` reviewed verbs / `177` nonzero verbs, `661` degree rows).
- **Blind 3-family automated LLM adjudication (`350` items):** Verified `292/294 = 99.32%` balanced-packet valid bilingual insertions (95% Wilson CI `[97.55%, 99.81%]`; `98.14%` 14-cell hit-weighted; `291/293 = 99.32%` excluding rubric-overlap `PA-001`), `289/294 = 98.30%` unanimous, `279/294 = 94.90%` blind exact syntactic frame match (`278/293 = 94.88%` ex-`PA-001`), all-350 Fleiss kappa = `0.811` (`Tencent Hy4 Flash`, `DeepSeek v4.1 Flash`, `Claude Haiku 5.5`), positive-only mean pairwise raw agreement `99.09%`, duplicate ASR check (`PA-014`/`PA-202`), and `56`-item rejected breakdown (`28/28` in-vocab valid vs. `16/28` OOV non-switches), explicitly labeled automated calibration pending blind human annotation.
- **Classifier, sensitivity & peak recomputations:** Verified generic *個* (`73.15%` forum vs. `76.95%` spoken), plural/mass *啲* (`7.31%` vs. `13.53%`), 15 sortal classifiers (`19.55%` vs. `9.52%`), singular sortal share (`78.91%` vs. `88.99%`), **462-common-noun pooled-frequency-weighted share (`79.01%` vs. `88.14%`, `75,289` tokens) AND equal noun-vote weighted share (`75.94%` vs. `90.62%`, `462` nouns)**, *post* counts (`11,304 / 12,370 = 91.4%` classifier rate; `10,465 / 11,304 = 92.6%` *個*, or `84.6%` of all *post* hits; `335` *post 過/咗*), *game* counts (`3,205 / 4,050 = 79.1%` *隻*, `2,637` whole-forum, `1,282` on `遊戲台`), *link* (`2,045 / 2,289 = 89.3%` *條*), leave-*keep*-out contingency (`χ²(700) = 14,434.24`, Cramér's `V = 0.532`), 5-yr discourse tag (`q = 0.1167`), fixed-11-board (`q = 0.0375` tags, `q = 0.0375` verb-aspect), residual discourse tags ex-*ok/btw* (`1,333` spoken vs. `527` forum, `1.38x`), live-recomputed 4-year median peaks (`panel 17.12x`, `gear 8.06x`, `ban 7.59x`, `deal 4.12x`, `gym 5.84x`, `hall 7.56x`, `code 6.84x`), and upgraded `350`-item stratified validation packet (`294` positive balanced across `2016–2022` & `21` spoken strata + `56` rejected mixed-language contexts, human scoring pending).

## 2. Prose Lint, Privacy Hygiene, Packaging, and Citation Audit
- **Prose lint:** `0` banned phrases, `0` dramatic em-dashes (`—`), `0` prose colons, `0` prose semicolons across body paragraphs and captions.
- **Word budget:** Abstract = `239` words (`<= 245` cap); full manuscript = `8,814` whitespace-delimited words.
- **Zero-raw-text & path hygiene:** `0` raw LIHKG/ASR quotes, `0` local drive paths, `0` internal audit filenames, `0` user handles across public markdown, CSVs, JSONs, and PDF; `paper_v2_house.tex` uses relative `figs_house/` paths (`0` absolute local paths); `paper_v2_house.html` moved out of top-level `v2_artisan/` into `_prev_html_v2/`.
- **Public aggregate release vs. private local-only files:** Public release comprises `hk_codeswitch_diachronic_v2.0.md`, `paper_v2_house.tex`, `figs_house/`, `linguistic_highlights_v2.json`, `morphosyntax_deep_v2.json`, `llm_precision_audit_summary_v2.json`, and the aggregate Table 9 data files (`hk_codeswitch_diachronic_lexicon_v1.csv`, `diachronic_summary_v1.json`, `classifier_selection_v2.csv`, `aspect_aktionsart_v2.csv`, `degree_intensifier_v2.csv`, `morphosyntax_deep_v2.json`, `llm_precision_audit_summary_v2.json`). Strictly local-only files excluded from public release: `internal precision-audit snippet folder`, `paper_v2_house.log`, launch/sampling scripts, and `_prev_*` backup directories.
- **References & pointers:** All `9` tables (`Table 1`–`Table 9`) and `6` figures (`Figure 1`–`Figure 6`) appear in strict sequential order; all `22` reference entries (including Zhang et al. 2025, `10.18653/v1/2025.blackboxnlp-1.20`) are alphabetically ordered and cited 1-to-1 in body text, with Chan corrected to `13(2), 167–196 (2022)`, `Yiu, N. (2020)` verified against `2020.lrec-1.503`, `Xiang et al. (2022)` verified as `16–21`, and `Luke (1998)` verified as `145–160`.

## 3. PDF Build & Page-Level Verification (`Pang_hk_codeswitch_diachronic_preprint_v2.0.pdf`)
- **Agreement:** PyMuPDF and pypdf both report **`16` A4 pages** (`1,554,381` bytes) with **`6` embedded 300-DPI PNG figures**, `LMRoman` fonts verified, `0` missing characters in `paper_v2_house.log`, `0` blank pages, and `0` stale strings.

| Page | Non-whitespace Characters | Embedded Figures |
| ---: | ---: | ---: |
| 1 | 3,230 | 0 |
| 2 | 3,191 | 0 |
| 3 | 3,361 | 0 |
| 4 | 3,307 | 0 |
| 5 | 2,779 | 0 |
| 6 | 3,757 | 0 |
| 7 | 2,257 | 1 |
| 8 | 3,019 | 0 |
| 9 | 1,734 | 1 |
| 10 | 2,490 | 1 |
| 11 | 1,409 | 2 |
| 12 | 2,437 | 1 |
| 13 | 3,344 | 0 |
| 14 | 3,194 | 0 |
| 15 | 3,255 | 0 |
| 16 | 1,923 | 0 |

## 4. Verified Deliverable SHA-256 Digests

| Deliverable | SHA-256 |
| --- | --- |
| `hk_codeswitch_diachronic_v2.0.md` | `360d135b385ba599b5b4f3d9eeb0bc10d6b0a251cf254fe555fbfcd30fd12261` |
| `Pang_hk_codeswitch_diachronic_preprint_v2.0.pdf` | `a4945302dfe8d70950a476a9f7f5ac134fc90bebf85a065ae2328696e4768885` |
| `paper_v2_house.tex` | `77716231e834859f4f5fcc333010bc50081c63dde23d75ed57a9f08cb4fe55fa` |
| `build_v2_paper.py` | `f9d40bccf603692c326c2970935c4325a43b65521d9057f9db49d28504c833d8` |
| `build_v2_pdf.py` | `e875f3a9c4c06055d6b3de0d749ebe6529a058036664fee9d445702b02ce5ea3` |
| `build_house_figs_a.py` | `a1adda375610bbaabb67424872db19d9b52cd6272914214b83cb95062160c780` |
| `mine_linguistic_highlights_v2.py` | `c77cffc95ab5c09c036d19ddeec924a01d65f68a923c060fd80a19317a9469af` |
| `analyze_morphosyntax_v2.py` | `13daa42ee0431dced0993f49a544d5694220ad4646cc2c63ee0e06cf9fba008a` |
| `classifier_selection_v2.csv` | `2fed44741133062600fe26d695febd384e14a4648f1bba05922b23275fe111ab` |
| `aspect_aktionsart_v2.csv` | `84691be8d80bcca8679c20fb2804f67257f375d47ed9559535c7d04b50a12791` |
| `degree_intensifier_v2.csv` | `111544813d7e05f7b84fce4b812ca709422b50d0728dac1b5c8d08f231765ce3` |
| `morphosyntax_deep_v2.json` | `77d8cf465f5db380bb3303c6eb5606a9e4d7bd5daf3173fc9a05d4693ea08edf` |
| `linguistic_highlights_v2.json` | `1d14b6a1b0555d539e1f908a1124da778740f3b0e4d31b1ac37d642f752d53e1` |
| `llm_precision_audit_summary_v2.json` | `d430275e04920716c9bd2e094e55eed40e544b96d8121782ccbc7c9b92e54ad8` |
| `table_llm_precision_v2.csv` | `65b493e9ede4704e6d33bbe0aab81c0d22fea5e4f1d53a7ee8a8a2db099aa6f3` |
| `figs_house/fig5_classifier_specificity.png` | `28dd7e1b302be672234492200fc59ea1843c1b0f274a54d8e2d02e2bc188bb0d` |
| `figs_house/fig6_aspect_aktionsart_matrix.png` | `14be9541e9f38a83773ed9fb59c5d29192d6ec1a32cbc38c1f42d08a06433006` |
