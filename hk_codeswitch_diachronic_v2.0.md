# English Insertions in Hong Kong Cantonese: A Diachronic Lexicon and Morphosyntactic Grammar Atlas of LIHKG Replies and Transcribed Speech (2016–2022)

Peter Pang · Independent Researcher, Hong Kong · ORCID 0009-0006-5503-0604

Preprint v2.1

## Abstract

Raw token counts conflate grammar-bound English stems with loose discourse tags, obscuring how bilingual sentences are structured in Hong Kong Cantonese. Across 2,595,184 LIHKG forum replies from 2016 to 2022, totaling 52,591,248 tokens, and 1,020,378 Whisper speech segments totaling 96,713,108 tokens, we measure exact surface matches across seven syntactic frames and a reviewed 805-word inventory spanning 776 observed forms and 1,134 pairs. Noun identity governs classifier selection. On *post*, 91.4% of matches enter a classifier frame, and 92.6% of those take generic *個* (84.6% of all *post* hits), while *game* favors *隻* at 79.1% and *link* favors *條* at 89.3%. Generic *個* appears higher in speech at 76.95% than on LIHKG at 73.15%, a +3.80 percentage-point difference, yet removing *game* reverses that gap to -0.39 points. Excluding plural or mass *啲* so only singular classifier choices are compared, speech leads in generic *個* at 88.99% versus 78.91%. That spoken lead holds across every single-noun exclusion (at least +5.59 points without *game*) and across 462 shared nouns under both pooled token weights (88.14% vs. 79.01%) and equal noun votes (90.62% vs. 75.94%). English verbs associate strongly with specific Cantonese aspect particles (Cramer's V = 0.596), and clause-edge discourse tags decline steadily over seven years (adjusted q = 0.0028). Across a 350-item blind evaluation by three independent model families pending human annotation, precision reaches 99.32% unweighted across the packet and 98.14% weighted by corpus match volume with Fleiss kappa = 0.811.

**Keywords:** Hong Kong Cantonese, code-switching, Matrix Language Frame, diachronic corpus linguistics, classifier selection, surface morphosyntax, digital registers

## 1. Introduction

Bilingual speakers in Hong Kong weave English nouns, verbs, adjectives, and discourse tags smoothly into Cantonese sentences without breaking conversational flow. A speaker can pair a digital object with a native classifier such as *個 app* (*go3 app*, meaning an app), attach an aspect marker to an English verb stem such as *check 咗* (*check zo2*, meaning checked), place a degree word before an English adjective such as *好 chill* (*hou2 chill*, meaning very chill), or open a turn with an edge tag such as *Anyway*. Plain word counts lump all of these patterns together as undifferentiated English tokens. Grouping a loose edge tag with a verb carrying Cantonese aspect hides how deeply English words enter local grammar, while mixing forum writing with spoken clips hides how setting, word mix, and topic guide each choice.

Contact between Cantonese and English has long anchored research on bilingual speech because Hong Kong pairs lasting institutional English contact with strong Cantonese use in daily life (Luke 1998, Li 2000, Chan 2003). Under the Matrix Language Frame model, Cantonese supplies functional markers and clause order while English contributes content words (Myers-Scotton 1993). Yet four major questions remain open at community scale. First, we still do not know whether English nouns simply default to the generic classifier *個* (*go3*), or whether speakers retain specific matches like *隻 game* and *條 link* once plural *啲* (*di1*) and word-mix skews are accounted for. Second, no study has measured across millions of replies how strongly English verbs prefer particular Cantonese aspect markers (*咗*, *緊*, *過*, *住*, *晒/曬*) or how English adjectives split between casual and formal degree words. Third, while scholars note clear gaps between online writing and face-to-face speech (Gonzales and Tsang 2023, Xiang et al. 2025), both registers have rarely been tested side by side under matching rules and cluster intervals. Fourth, earlier word lists are largely static, leaving open whether insertion rates drift steadily across years or surge around brief public events.

To answer these questions, we build a reproducible diachronic atlas from 2,595,184 dated LIHKG forum replies (2016–2022) and 1,020,378 Whisper speech clips. We release summary tables by word, frame, year, and forum board alongside classifier, aspect, and degree breakdowns, while keeping all raw posts and speech clips private on disk. Every count reflects an exact surface match over a reviewed 805-word list, paired with a blind three-model quality check across our 350-item validation sample while human coding remains pending. Four core research questions guide the study.

1. **Classifier selectivity, plural *啲*, and word mix.** Do English nouns flatten onto generic *個* (*go3*) or preserve specific pairings like *隻 game* and *條 link*, and does the speech-versus-forum gap survive single-noun drops and shared-noun reweighting?
2. **Verb and aspect pairing alongside degree choice.** How tightly do English verbs bind to the five Cantonese aspect markers (*咗*, *緊*, *過*, *住*, *晒/曬*), does that link hold without dominant verbs like *keep*, and how do English adjectives split across casual and formal degree words?
3. **Register divergence and board ecology.** How widely do forum replies and spoken YouTube clips differ across grammar frames, common markers such as *ok* and *btw*, and topical LIHKG boards?
4. **Seven-year trends, checks, and event spikes.** Do bilingual frames show lasting multi-year drift from 2016 to 2022 across full-year and fixed-board checks, or combine brief topical bursts with long-run stability?

## 2. Related Work

### 2.1 Grammatical Frameworks and the Borrowing–Switching Continuum

Early studies of bilingual speech grouped code-mixing into inserting single words into one host grammar, switching clauses between languages, and blending shared structures (Poplack 1980, Muysken 2000). Under Myers-Scotton's (1993) Matrix Language Frame account, mixed clauses obey two structural constraints. The Morpheme Order Principle sets clause word order to the host language, and the System Morpheme Principle draws active grammatical markers from that same host. Cantonese and English form an ideal test case because Cantonese marks nouns, verbs, and predicates with free classifiers, aspect particles, and degree words, while English relies on suffixes for tense and plural number (Matthews and Yip 2011).

Decades of Hong Kong grammar research confirm that Cantonese acts as the host language inside mixed clauses (Luke 1998, Li 2000, Chan 2003, 2008). Chan (2008) showed that Cantonese syntax governs word order and phrase structure around inserted English words even when those nouns keep plural endings or modifiers. Li et al. (2016) added that compact English stems fit smoothly alongside Cantonese single-syllable words. In everyday online writing, usage spans a smooth slope from settled loanwords written in Roman letters (*ok*, *fit*, *cheap*, *game*, *miss*) to one-off switches and newer borrowed phrases (Chan 2022a, 2022b). Because writers leave both settled loans and fresh switches in plain English spelling online, surface corpus rules cannot draw a rigid line between the two. Measuring which English words enter Cantonese frames, and which markers appear beside them, reveals real grammatical behavior under clear surface rules. Child speech records show that young bilinguals already follow Cantonese aspect rules in mixed verbs (Yip and Matthews 2016), yet large-scale adult comparisons across writing and speech remain rare.

### 2.2 Classifier Reduction, Aspectual Pairing, and Digital Cantonese Corpora

Two areas of Cantonese grammar provide direct tests of retention versus simplification. First, Cantonese numeral classifiers track animacy, shape, size, and event type, while plural or mass *啲* (*di1*) groups items without shape rules (Matthews and Yip 2011). Heritage speakers often overuse generic *個* (*go3*) in place of narrower shape classifiers (Nagy and Lo 2019). Before now, no massive corpus had checked whether Hong Kong speakers treat English nouns as an undifferentiated default under *個*, or keep specific pairings like *隻* (*zek3*) for games and *條* (*tiu4*) for web links once plural *啲* and word mix are controlled. Second, five Cantonese aspect markers (*咗* *zo2* for completed action, *緊* *gan2* for ongoing action, *過* *gwo3* for past experience, *住* *zyu6* for holding states, and *晒/曬* *saai3* for full completion) mark sharp time and action boundaries (Matthews and Yip 2011). Cross-tabulating English verbs against those five markers measures whether stem meaning shapes particle choice across thousands of real uses.

Cantonese language technology also faces steep hurdles from diglossia and mixed text. Spoken datasets like SpiCE document North American bilingual speech in rich detail (Johnson et al. 2020), while recent NLP surveys show how colloquial Cantonese words and mixed English breaks standard Chinese taggers and transformers (Xiang et al. 2022, 2024, 2025). Closely related model probes by Zhang et al. (2025) demonstrate that autoregressive language models trail bidirectional encoders when predicting Chinese classifiers from the following noun, directly motivating large corpus measurements of how bilingual speakers select classifiers around English nouns. Still, existing surveys emphasize the shortage of large multi-register datasets that separate genuine grammar frames from punctuation noise without exposing private user posts.

### 2.3 Diachronic Lexical Dynamics on Social Media

Recent studies in digital sociolinguistics show that online slang can surge quickly yet persist or fade selectively. Stewart and Eisenstein (2018) found that new nonstandard terms last longer when they spread across both diverse sentence roles and many subforums, while Grieve et al. (2018) traced regional word spread across American posts. In Hong Kong Cantonese, Pang (2026) tracked 13,338 dated local terms across LIHKG, Common Crawl, and YouTube from 2016 to 2026, showing that everyday swear words remain steady bedrock while topical slang rises and falls with current events. For Cantonese–English mixing, we still do not know whether grammar frames shift smoothly across complete calendar years and stable forum boards, or pair broad stability with brief event-driven spikes.

## 3. Data, Frame Grammar, and Statistical Design

### 3.1 Corpus Sampling, Cleaning, and Denominator Accounting

*Forum archive sampling.* Our written corpus comes from two compressed LIHKG archives holding thread reply logs across 36 sub-archives in the earlier collection and 21 in the later collection. Extracting entire multi-gigabyte dumps to disk is slow and creates needless privacy exposure, so an in-memory block reader sampled 12 MiB slices evenly across the edges and interior of each of the 57 verified sub-archives without writing raw posts to disk, collecting 389 text windows totaling 4.89 GB of decompressed archive logs. Member boundaries receive slightly denser sampling under this block schedule, and very long reply pages run a higher chance of crossing slice edges. Archive 1 and archive 2 also divide across 2019 and 2020. Archive 1 supplies 99.27% of dated 2019 replies (864,136 vs. 6,323), while archive 2 supplies 99.10% of 2020 replies (642,167 vs. 5,839), so comparisons across 2019–2020 cross an archive boundary.

Across 165,317 complete page lines, 7,768 lacked a readable reply list and were dropped before counting replies. Each reply timestamp was mapped to Hong Kong local time (UTC+8), leaving 3,184,300 forum replies, all with valid timestamps from 2016-11-25 to 2022-02-17. Inside each archive we kept only the first copy of each thread-and-reply key, removing 37 duplicates, 4 missing or oversized texts above 32,000 characters, and 589,075 lines without Chinese characters. The final forum set holds 2,595,184 Han-containing replies across 2016–2022 and 52,591,248 exposure tokens. Because collection opened on 2016-11-25 and closed on 2022-02-17, 2016 and 2022 cover only two months each and may reflect holiday seasonality, while 2017 through 2021 cover twelve full months across up to 35 boards (Table 1).

*Spoken ASR collection and tokenization.* To compare online writing against spoken Hong Kong Cantonese, we scanned every row across all 755 local Alvanlii Whisper speech shards. Out of 1,024,113 speech lines, 3,735 held no Han text after cleaning and were removed, leaving 1,020,378 speech segments and 96,713,108 tokens. Those audio clips stem mainly from Hong Kong YouTube channels and stay pooled without calendar dates because upload times were not paired to forum dates. A static reference vocabulary list served purely as a reference check and added zero tokens or counts to any atlas table.

Across both sources, we stripped HTML tags, quoted blocks, code fences, links, email addresses, and user handles before applying standard Unicode text normalization (NFKC). We counted one exposure token for each Chinese character, contiguous letter run, or digit string, skipping spaces and punctuation. Each multi-word phrase counts once, and all rates scale per 10,000 exposure tokens across every retained reply or clip, including units with zero English words.

**Table 1. Corpus coverage across 2,595,184 LIHKG forum replies and 1,020,378 spoken ASR segments.** Endpoint years 2016 and 2022 cover partial two-month windows, while 2017–2021 span twelve full months.

| Source / Year | Scanned | Analyzed | Tokens | Boards / Shards | Months | Calendar Span |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2016 | 55,689 | 44,095 | 794,030 | 30 | 2 | Nov 25 – Dec 31, 2016 |
| 2017 | 521,903 | 434,394 | 8,265,671 | 32 | 12 | Jan 1 – Dec 31, 2017 |
| 2018 | 456,016 | 386,225 | 8,517,953 | 33 | 12 | Jan 1 – Dec 31, 2018 |
| 2019 | 870,459 | 704,246 | 14,281,680 | 35 | 12 | Jan 1 – Dec 31, 2019 |
| 2020 | 648,006 | 514,199 | 10,153,424 | 35 | 12 | Jan 1 – Dec 31, 2020 |
| 2021 | 600,105 | 486,314 | 10,017,766 | 34 | 12 | Jan 1 – Dec 31, 2021 |
| 2022 | 32,122 | 25,711 | 560,724 | 33 | 2 | Jan 1 – Feb 17, 2022 |
| Forum total | 3,184,300 | 2,595,184 | 52,591,248 | 35 | 64 | Nov 25, 2016 – Feb 17, 2022 |
| Spoken ASR | 1,024,113 | 1,020,378 | 96,713,108 | 755 shards | Pooled | Undated speech pool |

### 3.2 Reviewed Lexical Inventory, Frame Eligibility, and Rule Cascade

To prevent raw text, names, or link fragments from slipping into public files, every candidate English run was lowercased and matched solely against a reviewed 805-word list of verbs, nouns, adjectives, edge tags, and fixed phrases. Unlisted multi-word spans stayed grouped as whole runs so single words inside an unlisted phrase could not spark false matches. Every hit also had to sit right next to a Chinese character after punctuation trimming, locking matches to mixed Cantonese contexts and ignoring all-English sentences. Overall, 776 of the 805 listed items matched inside at least one frame across 1,134 word-frame pairs, while 29 listed items stayed unobserved in valid frames.

**Table 2. Seven prioritized syntactic frames with constructed examples, Jyutping romanization, and morpheme glosses.** Priority runs from frame 1 down to frame 7. All examples are hand-authored grammatical frames following Chan (2022a) and Matthews and Yip (2011), never raw corpus quotes.

| Frame (Priority) | Constructed Example & Jyutping | Morpheme Gloss | Surface Extraction Rule |
| --- | --- | --- | --- |
| 1. Verb + aspect | 我 miss 咗班車 (ngo5 miss zo2 baan1 ce1) | 1SG miss PERF CL train | Listed verb immediately preceding 咗, 緊, 過, 住, 晒, or 曬 |
| 2. Verb + delimitative | 我 check 下先 (ngo5 check haa5 sin1) | 1SG check DEL first | Listed verb immediately preceding 下 or 吓 |
| 3. Verb + object | send 呢份 file (send ni1 fan6 file) | send DEM CL file | Listed verb preceding pronoun or demonstrative plus classifier |
| 4. Light verb + English | 一齊做 project (jat1 cai4 zou6 project) | together LV project | 做 or 搞 immediately preceding a listed event noun or verb |
| 5. Degree + adjective | 今日好 chill (gam1 jat6 hou2 chill) | today INT chill | One of 13 degree modifiers immediately before a listed adjective |
| 6. Classifier + noun | 開個 app 睇 (hoi1 go3 app tai2) | open CL app look | One of 17 classifiers immediately before a listed noun |
| 7. Discourse tag | Anyway，聽日講 (anyway, ting1 jat6 gong2) | anyway tomorrow speak | Listed tag bounded by punctuation or edge, adjacent to Han |

Because words like *check*, *post*, and *show* work as both nouns and verbs, our fixed cascade checks Frame 1 down to Frame 7 in strict order (Table 2). Right-attached verb endings outrank left-side light verbs or classifiers, so a phrase like *做 test 咗* lands cleanly in `verb_aspect` with zero double counting. List membership (`VERBS`, `NOUNS`, `ADJS`, `TAGS`, `LIGHT`) fixes which frames each word can enter. Four of the 805 entries (*full time*, *game over*, *on call*, *part time*) belong only to standalone phrases and qualify for zero frames. Meanwhile, just 7 words (*backup*, *design*, *interview*, *review*, *show*, *test*, *update*) appear in `VERBS`, `NOUNS`, and `LIGHT` together, making them the only words allowed in all five noun and verb action slots.

Across the corpus, 123 words appear in three or more distinct frames and 112 enter three or more verb or light-verb frames simultaneously. All 7 of the 7 five-action words turn up in every allowed slot (`7/7` observed), with 4 (*review*, *show*, *test*, *update*) exceeding five hits per frame, while *backup*, *design*, and *interview* dip to 4, 3, and 2 delimitative hits (Table 3). Missing cells among top four-frame words also trace directly back to rule design. For example, *check* records zero classifier matches because the noun list excludes *check*, marking that cell `Ineligible` by rule, while *post*, *link*, *share*, and *book* sit outside the light-verb list. Reporting observed counts alongside explicit rule eligibility separates rule constraints from empirical patterns.

**Table 3. Observed coverage against explicit rule eligibility across the seven five-action-eligible words and the five highest-volume four-frame items.** Counts pool LIHKG forum and Alvanlii spoken ASR surface-frame matches.

| Lemma | Eligibility | Obs. | Total Hits | Classifier + N | Verb + Aspect | Verb + Delim. | Verb + Object | Light Verb |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| *show* | 5/5 | 5 | 1,896 | 968 | 237 | 72 | 336 | 283 |
| *update* | 5/5 | 5 | 649 | 110 | 192 | 238 | 98 | 11 |
| *design* | 5/5 | 5 | 484 | 366 | 17 | 3 | 49 | 49 |
| *test* | 5/5 | 5 | 286 | 138 | 34 | 39 | 24 | 51 |
| *interview* | 5/5 | 5 | 232 | 144 | 12 | 2 | 61 | 13 |
| *backup* | 5/5 | 5 | 206 | 62 | 55 | 4 | 35 | 50 |
| *review* | 5/5 | 5 | 188 | 100 | 39 | 18 | 14 | 17 |
| *post* | 4/5 (no LV) | 4 | 12,370 | 11,304 | 398 | 111 | 557 | Ineligible |
| *link* | 4/5 (no LV) | 4 | 2,479 | 2,289 | 18 | 9 | 163 | Ineligible |
| *check* | 4/5 (no CL) | 4 | 1,483 | Ineligible | 574 | 602 | 305 | 2 |
| *share* | 4/5 (no LV) | 4 | 1,136 | 103 | 144 | 310 | 579 | Ineligible |
| *book* | 4/5 (no LV) | 4 | 1,096 | 58 | 819 | 23 | 196 | Ineligible |

### 3.3 Sub-Frame Morphosyntactic Decompositions

To evaluate finer grammatical structure without altering the seven-frame classification rules in Section 3.2, we extracted exact marker counts across three dense frames and verified numerical parity across 21 annual totals, 696 board-year totals, and 7,227 word profiles. In the classifier frame across 35,178 forum hits and 49,795 spoken hits, we evaluated generic *個* (*go3*) against 16 alternatives and separated occurrences into generic singular *個*, plural or mass *啲* (*di1*), and 15 specific singular classifiers (*隻*, *條*, *張*, *份*, *部*, *間*, *本*, *班*, *堆*, *種*, *套*, *件*, *款*, *組*, *架*).

To prevent rare nouns or shifting topics from distorting the register comparison, we conducted two matched comparisons across the 462 nouns observed in both registers after removing *啲*. Pooled-frequency weighting weights each shared noun by its 75,289 combined eligible tokens across both datasets, while equal noun-vote weighting grants each of the 462 shared nouns one equal vote. Diversity across all 17 markers follows normalized Shannon entropy, dividing raw entropy by the natural log of 17 so values scale smoothly from 0 to 1.

In the verb-plus-aspect frame covering 7,616 forum hits and 12,196 spoken hits, we combined spelling variants *晒* and *曬* into one complete *晒/曬* column while archiving raw character frequencies separately. That distribution covers all 201 listed verbs, separating 177 active verbs from 24 undetected stems archived for transparency. In the degree-plus-adjective frame across 3,210 forum hits and 5,798 spoken hits, we classified the 13 degree words into vernacular Cantonese adverbs (*勁*, *超*, *咁*, *有啲*), neutral or formal adverbs (*好*, *非常*, *十分*, *比較*, *更加*), and residual markers (*幾*, *太*, *夠*, *最*).

### 3.4 Statistical Estimation and Precision Audit Design

*Diachronic slopes, sensitivities, and multiple testing.* Annual forum trends follow non-parametric Theil–Sen median slopes over all seven years (2016–2022), checked against five full years (2017–2021) and stable board weights. Exact two-sided permutation Mann–Kendall tests check all 5,040 seven-year and 120 five-year rankings while keeping ties intact, followed by Benjamini–Hochberg false discovery control at a 0.05 cutoff. We adjust p-values separately for the 7 pooled frames and the 233 word-frame pairs with at least 35 forum hits across at least 4 active years, while saving full-list adjusted probabilities across all 1,134 pairs. Pairs that miss significance yet shift less than 25% over seven years qualify as descriptively stable. To hold topical board shifts steady, fixed-board weights lock in the pooled token shares of the 11 boards holding at least 10,000 tokens every year (73.68% of forum volume).

*Cluster bootstrap and support thresholds.* Register differences use natural log-odds comparisons with a 0.5 continuity step alongside percentage-point differences for *個* classifier shares. To capture document grouping inside thread archives and audio batches, 2,000 bootstrap draws resample the 207 archive-1 windows, 182 archive-2 windows, and 755 spoken shards independently with replacement, retaining empty clusters and taking 2.5th and 97.5th quantiles. Document support counts distinct forum replies and speech segments with at least one match, requiring 50 occurrences before flagging lexical differences.

*Verb-aspect matrix and stability check.* Across the 177-by-5 verb matrix, because 569 of 885 expected counts fall under 5, we pair Pearson's chi-squared statistic and Cramér's *V* with 9,999 fixed-margin Monte Carlo draws (Patefield's method). Because both matrix tests assume token independence across 19,812 hits without cluster resampling, we verify that one dominant word does not drive the pattern by re-estimating the matrix without the top verb (*keep*).

*Stratified validation packet and blind multi-family LLM adjudication.* To check matching precision without quoting raw posts or faking human scores, we built an internal 350-item validation packet holding 294 positive frame hits and 56 rejected mixed-language lines. Each frame contributes 21 forum hits balanced evenly at 3 per year (2016–2022) and 21 spoken hits drawn across 21 even strata over all 755 shards, while rejected lines split evenly between listed unframed words and unlisted Han-adjacent English words. Until dual native-speaker coding completes, three unrelated model families rated all 350 items blindly via OpenCode endpoints, using Tencent Hy4 Flash, DeepSeek v4.1 Flash, and Claude Haiku 5.5.

Each prompt omitted source, year, rule, and rejection labels so every judge scored positive matches and excluded contexts under identical rules as valid seven-frame code-switches, other valid Cantonese loans, non-switches, or unclear lines alongside a predicted frame tag. We report both unweighted packet precision and corpus-weighted precision re-weighted across all 14 frame-by-register cells spanning 146,869 matches. Because post-hoc review flagged one item overlapping an illustrative verb-object example and one spoken segment duplicated across two audit entries, we also report overlap-excluded sensitivity estimates. Automated judgments serve strictly as interim calibration with 95% Wilson confidence intervals pending dual human annotation.

## 4. Results

### 4.1 Classifier Selectivity, Plural *啲*, and the Common-Noun Contrast

Across 84,973 classifier-plus-noun surface matches, marker choice tracks individual English nouns and never collapses uniformly onto generic *個* (*go3*, Figure 1A, Table 4). Forum-heavy *post* accounts for 11,304 classifier matches, making up 91.4% of all *post* hits at 11,304 / 12,370 across four frames, and selects *個* in 92.6% of classifier hits at 10,465 / 11,304, or 84.6% of all *post* hits. Digital abstractions exhibit parallel generic shares, led by *app* at 90.4% *個*, *video* at 92.1%, *point* at 91.8%, and *channel* at 91.4%. Conversely, nouns linked to established Cantonese object schemas resist *個* consistently. Specifically, *game* takes specific *隻* (*zek3*) in 79.1% of 4,050 matches, numbering 3,205 hits and leaving 12.6% *個*, while *link* takes elongated *條* (*tiu4*) in 89.3% of 2,289 hits, numbering 2,045 hits and leaving 6.8% *個*. Topical boards reinforce this distributional pattern. On the gaming board *遊戲台*, *game* supplies 1,282 of the 2,637 whole-forum *game* hits while *Board 9* adds 733, lowering generic *個* share to 43.2% with normalized entropy 0.456 against 81.6% *個* and entropy 0.291 on the current-affairs board *時事台*.

![Figure 1. Classifier selection around English nouns across (A) the twelve most frequent pooled nouns, (B) generic 個 share across all 17 markers, singular selections excluding 啲, and 462 shared nouns under pooled-frequency and equal noun-vote weighting, and (C) annual forum 個 share from 2016 to 2022.](figs_house/fig5_classifier_specificity.png)

Across all 17 classifiers, generic *個* represents 73.15% (25,732 of 35,178) on LIHKG and 76.95% (38,315 of 49,795) in spoken audio, yielding a raw spoken excess of +3.80 percentage points with a 95% cluster confidence interval from +2.48 to +5.02 (Figure 1B). Normalized Shannon entropy is higher in forum prose (0.388) than in spoken clips (0.312). Across 2016–2022, annual forum *個* share displays no reliable long-term trend, posting a Theil–Sen slope of -0.37 points per year and an exact Mann–Kendall p-value of 0.239 (Figure 1C). However, single-noun removal reverses the raw 17-way register gap. Because *game* strongly prefers *隻* and occurs 2,637 times on LIHKG against 1,413 times in speech, dropping *game* flips the 17-marker gap from +3.80 to -0.39 points (78.75% forum vs. 78.36% speech).

Setting plural or mass *啲* (*di1*) apart from the 15 specific shape classifiers clarifies why that flip happens and reveals a steady underlying contrast (Table 4). On LIHKG, *啲* takes 7.31% (2,570 hits) while the 15 specific classifiers take 19.55% (6,876 hits). In spoken audio, *啲* nearly doubles to 13.53% (6,738 hits) while specific classifiers fall to 9.52% (4,742 hits). Restricting the denominator to singular choices (*個* against the 15 specific markers) widens the spoken *個* lead to +10.07 percentage points (88.99% speech vs. 78.91% forum). Under this singular view, speech still uses more *個* after dropping any single word among all 512 nouns, spanning +5.59 points without *game* (90.75% vs. 85.16%), +10.01 without *link*, and +18.78 without *post*. Reweighting across all 462 shared nouns confirms that topic mix alone does not drive the gap. Pooled-frequency weights over 75,289 eligible tokens give 88.14% in speech against 79.01% in writing (+9.13 points), and equal noun-vote weights give 90.62% against 75.94% (+14.68 points, Figure 1B).

**Table 4. Classifier choice splits sharply between digital abstractions under *個* and semantic nouns like *game* and *link*.** Columns separate generic *個*, plural/mass *啲*, and the 15 specific sortal classifiers across ten frequent nouns and corpus totals.

| Noun / Corpus | Total Hits | Generic 個 | Plural/Mass 啲 | 15 Specific CLs | Top Non-個 | Entropy |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| *post* | 11,304 | 92.6% | 6.1% | 1.3% | 啲 | 0.114 |
| *game* | 4,050 | 12.6% | 6.2% | 81.2% | 隻 | 0.260 |
| *app* | 3,276 | 90.4% | 6.3% | 3.3% | 啲 | 0.149 |
| *friend* | 2,699 | 61.1% | 31.0% | 8.0% | 啲 | 0.317 |
| *link* | 2,289 | 6.8% | 3.1% | 90.2% | 條 | 0.156 |
| *size* | 2,146 | 88.9% | 6.5% | 4.6% | 啲 | 0.171 |
| *channel* | 1,769 | 91.4% | 2.0% | 6.7% | 條 | 0.131 |
| *case* | 1,626 | 81.1% | 16.3% | 2.6% | 啲 | 0.212 |
| *video* | 1,414 | 92.1% | 5.2% | 2.6% | 啲 | 0.117 |
| *list* | 951 | 66.7% | 1.4% | 32.0% | 條 | 0.349 |
| Forum total | 35,178 | 73.15% | 7.31% | 19.55% | 隻 | 0.388 |
| Spoken total | 49,795 | 76.95% | 13.53% | 9.52% | 啲 | 0.312 |

### 4.2 Verb–Aspect Surface Co-Occurrence and Degree Intensifier Stratification

Across 19,812 verb-plus-aspect matches covering 177 active English verbs, particle choice varies sharply by stem (Figure 2A, Table 5). On the 177-by-5 table, Pearson's chi-squared equals 28,126.55 across 704 degrees of freedom (Cramér's *V* = 0.596, asymptotic base-10 log p = -5394.252). Every one of 9,999 fixed-margin Monte Carlo draws falls below the observed score (add-one p = 0.0001). Because *keep* contributes 7,054 of 19,812 hits (35.6%) and pairs with durative *住* 98.3% of the time, we re-tested the table without *keep*. Across the remaining 176 verbs (12,758 hits), strong dependence remains at chi-squared = 14,434.24 (700 degrees of freedom, Cramér's *V* = 0.532), proving the signal reaches well past one common phrase.

![Figure 2. Surface verb–aspect co-occurrence and degree-intensifier stratification across (A) aspectual row shares for the twelve highest-frequency English verbs and (B) vernacular versus neutral/formal degree markers by corpus.](figs_house/fig6_aspect_aktionsart_matrix.png)

Individual verbs distribute systematically across Cantonese aspect particles (Table 5). Stative predicates such as *keep* at 98.3% *住* and *hold* at 91.8% *住* across 768 hits combine predominantly with durative *住* (*zyu6*), while completed-event verbs such as *miss*, *book*, *skip*, *send*, and *cut* select perfective *咗* (*zo2*) between 72% and 94% of occurrences. Verbs expressing checking or sharing activities such as *check* at 47.7% and *post* at 43.2% attract experiential *過* (*gwo3*), *plan* prefers progressive *緊* (*gan2*) at 43.9%, and *show*, *block*, and *cut* receive substantial shares of exhaustive *晒/曬* (*saai3*). Because surface counts carry no word-sense annotations, lexical semantics, conventionalized expressions, and recurring discussion topics may all contribute to these distributional contrasts.

Speech and forum prose also differ in aspect, spelling, and degree choice. In spoken audio, *咗* (+0.654 log-odds, CI +0.570 to +0.733) and *住* (+0.142, CI +0.064 to +0.227) appear more frequently than on LIHKG, while forum replies favor *過* (-1.190), *緊* (-0.888), and *晒/曬* (-0.705). Removing *keep* strengthens both spoken shifts, moving *住* to +0.237 log-odds (10.62% vs. 8.57%) and *咗* to +1.052 log-odds (69.37% vs. 44.17%). Spelling diverges sharply on the exhaustive marker, where LIHKG writes 491 *晒* against 237 traditional *曬* tokens across 728 forum hits (32.6% *曬*), while Whisper transcripts log 604 *晒* and only 1 *曬* token out of 605 hits (0.17% *曬*). In the degree-plus-adjective frame across 3,210 forum and 5,798 spoken hits, casual Cantonese adverbs (*勁*, *超*, *咁*, *有啲*) supply 24.87% of named choices on LIHKG versus 15.99% in speech (-0.554 log-odds, Figure 2B). Over seven forum years, casual degree share shows no reliable drift (slope +0.0157, Mann–Kendall p = 0.239).

**Table 5. English verbs exhibit distinct surface co-occurrence profiles across Cantonese aspectual particles.** Percentages sum across each row, and the exhaustive marker (*晒/曬*) combines both written variants.

| Verb / Corpus | Hits | 咗 (Perf.) | 緊 (Prog.) | 過 (Exp.) | 住 (Dur.) | 晒/曬 (Exh.) | Top Particle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| *keep* | 7,054 | 1.0% | 0.3% | 0.1% | 98.3% | 0.3% | 住 |
| *book* | 819 | 86.9% | 0.4% | 2.7% | 1.1% | 8.9% | 咗 |
| *miss* | 788 | 94.0% | 0.1% | 2.5% | 0.3% | 3.0% | 咗 |
| *hold* | 768 | 3.5% | 2.9% | 0.9% | 91.8% | 0.9% | 住 |
| *send* | 703 | 73.1% | 1.4% | 17.9% | 0.9% | 6.7% | 咗 |
| *block* | 701 | 68.3% | 0.1% | 2.4% | 5.1% | 24.0% | 咗 |
| *cut* | 637 | 72.2% | 2.2% | 4.4% | 1.1% | 20.1% | 咗 |
| *check* | 574 | 20.9% | 8.0% | 47.7% | 17.1% | 6.3% | 過 |
| *set* | 543 | 71.5% | 5.3% | 9.8% | 2.9% | 10.5% | 咗 |
| *post* | 398 | 41.0% | 2.8% | 43.2% | 5.8% | 7.3% | 過 |
| *skip* | 295 | 83.1% | 0.3% | 1.0% | 2.4% | 13.2% | 咗 |
| *plan* | 228 | 30.7% | 43.9% | 15.8% | 2.2% | 7.5% | 緊 |
| Forum total | 7,616 | 29.3% | 5.9% | 16.0% | 39.2% | 9.6% | 住 |
| Spoken total | 12,196 | 44.4% | 2.5% | 5.5% | 42.7% | 5.0% | 咗 |

### 4.3 Corpus-and-Modality Divide and Board Ecology

Across the seven grammatical frames, forum replies and YouTube speech segments separate substantially in normalized frequency (Figure 3, Table 6). Clause-edge tags appear 4.04 times as often in spoken audio (1.62 per 10,000 tokens, 15,645 hits) as on LIHKG (0.40 per 10,000 tokens, 2,104 hits), marking a +1.40 log-odds gap with a 95% confidence interval from +1.33 to +1.47. Just two expressions explain most of this divergence. Spoken transcripts rely heavily on *ok*, which supplies 14,312 of 15,645 spoken tag hits (91.5%) against 417 on LIHKG (19.8%), while forum replies rely on *btw* (1,160 hits, 55.1%) with zero spoken hits. Excluding both *ok* and *btw* leaves 1,333 spoken hits (0.14 per 10,000) against 527 forum hits (0.10 per 10,000), lowering the rate ratio from 4.04x to 1.38x. Meanwhile, light verbs (-1.01 log-odds) and delimitative verbs (-0.91) occur at higher rates in forum prose, followed by smaller forum advantages in classifiers (-0.26) and verbal aspect (-0.14).

![Figure 3. Corpus-and-modality contrast across all seven syntactic frames expressed as spoken-ASR minus LIHKG-forum natural log-odds differences with 95% cluster-bootstrap intervals.](figs_house/fig2_spoken_vs_forum_slots.png)

At the individual word level, 164 pairs appearing in at least 50 records skew toward spoken clips and 114 skew toward LIHKG. Speech transcripts attract evaluative adjectives such as *normal* (+4.73 log-odds, 104 vs. 0) and *interesting* (+4.66, 97 vs. 0), creator calls like *subscribe* (+3.80, 1,112 vs. 13), and everyday nouns such as *video* (+3.61), *mask* (+2.83), and *menu* (+2.54). By contrast, LIHKG concentrates forum shorthand and affective slang led by *btw* (-8.36 log-odds, 1,160 vs. 0), *reply* (-4.29), *sad* (-3.91, 557 vs. 20), *load* (-3.57), *post* (-3.51), *google* (-3.07), and *block* (-2.97). Those lexical contrasts reflect speaking versus typing, automated transcript punctuation, and YouTube monologue topics versus anonymous forum banter.

**Table 6. Spoken transcripts favor discourse tags while forum prose favors light verbs and delimitative particles.** Intervals derive from 2,000 stratified cluster-bootstrap replicates across 389 forum windows and 755 spoken shards.

| Syntactic Frame | Forum Hits | Forum / 10k | Spoken Hits | Spoken / 10k | Log Odds | 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Classifier + noun | 35,178 | 6.69 | 49,795 | 5.15 | -0.26 | [-0.31, -0.21] |
| Verb + aspect | 7,616 | 1.45 | 12,196 | 1.26 | -0.14 | [-0.19, -0.09] |
| Verb + object | 3,926 | 0.75 | 7,446 | 0.77 | +0.03 | [-0.05, +0.10] |
| Degree + adjective | 3,210 | 0.61 | 5,798 | 0.60 | -0.02 | [-0.09, +0.06] |
| Verb + delimitative | 1,767 | 0.34 | 1,302 | 0.13 | -0.91 | [-1.02, -0.81] |
| Discourse tag | 2,104 | 0.40 | 15,645 | 1.62 | +1.40 | [+1.33, +1.47] |
| Light verb + English | 531 | 0.10 | 355 | 0.04 | -1.01 | [-1.20, -0.83] |

Looking inside LIHKG exposes tenfold swings across individual boards (Figure 4). Across the eight largest boards by word volume, the gaming board *遊戲台* hits 14.45 classifier-noun matches per 10,000 tokens, over ten times the storytelling board *講故台* at 1.43, where story prose leans toward standard written Chinese. Film and television (*影視台*) leads in degree adjectives at 2.00 right beside relationships (*感情台*) at 1.42, and *感情台* also tops both verbal aspect (2.20) and verb-object mixes (1.41).

![Figure 4. Insertion density per 10,000 tokens across the eight highest-volume LIHKG boards and all seven syntactic frames.](figs_house/fig4_board_domain_heatmap.png)

### 4.4 Forum Timeline, Sensitivity Tests, and Localized Event Spikes

Across the 2016–2022 forum timeline, six of seven frames display no steady seven-year trend (all adjusted q at least 0.836, Figure 5, Table 7). Because overall rates span two orders of magnitude across frames, each panel in Figure 5 uses its own vertical axis so smaller shifts stay clear. Only pooled discourse tags drop monotonically every year, falling from 0.67 per 10,000 tokens in 2016 (53 hits) down to 0.29 in 2022 (16 hits), posting a slope of -0.059 per year and adjusted q = 0.0028. Two checks bound that drop carefully. Limiting the rank test to the five complete years from 2017 to 2021 keeps the downward slope at -0.05713 per year, yet drops permutation power to 120 year orders and moves exact p to 0.0167 and adjusted q to 0.1167 (Table 7). Holding board weights steady across the 11 core boards contributing at least 10,000 tokens per year (73.68% of forum volume) preserves a downward tag shift from 0.57 to 0.24 (adjusted q = 0.0375), while uncovering a modest rise in verbal aspect from 1.025 to 1.600 per 10,000 (adjusted q = 0.0375). Within tags, *btw* drops from 0.416 in 2016 to 0.143 in 2022 overall, aside from a brief 2021 bump from 0.166 to 0.177.

![Figure 5. Annual LIHKG forum rates across all seven syntactic frames on frame-specific vertical scales (2016–2022). Dashed curves hold common-board token weights fixed across years, and outer points mark partial two-month endpoints.](figs_house/fig1_yearly_slot_trajectories.png)

At the individual pair level, 233 word-frame pairs met the testing floor of at least 35 forum hits across at least four active years. Yet 0 pairs survived false-discovery control, with the lowest adjusted q = 0.213 shared by *post* in `classifier_noun` and *btw* in `discourse_tag` (Figure 6, Table 7). Under our stability rule, 46 pairs held fitted seven-year changes within 25% of their pooled rate, led by *keep* in verbal aspect (2,576 hits, slope -0.0028), *case* in classifiers (559 hits, slope +0.0024), *like* in verb-object (151 hits, slope -0.0004), and *cut* in verbal aspect (292 hits, slope -0.0012). Meanwhile, 187 pairs stayed inconclusive and 901 fell below the testing floor.

![Figure 6. Largest positive and negative Theil–Sen lexical slope estimates among the 233 eligible item–frame pairs. Open circles indicate non-significance after Benjamini–Hochberg FDR correction.](figs_house/fig3_top_rising_falling_terms.png)

Long-run stability across years goes hand in hand with sharp single-year spikes above the four-year interior median. In 2019, classifier *bill* jumps from zero hits during 2016–2018 to 28 hits (0.0196 per 10,000 tokens), with 22 of 28 appearing on *時事台*. That same year, *panel* spikes to 17.12x its four-year median (27 hits across *時事台*, *硬件台*, and *上班台*), *gear* peaks at 8.06x (25 hits led by *時事台*), *ban* in verb-object reaches 7.59x (107 hits), and *deal* hits 4.12x (28 hits). Earlier 2017 spikes center on *hall* (7.56x, 31 hits), *code* (6.84x, 238 hits), and *gym* (5.84x, 35 hits). Because our store keeps annual board counts only for classifiers and lacks word-sense labels, and because 2019–2020 crosses the archive boundary (99.27% archive 1 in 2019 vs. 99.10% archive 2 in 2020), ties to 2019 bill protests, gear demand, or moderation shifts stand strictly as open historical hypotheses.

**Table 7. Discourse-tag trajectories vary across seven-year, five-year, and fixed-board windows, while individual lexical slopes remain stable or inconclusive.** Representative series cover pooled sensitivities, directional candidates, a stable anchor, and a 2019 spike item.

| Target Series / Sensitivity | Start / 10k | End / 10k | Sen Slope | Exact p | FDR q | Classification |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Discourse tag (7-yr pooled) | 0.667 | 0.285 | -0.059 | 0.0004 | 0.0028 | fading |
| Discourse tag (5-yr, 2017–2021) | 0.555 | 0.317 | -0.057 | 0.0167 | 0.1167 | non-FDR (5-yr) |
| Discourse tag (fixed 11 boards) | 0.575 | 0.243 | -0.052 | 0.0107 | 0.0375 | fading (73.7% exp.) |
| Verb + aspect (fixed 11 boards) | 1.025 | 1.600 | +0.093 | 0.0107 | 0.0375 | rising (73.7% exp.) |
| *post* (classifier + noun) | 3.174 | 1.409 | -0.279 | 0.0107 | 0.213 | inconclusive |
| *keep* (verb + aspect) | 0.441 | 0.375 | -0.003 | 0.7726 | 0.928 | descriptively stable |
| *btw* (discourse tag) | 0.416 | 0.143 | -0.045 | 0.0028 | 0.213 | inconclusive |
| *ban* (verb + object, 2019 peak) | 0.013 | 0.036 | +0.002 | 0.5619 | 0.834 | inconclusive |

### 4.5 Stratified Automated Precision and Rejected-Context Audit

Across all 350 blindly reviewed lines, the three independent model families achieve strong binary agreement, yielding a three-model Fleiss kappa of 0.811, pairwise raw agreement from 97.43% to 98.57%, and Cohen kappa from 0.743 to 0.864 (Table 8). Within the 294 balanced positive hits, majority consensus classifies 292 / 294 as genuine bilingual switches or loanwords, reaching 99.32% with a 95% Wilson confidence interval from 97.6% to 99.8%, while 289 / 294 or 98.30% receive unanimous consensus across all three models. Weighting all 14 source-by-frame cells by actual corpus match volume across 146,869 tokens yields 98.14% majority validity.

Sensitivity tests confirm uniform extraction precision across registers and grammatical frames. Excluding overlapping item PA-001 leaves 291 / 293 valid at 99.32% and 278 / 293 exact-frame matches at 94.88%. Balanced source validity reaches 100.00% on LIHKG and 98.64% in spoken audio (Table 8), with 288 / 294 fitting a target frame. Even without extractor labels, models assign the exact matching frame on 279 / 294 items at 94.90%, reaching 100.00% on verbal aspect, light verbs, and degree adjectives alongside 80.95% on `verb_object`, where eight misses divide across 4 `classifier_noun`, 2 `other_valid_cs`, 1 `light_verb`, and 1 invalid decision.

Across the 56 rejected contexts, automated ratings quantify the precision-recall balance of our strict whitelist cascade. All 28 / 28 rejected tokens already listed in our inventory (`in_vocab_unresolved`, 100.0%) prove to be genuine bilingual insertions, mainly bare unframed nouns or modifiers, with 7 / 28 at 25.0% representing candidate seven-frame matches. By contrast, among 28 unlisted Han-adjacent English tokens, 16 / 28 at 57.1% are brands, proper names, titles, or abbreviations, while only 5 / 28 at 17.9% fit a target frame. Inside the positive subset alone, near-ceiling agreement at 99.09% mean pairwise agreement compresses kappa to 0.495 via base-rate prevalence, showing why mixed audit packets remain essential.

**Table 8. Blind three-family automated LLM adjudication across 294 positive frame matches.** Values reflect majority consensus (at least two of three models) without human gold coding, and all-350 Fleiss kappa equals 0.811.

| Stratum | Items | Hy4 Flash | DeepSeek 4.1 | Haiku 5.5 | Majority Valid CS [95% CI] | Exact Frame |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Overall positive | 294 | 98.6% | 99.0% | 99.7% | 99.32% [97.6, 99.8] | 94.90% |
| LIHKG forum | 147 | 99.3% | 100.0% | 100.0% | 100.00% [97.5, 100.0] | 95.24% |
| Alvanlii ASR | 147 | 98.0% | 98.0% | 99.3% | 98.64% [95.2, 99.6] | 94.56% |
| Classifier + noun | 42 | 97.6% | 97.6% | 100.0% | 97.62% [87.7, 99.6] | 95.24% |
| Verb + aspect | 42 | 97.6% | 100.0% | 100.0% | 100.00% [91.6, 100.0] | 100.00% |
| Verb + object | 42 | 97.6% | 97.6% | 97.6% | 97.62% [87.7, 99.6] | 80.95% |
| Verb + delimitative | 42 | 97.6% | 100.0% | 100.0% | 100.00% [91.6, 100.0] | 90.48% |
| Light verb + X | 42 | 100.0% | 100.0% | 100.0% | 100.00% [91.6, 100.0] | 100.00% |
| Degree + adjective | 42 | 100.0% | 100.0% | 100.0% | 100.00% [91.6, 100.0] | 100.00% |
| Discourse tag | 42 | 100.0% | 97.6% | 100.0% | 100.00% [91.6, 100.0] | 97.62% |

## 5. Discussion, Implications, and Limitations

### 5.1 Implications for Matrix Language Theory and Contact Typology

Our findings sharpen three debates in Cantonese–English contact grammar. First, English nouns do not collapse blindly onto generic *個* (*go3*) once plural *啲* (*di1*) and lexical habits are separated. Generic *個* dominates newer digital abstractions such as *post* at 92.6%, *video* at 92.1%, and *app* at 90.4%, yet established physical or digital schemas preserve specific classifiers such as *隻 game* at 79.1% and *條 link* at 89.3%. Even more directly, the apparent `+3.80 pp` raw spoken excess in *個* reverses to `-0.39 pp` without *game*. Setting plural *啲* aside exposes a genuine spoken excess of *個* over the 15 specific classifiers (`88.99%` vs. `78.91%`) that survives all 512 single-noun exclusions and holds across 462 shared nouns under pooled-frequency (`88.14%` vs. `79.01%`) and equal noun-vote weights (`90.62%` vs. `75.94%`). Second, the 177-by-5 verb matrix (*V* = 0.596 overall, *V* = 0.532 without *keep*) shows sharp stem-level particle structure matching Chan's (2008, 2022a) account, while leaving sense-level causes for coded follow-ups. Third, checking observed frames beside rule boundaries confirms that all 7 of 7 fully eligible stems enter every allowed slot cleanly.

### 5.2 Implications for Cantonese and Code-Mixed NLP

For Cantonese computational linguistics, these findings demonstrate why unparsed Chinese character counts distort bilingual distribution (Xiang et al. 2024, 2025) and extend recent classifier prediction research (Zhang et al. 2025) directly to code-switching. Zhang et al. (2025) observed that autoregressive language models lag behind bidirectional encoders when predicting Chinese classifiers from following noun semantics, while bilingual speakers anchor classifier choices directly onto lexicalized noun schemas (*隻 game* vs. *條 link* vs. *個 post*). First, identical English strings fulfill contrasting syntactic roles that surface counts merge. Counting *post* indiscriminately mixes 10,465 *個 post* phrases (`11,304` total classifier hits) with 335 *post 過* or *post 咗* verbal matches (`398` aspect hits). Second, automated speech transcriptions diverge systematically from asynchronous forum discussions. In spoken YouTube segments, *ok* reaches 14,312 discourse-tag matches against 417 on LIHKG, so excluding *ok* and *btw* lowers the tag rate ratio from 4.04x to 1.38x. Without matched human audio transcripts, our analysis cannot isolate conversational speech habits from Whisper punctuation patterns, creator monologues, amplified plural *啲*, or sparse traditional *曬* characters (1 spoken hit vs. 237 forum hits). Multi-register evaluations should benchmark speech systems against human reference transcripts alongside written forums.

### 5.3 Limitations and Open Practices

Four clear limits govern conclusions from this atlas. First, although three-model blind review accepts 292 / 294 positive hits (99.32% balanced, 98.14% hit-weighted, 94.90% exact frame, 0.811 kappa across 350 items), automated judges cannot replace native bilingual linguists, our local review sheet still needs rule tags hidden before human coding, and dual human annotation stays queued before journal review. Counts stay bounded to exact matches within our 805-word list (29 items unobserved) without open-ended syntactic parsing. Second, 2016 and 2022 hold only two months each, archive 1 hands off to archive 2 across 2019–2020, and block sampling pulls adjacent thread messages. Third, Mann–Kendall tests treat annual ranks as independent, fixed-board sums track 11 core boards (`73.68%` of exposure) without author controls, and Pearson chi-squared and Patefield tests check token counts across 19,812 hits without cluster resampling. Fourth, YouTube speech differs from LIHKG across topic, speaker roles, and automated punctuation, so Table 6 reflects joint corpus and register shifts.

To protect user privacy and keep every metric checkable, no raw forum posts, speech lines, thread IDs, or user names appear anywhere in this paper or its release files. All grammar fragments in Table 2 are hand-built, and all tables compute straight from the frozen aggregate files in Table 9. Public release files cover `hk_codeswitch_diachronic_v2.0.md`, `paper_v2_house.tex` (with relative `figs_house/` paths), `figs_house/`, `linguistic_highlights_v2.json`, `morphosyntax_deep_v2.json`, `llm_precision_audit_summary_v2.json`, and the aggregate Table 9 files, while local logs, samplers, and raw-snippet packets stay strictly offline. For exact reproducibility, the offline archive reader scanned 4,894,752,768 decompressed tar-member bytes, cross-checked a static reference file (`codemix/en_in_yue.json`), fixed bootstrap seed 17427 and Patefield seed 17428, and queried OpenCode endpoints `opencode-go/hy4-flash`, `opencode-go/deepseek-v4.1-flash`, and `opencode-go/claude-haiku-5-5`.

**Table 9. Companion zero-raw-text data files and aggregation keys.** All files contain aggregated counts, rates, or SHA-256 verification digests without raw user text.

| Artifact File | Size | Aggregation Key | Contents & Privacy Scope |
| --- | ---: | --- | --- |
| `hk_codeswitch_diachronic_lexicon_v1.csv` | 1,134 rows | (item, slot) | Annual counts, per-10k rates, Sen slopes, BH q, cluster CIs, top boards |
| `diachronic_summary_v1.json` | 20 keys | corpus / year / board | Scan flow, annual coverage, slot marginals, 232 board-year cells, parameters |
| `classifier_selection_v2.csv` | 16,978 rows | (corpus, year, board, lemma) | Exact 17-classifier counts, 個 share, normalized entropy, modal specific CL |
| `aspect_aktionsart_v2.csv` | 1,100 rows | (corpus, year, board, lemma) | 5-aspect counts (咗/緊/過/住/晒+曬), raw 晒 vs 曬 split, modal aspect |
| `degree_intensifier_v2.csv` | 661 rows | (corpus, year, board, lemma) | 13 degree marker counts and vernacular/neutral/residual shares |
| `morphosyntax_deep_v2.json` | 15 keys | corpus / contrast | Parity audit, bootstrap CIs, chi-squared tests, common-noun & trend sensitivities, eligibility |
| `llm_precision_audit_summary_v2.json` | 13 keys | stratum / judge | Text-free 350-item blind 3-LLM precision, Wilson CIs, kappa, rejected breakdown |

## References

Chan, B. H.-S. (2003). *Aspects of the Syntax, the Pragmatics, and the Production of Code-Switching: Cantonese and English*. Peter Lang.

Chan, B. H.-S. (2008). Code-switching, word order and the lexical/functional category distinction. *Lingua*, 118(6), 777–809. https://doi.org/10.1016/j.lingua.2007.05.004

Chan, B. H.-S. (2022a). Constructional borrowing from English in Hong Kong Cantonese. *Frontiers in Communication*, 7, 796372. https://doi.org/10.3389/fcomm.2022.796372

Chan, B. H.-S. (2022b). Translanguaging or code-switching? Reassessing mixing of English in Hong Kong Cantonese. *Chinese Language and Discourse*, 13(2), 167–196. https://doi.org/10.1075/cld.20003.cha

Gonzales, W. D. W., & Tsang, Y. M. (2023). The sociolinguistics of code-switching in Hong Kong's digital landscape: A mixed-methods exploration of Cantonese-English alternation patterns on WhatsApp. *Journal of English and Applied Linguistics*, 2(1), 4. https://doi.org/10.59588/2961-3094.1041

Grieve, J., Nini, A., & Guo, D. (2018). Mapping lexical innovation on American social media. *Journal of English Linguistics*, 46(4), 293–319. https://doi.org/10.1177/0075424218793191

Johnson, K. A., Babel, M., Fong, I., & Yiu, N. (2020). SpiCE: A new open-access corpus of conversational bilingual speech in Cantonese and English. *Proceedings of the Twelfth Language Resources and Evaluation Conference (LREC 2020)*, 4089–4095. https://aclanthology.org/2020.lrec-1.503/

Li, D. C.-S. (2000). Cantonese-English code-switching research in Hong Kong: A Y2K review. *World Englishes*, 19(3), 305–322. https://doi.org/10.1111/1467-971x.00181

Li, D. C.-S., Wong, C. S.-P., Leung, W.-M., & Wong, S. T.-S. (2016). Facilitation of transference: The case of monosyllabic salience in Hong Kong Cantonese. *Linguistics*, 54(1), 1–58. https://doi.org/10.1515/ling-2015-0037

Luke, K. K. (1998). Why two languages might be better than one: Motivations of language mixing in Hong Kong. In M. C. Pennington (Ed.), *Language in Hong Kong at Century's End* (pp. 145–160). Hong Kong University Press. https://doi.org/10.1515/9789882201958-007

Matthews, S., & Yip, V. (2011). *Cantonese: A Comprehensive Grammar* (2nd ed.). Routledge.

Muysken, P. (2000). *Bilingual Speech: A Typology of Code-Mixing*. Cambridge University Press.

Myers-Scotton, C. (1993). *Duelling Languages: Grammatical Structure in Codeswitching*. Oxford University Press. https://doi.org/10.1093/oso/9780198240594.001.0001

Nagy, N., & Lo, S. (2019). Classifier use in Heritage and Hong Kong Cantonese. *Asia-Pacific Language Variation*, 5(1), 84–108. https://doi.org/10.1075/aplv.17001.nag

Pang, P. (2026). Profanity is bedrock, slang is weather. A 13,338-entry dated usage lexicon of Hong Kong Cantonese colloquial and fixed expressions from LIHKG, Common Crawl and YouTube (2016–2026). Zenodo. https://doi.org/10.5281/zenodo.25048474

Poplack, S. (1980). Sometimes I'll start a sentence in Spanish Y TERMINO EN ESPAÑOL: Toward a typology of code-switching. *Linguistics*, 18(7–8), 581–618. https://doi.org/10.1515/ling.1980.18.7-8.581

Stewart, I., & Eisenstein, J. (2018). Making "fetch" happen: The influence of social and linguistic context on nonstandard word growth and decline. *Proceedings of the 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 4360–4370. https://doi.org/10.18653/v1/d18-1467

Xiang, R., Tan, H., Li, J., Wan, M., & Wong, K.-F. (2022). When Cantonese NLP meets pre-training: Progress and challenges. *Proceedings of the 2nd Conference of the Asia-Pacific Chapter of the Association for Computational Linguistics and the 12th International Joint Conference on Natural Language Processing: Tutorial Abstracts*, 16–21. https://doi.org/10.18653/v1/2022.aacl-tutorials.3

Xiang, R., Liao, M., & Li, J. (2024). Cantonese natural language processing in the transformers era. *Proceedings of the 10th SIGHAN Workshop on Chinese Language Processing (SIGHAN-10)*, 69–79. https://doi.org/10.18653/v1/2024.sighan-1.8

Xiang, R., Chersoni, E., Li, Y., Li, J., Huang, C.-R., Pan, Y., & Li, Y. (2025). Cantonese natural language processing in the transformers era: A survey and current challenges. *Language Resources and Evaluation*, 59, 1747–1773. https://doi.org/10.1007/s10579-024-09744-w

Yip, V., & Matthews, S. (2016). Code-mixing and mixed verbs in Cantonese-English bilingual children: Input and innovation. *Languages*, 1(1), 4. https://doi.org/10.3390/languages1010004

Zhang, Z., Ma, J., Chersoni, E., You, J., & Feng, Z. (2025). From BERT to LLMs: Comparing and understanding Chinese classifier prediction in language models. *Proceedings of the 8th BlackboxNLP Workshop: Analyzing and Interpreting Neural Networks for NLP*, 317–329. https://doi.org/10.18653/v1/2025.blackboxnlp-1.20
