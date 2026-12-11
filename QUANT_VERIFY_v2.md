# Quant verification v2

## Coverage and parity

| Source | Members or shards | Windows | Window bytes | Scanned | Analyzed | Tokens | Bootstrap clusters |
|---|---:|---:|---:|---:|---:|---:|---:|
| forum_archive_1 | 36 | 207 | 2,604,662,784 | 1,904,217 | 1,569,091 | 31,935,333 | 207 |
| forum_archive_2 | 21 | 182 | 2,290,089,984 | 1,280,083 | 1,026,093 | 20,655,915 | 182 |
| spoken_shards | 755 | 0 | 0 | 1,024,113 | 1,020,378 | 96,713,108 | 755 |

| Slot | Forum scan | Forum v1 | Spoken scan | Spoken v1 | Combined | Δ forum | Δ spoken |
|---|---:|---:|---:|---:|---:|---:|---:|
| classifier_noun | 35,178 | 35,178 | 49,795 | 49,795 | 84,973 | 0 | 0 |
| verb_aspect | 7,616 | 7,616 | 12,196 | 12,196 | 19,812 | 0 | 0 |
| degree_adjective | 3,210 | 3,210 | 5,798 | 5,798 | 9,008 | 0 | 0 |

v1 checks passed for 21 annual slot totals, 696 board-year slot totals and 7,227 counts across 803 lemma–slot profiles. Flow counters, token exposures and cluster marker sums have zero discrepancies.

## Register contrasts

The forum strata resample 207 and 182 nonempty source windows independently. Speech resamples 755 shards. Each draw uses the original stratum size, includes zero-hit clusters and pools hit counts before division. All 2,000 draws share seed 17427 (NumPy PCG64). Intervals use linear 2.5th and 97.5th percentiles. Log odds use natural logs and add 0.5 to each yes/no count after pooling.

| Outcome and scale | Forum hits / eligible | Spoken hits / eligible | Spoken − forum | 95% CI |
|---|---:|---:|---:|---:|
| 個, percentage points | 25,732 / 35,178 | 38,315 / 49,795 | +3.7975 | [+2.4845, +5.0204] |
| 咗, log odds | 2,235 / 7,616 | 5,416 / 12,196 | +0.6539 | [+0.5703, +0.7333] |
| 緊, log odds | 447 / 7,616 | 305 / 12,196 | -0.8877 | [-1.0461, -0.7439] |
| 過, log odds | 1,219 / 7,616 | 668 / 12,196 | -1.1901 | [-1.3111, -1.0759] |
| 住, log odds | 2,987 / 7,616 | 5,202 / 12,196 | +0.1420 | [+0.0643, +0.2266] |
| 晒/曬, log odds | 728 / 7,616 | 605 / 12,196 | -0.7054 | [-0.8316, -0.5761] |
| Vernacular vs. neutral/formal, log odds | 621 / 2,497 | 737 / 4,610 | -0.5536 | [-0.6774, -0.4314] |

Independent replay from anonymous JSON cluster vectors and CSV marginal counts checked 7 estimates and 14 interval endpoints. Maximum absolute difference on native scales was 0.

## Forum years

| Year | Months covered | Classifier hits | 個 | 個 share | Aspect hits | Degree hits | Vernacular | Neutral/formal | Other | Vernacular / named |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2016 | 2 | 713 | 552 | 77.42% | 110 | 67 | 10 | 41 | 16 | 19.61% |
| 2017 | 12 | 6606 | 4799 | 72.65% | 1228 | 631 | 108 | 402 | 121 | 21.18% |
| 2018 | 12 | 5326 | 3860 | 72.47% | 1102 | 534 | 96 | 328 | 110 | 22.64% |
| 2019 | 12 | 8403 | 6393 | 76.08% | 1848 | 580 | 118 | 331 | 131 | 26.28% |
| 2020 | 12 | 6973 | 5008 | 71.82% | 1646 | 645 | 128 | 361 | 156 | 26.18% |
| 2021 | 12 | 6659 | 4753 | 71.38% | 1608 | 718 | 156 | 393 | 169 | 28.42% |
| 2022 | 2 | 498 | 367 | 73.69% | 74 | 35 | 5 | 20 | 10 | 20.00% |

| Annual measure | Sen slope / year | Mann–Kendall S | Exact two-sided p |
|---|---:|---:|---:|
| ge_share | -0.003659 | -9 | 0.238889 |
| vernacular_share_named | +0.015686 | +9 | 0.238889 |
| vernacular_share_all | +0.009337 | +7 | 0.381349 |
| neutral_share_all | -0.012917 | -11 | 0.136111 |
| vernacular_vs_neutral_log_odds | +0.084996 | +9 | 0.238889 |

Slope units are proportions/year for shares and natural-log odds/year for the log-odds series. All 5,040 year permutations enter each unadjusted two-sided test. The 2016 and 2022 estimates each cover two months.

## Verb × aspect

| Hits | Observed verbs | Aspects | Pearson χ² | df | Cramér’s V | log₁₀ asymptotic p |
|---:|---:|---:|---:|---:|---:|---:|
| 19,812 | 177 | 5 | 28126.554344 | 704 | 0.595750 | -5394.252 |

The pooled independence test uses each verb’s marginal count and the pooled aspect margins. Of 885 expected cells, 569 fall below 5 and 299 below 1. A fixed-margin Pearson Monte Carlo check (Patefield, seed 17428) returned 0 exceedances in 9,999 draws, add-one p = 0.0001. Both tests use token-level independence. Cluster resampling applies to the register contrasts.

| Corpus | 晒 | 曬 | Combined |
|---|---:|---:|---:|
| forum | 491 | 237 | 728 |
| spoken | 604 | 1 | 605 |
| pooled | 1095 | 238 | 1333 |

## Output checks

| CSV | Rows | Fields | Duplicate keys | Count errors | Profile errors |
|---|---:|---:|---:|---:|---:|
| classifier_selection_v2.csv | 16,978 | 27 | 0 | 0 | 0 |
| aspect_aktionsart_v2.csv | 1,100 | 14 | 0 | 0 | 0 |
| degree_intensifier_v2.csv | 661 | 25 | 0 | 0 | 0 |

CSV key = (corpus, year, board, lemma). Empty year, board or lemma selects the marginal for that dimension. Select one aggregation level before summing. Empty numeric profiles indicate a zero denominator. UTF-8 CSVs contain exact surface-marker counts. Complete header lists and SHA-256 digests appear in the JSON.

Classifier entropy uses −Σ p ln(p) / ln(17), including 個 and 啲. The specific mode uses the 16 alternatives to 個. A blank mode means zero eligible hits. A vertical bar separates tied modes. Forum board and board-year rows are supplied wherever there are classifier hits. The JSON ranks the top 10 boards by total classifier hits.

The pooled aspect matrix includes all 201 reviewed verb lemmas and all five aspect categories. Zero-total rows (24) are omitted from Pearson’s test. Each verb’s modal share uses the five-way denominator. The degree contrast uses 勁/超/咁/有啲 versus 好/非常/十分/比較/更加. 幾/太/夠/最 contribute to the all-marker counts.

| PNG | Width | Height | DPI | Luminance SD |
|---|---:|---:|---:|---:|
| fig5_classifier_specificity.png | 3720 | 1980 | 300 | 47.077 |
| fig6_aspect_aktionsart_matrix.png | 3720 | 1980 | 300 | 44.005 |

Exported raw posts = 0. ASR snippets = 0. User, post and thread IDs = 0. Writers accept reviewed lemmas, marker enums, public board labels, fixed schema labels and numerical aggregates. Cluster rows contain marker counts only.

## Reproduction

`python -B scan_morphosyntax_v2.py` replays both v1 bounded readers and all 755 shards into a temporary aggregate JSON. `python -B analyze_morphosyntax_v2.py` produces all tables and figures and verifies the read-back. `python -B verify_morphosyntax_v2.py` independently checks the released tables and CIs using the v1 reference and the released JSON. NumPy 2.5.2 and SciPy 1.18.1 were used.
