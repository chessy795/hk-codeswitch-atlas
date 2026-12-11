"""Build and verify all Stage-1 outputs from the aggregate-only scanner checkpoint."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path

sys.dont_write_bytecode = True
import mpmath
import numpy as np
import scipy
from scipy.stats import chi2_contingency, false_discovery_control, random_table
from scan_morphosyntax_v2 import AS, CACHE, CL, DG, HERE, MARKERS, WORDS, reader
sys.path.insert(0, str(HERE.parent))
import slot_rules as rules

YEARS = range(2016, 2023)
CANON = (*MARKERS[AS][:4], "晒/曬")
VERN = ("勁", "超", "咁", "有啲")
NEUT = ("好", "非常", "十分", "比較", "更加")
REST = ("幾", "太", "夠", "最")
REPS, SEED = 2000, 17427
MC_REPS, MC_SEED = 9999, 17428
FILES = {CL: "classifier_selection_v2.csv", AS: "aspect_aktionsart_v2.csv",
         DG: "degree_intensifier_v2.csv"}
BASE = HERE.parent / "diachronic_summary_v1.json"
LEX = HERE.parent / "hk_codeswitch_diachronic_lexicon_v1.csv"
OUT = HERE / "morphosyntax_deep_v2.json"


def modes(counts, markers):
    peak = max(counts[m] for m in markers)
    return "|".join(m for m in markers if counts[m] == peak) if peak else ""


def profile(slot, counts):
    total = sum(counts.values())
    d = {"n": total, **{"n_" + m: counts[m] for m in MARKERS[slot]}}
    if slot == CL:
        prob = [x / total for x in counts.values() if x]
        d.update(n_specific=total-counts["個"], ge_share=counts["個"]/total if total else None,
                 specific_share=(total-counts["個"])/total if total else None,
                 entropy_norm=-math.fsum(p*math.log(p) for p in prob)/math.log(len(MARKERS[CL])) if total else None,
                 modal_specific=modes(counts, MARKERS[CL][1:]))
    elif slot == AS:
        counts = counts.copy()
        counts[CANON[-1]] = counts["晒"] + counts["曬"]
        d.update(n_completive=counts[CANON[-1]], modal_aspect=modes(counts, CANON),
                 modal_share=max(counts[m] for m in CANON)/total if total else None)
    else:
        v, f, o = (sum(counts[m] for m in gp) for gp in (VERN, NEUT, REST))
        assert v+f+o == total
        d.update(n_vernacular=v, n_neutral=f, n_other=o,
                 vernacular_share_all=v/total if total else None,
                 neutral_share_all=f/total if total else None, other_share_all=o/total if total else None,
                 vernacular_share_named=v/(v+f) if v+f else None)
    return d


def tables(samples):
    # ALL scopes overlap. Within each scope the empty lemma is the marginal.
    by_slot = {s: defaultdict(Counter) for s in MARKERS}
    names = samples[0]["labels"] | samples[1]["labels"]
    for i, src in enumerate(samples):
        corpus = "forum" if i < 2 else "spoken"
        for year, board, lemma, slot, mark, n in src["cells"]:
            assert mark in MARKERS[slot] and lemma in WORDS[slot] and n > 0
            groups = [("pooled", 0, ""), (corpus, 0, "")]
            if corpus == "forum":
                assert year in YEARS
                groups.append((corpus, year, ""))
                if slot == CL:
                    name = names.get(str(board), f"Board {board}")
                    groups.extend([(corpus, 0, name), (corpus, year, name)])
            for group in groups:
                for item in ("", lemma):
                    by_slot[slot][(*group, item)][mark] += n
    for lemma in WORDS[AS]:
        by_slot[AS]["pooled", 0, "", lemma]  # explicit all-zero inventory rows
    return by_slot


def reconcile(samples, data, ref):
    targets = {r["slot"]: r for r in ref["slots"]}
    parity = {}
    for s in MARKERS:
        parity[s] = {}
        for corpus in ("forum", "spoken"):
            count = sum(data[s][corpus,0,"",""].values())
            old = targets[s][corpus + "_n"]
            assert count == old
            parity[s][corpus] = dict(scan=count, v1=old, delta=count-old)
        for y in YEARS:
            assert sum(data[s]["forum",y,"",""].values()) == targets[s][f"n_{y}"]
    with LEX.open(encoding="utf-8-sig", newline="") as f:
        lex_rows = [r for r in csv.DictReader(f) if r["slot"] in MARKERS]
    expected = {(r["slot"],r["item"]) for r in lex_rows}
    observed = {(s,k) for s,tab in data.items() for (c,y,b,k),counts in tab.items()
                if c == "pooled" and k and sum(counts.values())}
    assert expected == observed
    for row in lex_rows:
        tab, item = data[row["slot"]], row["item"]
        for c,y,col in [("spoken",0,"spoken_n"),("forum",0,"forum_n"),
                        *(("forum",y,f"n_{y}") for y in YEARS)]:
            assert sum(tab.get((c,y,"",item),{}).values()) == int(row[col])
    names = samples[0]["labels"] | samples[1]["labels"]
    board_counts = Counter()
    coverage = Counter()
    for i, (src, old) in enumerate(zip(samples, [*ref["archives"],ref["spoken"]], strict=True)):
        assert src["flow"] == old["flow"] and len(src["clusters"]) == old["bootstrap_clusters"]
        cluster_totals = np.sum(src["clusters"], axis=0)
        token_counts = Counter()
        for y,b,k,s,m,n in src["cells"]:
            token_counts[s,m] += n
            if i < 2:
                board_counts[y,b,s] += n
        assert list(cluster_totals) == [token_counts[s,m] for s in MARKERS for m in MARKERS[s]]
        for y,b,t,n in src["exposure"]:
            coverage[y,b,"tokens"] += t
            coverage[y,b,"records"] += n
    assert coverage[0,0,"tokens"] == ref["spoken"]["tokens"]
    assert coverage[0,0,"records"] == ref["spoken"]["flow"]["analyzed"]
    for row in ref["board_years"]:
        y,b = row["year"],row["board"]
        assert names.get(str(b), f"Board {b}") == row["name"]
        assert all(coverage[y,b,key] == row[key] for key in ("tokens","records"))
        assert all(board_counts[y,b,s] == row["hits"][s] for s in MARKERS)
    return dict(slots=parity, annual_slot_checks=len(YEARS)*3,
                lexical_slot_profiles=len(lex_rows), lexical_count_checks=len(lex_rows)*9,
                board_year_slot_checks=len(ref["board_years"])*3, flow_mismatches=0,
                cluster_marker_mismatches=0)


def trend_for_years(yearly, years_list):
    a = np.asarray(yearly, dtype=np.float64)
    y = np.asarray(years_list, dtype=np.float64)
    left, right = np.asarray(list(combinations(range(len(a)), 2))).T
    delta = a[right] - a[left]
    score = int(np.sign(delta).sum())
    perm = np.asarray(list(permutations(a)))
    null = np.sign(perm[:, right] - perm[:, left]).sum(axis=1)
    extreme = int(np.count_nonzero(abs(null) >= abs(score)))
    return dict(
        years=list(years_list),
        annual_values=list(a),
        sen_slope_per_year=float(np.median(delta / (y[right] - y[left]))),
        mk_score=score,
        mk_two_sided_p=extreme / len(null),
        extreme_permutations=extreme,
        permutations=len(null),
    )


def trend(yearly):
    return trend_for_years(yearly, list(YEARS))


def bootstrap(samples):
    # One draw per stratum and replicate for all contrasts. Keep zero-hit clusters.
    columns = [(s,m) for s in MARKERS for m in MARKERS[s]]
    rng = np.random.default_rng(SEED)
    points, draws = [], []
    for src in samples:
        mat = np.asarray(src["clusters"], dtype=np.float64)
        n = len(mat)
        weights = rng.multinomial(n, np.full(n, 1/n), size=REPS)
        points.append(mat.sum(axis=0))
        draws.append(weights @ mat)

    def values(arr, slot, numerator, denominator):
        x = sum(arr[...,columns.index((slot,m))] for m in numerator)
        y = sum(arr[...,columns.index((slot,m))] for m in denominator)
        return x, y

    def compare(slot, yes, no, share=False):
        pairs = []
        counts = {}
        for mats in (points, draws):
            rates = []
            for label, arr in (("forum",mats[0]+mats[1]),("spoken",mats[2])):
                x,y = values(arr, slot, yes, no)
                if mats is points:
                    counts[label] = dict(n=int(x), comparator_n=int(y), share=float(x/(x+y)))
                rates.append(x/(x+y) if share else np.log((x+.5)/(y+.5)))
            pairs.append(rates[1]-rates[0])
        lo, hi = np.quantile(pairs[1], [.025,.975], method="linear")
        return dict(**counts, metric="share_difference" if share else "log_odds_difference",
                    spoken_minus_forum=float(pairs[0]), ci_low=float(lo), ci_high=float(hi))

    aspect = {}
    for m in CANON:
        yes = ("晒","曬") if m == CANON[-1] else (m,)
        aspect[m] = compare(AS, yes, [j for j in MARKERS[AS] if j not in yes])
    return {CL: compare(CL, ("個",), MARKERS[CL][1:], True), AS: aspect, DG: compare(DG, VERN, NEUT)}


def association(tab):
    rows = []
    for (corpus, year, board, item), c in sorted(tab.items()):
        if corpus == "pooled" and item and sum(c.values()):
            rows.append([*(c[m] for m in CANON[:4]), c["晒"]+c["曬"]])
    table = np.array(rows)
    chi, p, df, exp = chi2_contingency(table, correction=False)
    # Avoid a misleading literal p=0 when scipy's float tail underflows.
    logp = float(mpmath.log10(mpmath.gammainc(df/2, chi/2, regularized=True)))
    rng = np.random.default_rng(MC_SEED)
    exceed = 0
    for i in range(0, MC_REPS, 100):
        draws = random_table.rvs(table.sum(axis=1), table.sum(axis=0),
                                 size=min(100,MC_REPS-i), method="patefield", random_state=rng)
        exceed += int(np.count_nonzero((((draws-exp)**2/exp).sum(axis=(1,2))) >= chi-1e-9))
    return dict(n=int(table.sum()), verb_rows=len(table), aspect_columns=len(CANON), chi_square=float(chi),
                df=int(df), asymptotic_p=float(p) if p else None, asymptotic_log10_p=logp,
                cramers_v=math.sqrt(chi/(table.sum()*min(table.shape[0]-1,table.shape[1]-1))),
                cells=table.size, expected_lt5=int((exp<5).sum()), expected_lt1=int((exp<1).sum()),
                fixed_margin_mc_extreme=exceed, fixed_margin_mc_reps=MC_REPS, fixed_margin_mc_seed=MC_SEED,
                fixed_margin_mc_p=(exceed+1)/(MC_REPS+1))


def summarize(samples, data, ref):
    g = [data[CL]["forum",y,"",""] for y in YEARS]
    degrees = [profile(DG,data[DG]["forum",y,"",""]) for y in YEARS]
    reg = {}
    for c in ("forum","spoken","pooled"):
        reg[c] = {s:profile(s, data[s][c,0,"",""]) for s in MARKERS}
    boards = sorted(((b, sum(v.values())) for (c,y,b,k),v in data[CL].items()
                     if c == "forum" and not y and b and not k), key=lambda x:(-x[1],x[0]))
    return dict(parity=reconcile(samples,data,ref), corpus_profiles=reg,
                classifier_top_boards=[dict(board=b, **profile(CL,data[CL]["forum",0,b,""])) for b,n in boards[:10]],
                scan=[dict(stratum=stratum,flow=s["flow"],bootstrap_clusters=len(s["clusters"]),
                           tokens=sum(row[2] for row in s["exposure"]))
                      for s,stratum in zip(samples,("forum_archive_1","forum_archive_2","spoken_shards"))],
                contrasts=bootstrap(samples), verb_aspect_independence_pooled=association(data[AS]),
                forum_trends=dict(ge_share=trend([v["個"]/sum(v.values()) for v in g]),
                                  vernacular_share_named=trend([r["vernacular_share_named"] for r in degrees]),
                                  vernacular_share_all=trend([r["n_vernacular"]/r["n"] for r in degrees]),
                                  neutral_share_all=trend([r["n_neutral"]/r["n"] for r in degrees]),
                                  vernacular_vs_neutral_log_odds=trend([math.log((r["n_vernacular"]+.5)/(r["n_neutral"]+.5)) for r in degrees])),
                parameters=dict(replicates=REPS,seed=SEED,rng="PCG64",ci_level=.95,ci_quantiles="linear percentile",
                                log_odds_cell_add=.5,normalized_entropy_base=17,window_mib=12,xz_block_stride=5,
                                degree_vernacular=VERN,degree_neutral=NEUT,degree_other=REST,
                                aspect_columns=CANON,numpy=np.__version__,scipy=scipy.__version__),
                source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                               [BASE,LEX,*(HERE.parent / f for f in ("slot_rules.py","archive_windows.py","scan_corpora.py","run_diachronic_codeswitch_v1.py"))]})


def export_tables(data):
    audits = {}
    for slot, tab in data.items():
        fields = ["corpus","year","board","lemma",*profile(slot,Counter()).keys()]
        path = HERE/FILES[slot]
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fields)
            w.writeheader()
            for (corpus,y,b,k),counts in sorted(tab.items()):
                w.writerow(dict(corpus=corpus,year=y or "",board=b,lemma=k,**profile(slot,counts)))
        seen = set()
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = csv.DictReader(f)
            assert rows.fieldnames == fields
            for r in rows:
                c,y,b,k = key = r["corpus"],int(r["year"] or 0),r["board"],r["lemma"]
                assert key not in seen and key in tab
                assert c in {"forum","spoken","pooled"} and (not y or y in YEARS)
                assert not b or b in reader.BOARDS or (b.startswith("Board ") and b[6:].isascii() and b[6:].isdigit())
                assert not k or k in WORDS[slot]
                counts = Counter({m:int(r["n_"+m]) for m in MARKERS[slot]})
                assert counts == tab[key] and sum(counts.values()) == int(r["n"])
                for col,v in profile(slot,counts).items():
                    if isinstance(v,float):
                        assert math.isclose(float(r[col]),v,abs_tol=1e-14)
                    else:
                        assert r[col] == ("" if v is None else str(v))
                seen.add(key)
        assert seen == set(tab)
        audits[slot] = dict(file=path.name,rows=len(seen),columns=fields,duplicate_keys=0,
                            marker_total_errors=0,profile_errors=0,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return audits


def compute_common_noun_standardized():
    with (HERE / FILES[CL]).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    by_cl = {
        (r["corpus"], r["lemma"]): r
        for r in rows
        if r["year"] == "" and r["board"] == "" and r["lemma"] != ""
    }
    common = []
    for lem in sorted({k[1] for k in by_cl}):
        rf = by_cl.get(("forum", lem))
        rs = by_cl.get(("spoken", lem))
        if rf and rs:
            ef = int(rf["n"]) - int(rf["n_啲"])
            es = int(rs["n"]) - int(rs["n_啲"])
            if ef > 0 and es > 0:
                common.append((lem, ef, int(rf["n_個"]), es, int(rs["n_個"])))
    w_sum = sum(ef + es for _, ef, _, es, _ in common)
    pf_forum = sum((ef + es) * (gf / ef) for _, ef, gf, es, _ in common) / w_sum
    pf_spoken = sum((ef + es) * (gs / es) for _, ef, _, es, gs in common) / w_sum
    eq_forum = sum(gf / ef for _, ef, gf, es, _ in common) / len(common)
    eq_spoken = sum(gs / es for _, ef, _, es, gs in common) / len(common)
    return {
        "n_common_nouns": len(common),
        "pooled_frequency_weighted": {
            "weight_rule": "same pooled eligible-token weights (n_forum + n_spoken ex-啲) across both registers",
            "pooled_eligible_tokens": w_sum,
            "forum_ge_share": float(pf_forum),
            "spoken_ge_share": float(pf_spoken),
            "spoken_minus_forum_pp": float((pf_spoken - pf_forum) * 100.0),
        },
        "equal_noun_vote_weighted": {
            "weight_rule": "1 equal vote per shared noun across all common nouns ex-啲",
            "n_nouns": len(common),
            "forum_ge_share": float(eq_forum),
            "spoken_ge_share": float(eq_spoken),
            "spoken_minus_forum_pp": float((eq_spoken - eq_forum) * 100.0),
        },
    }


def compute_diachronic_sensitivities(ref):
    slots_order = [r["slot"] for r in ref["slots"]]
    slots_map = {r["slot"]: r for r in ref["slots"]}
    yrs5 = [2017, 2018, 2019, 2020, 2021]
    five_yr = {}
    p5_list = []
    for sl in slots_order:
        tr = trend_for_years([slots_map[sl][f"per10k_{y}"] for y in yrs5], yrs5)
        five_yr[sl] = tr
        p5_list.append(tr["mk_two_sided_p"])
    for sl, q in zip(slots_order, false_discovery_control(p5_list)):
        five_yr[sl]["bh_q_7frames"] = float(q)

    yrs7 = list(YEARS)
    fb_tokens = sum(ref["fixed_board_weights"].values())
    fb_share = fb_tokens / ref["forum_tokens"]
    fixed_board = {}
    pfb_list = []
    for sl in slots_order:
        tr = trend_for_years([ref["fixed_board_per10k"][sl][str(y)] for y in yrs7], yrs7)
        fixed_board[sl] = tr
        pfb_list.append(tr["mk_two_sided_p"])
    for sl, q in zip(slots_order, false_discovery_control(pfb_list)):
        fixed_board[sl]["bh_q_7frames"] = float(q)

    with LEX.open(encoding="utf-8-sig", newline="") as f:
        lex = list(csv.DictReader(f))
    lex_map = {(r["item"], r["slot"]): r for r in lex}
    dt = slots_map["discourse_tag"]
    ok_r = lex_map[("ok", "discourse_tag")]
    btw_r = lex_map[("btw", "discourse_tag")]
    res_f = dt["forum_n"] - int(ok_r["forum_n"]) - int(btw_r["forum_n"])
    res_s = dt["spoken_n"] - int(ok_r["spoken_n"]) - int(btw_r["spoken_n"])
    rate_res_f = 10000.0 * res_f / ref["forum_tokens"]
    rate_res_s = 10000.0 * res_s / ref["spoken"]["tokens"]
    return {
        "five_complete_years_2017_2021": five_yr,
        "fixed_11_board_7yr": {
            "n_boards": len(ref["fixed_board_weights"]),
            "tokens": fb_tokens,
            "forum_token_share": float(fb_share),
            "frames": fixed_board,
        },
        "discourse_tag_without_ok_btw": {
            "forum_all_hits": dt["forum_n"],
            "spoken_all_hits": dt["spoken_n"],
            "all_rate_ratio_spoken_over_forum": float(dt["spoken_per10k"] / dt["forum_per10k"]),
            "forum_residual_hits": res_f,
            "spoken_residual_hits": res_s,
            "forum_residual_per10k": float(rate_res_f),
            "spoken_residual_per10k": float(rate_res_s),
            "residual_rate_ratio_spoken_over_forum": float(rate_res_s / rate_res_f),
        },
    }


def compute_eligibility_audit():
    with LEX.open(encoding="utf-8-sig", newline="") as f:
        lex = list(csv.DictReader(f))
    obs = defaultdict(dict)
    for r in lex:
        obs[r["item"]][r["slot"]] = int(r["forum_n"]) + int(r["spoken_n"])

    action_frames = ("classifier_noun", "verb_aspect", "verb_delimitative", "verb_object", "light_verb")
    elig_by_item = {}
    for item in sorted(rules.VOCAB):
        frames = []
        if item in rules.VERBS:
            frames.extend(["verb_aspect", "verb_delimitative", "verb_object"])
        if item in rules.LIGHT:
            frames.append("light_verb")
        if item in rules.ADJS:
            frames.append("degree_adjective")
        if item in rules.NOUNS:
            frames.append("classifier_noun")
        if item in rules.TAGS:
            frames.append("discourse_tag")
        elig_by_item[item] = sorted(frames)

    zero_elig = sorted(k for k, v in elig_by_item.items() if not v)
    five_action_elig = sorted(k for k, v in elig_by_item.items() if set(action_frames).issubset(v))
    five_action_ge5 = sorted(
        k for k in five_action_elig if all(obs[k].get(sl, 0) >= 5 for sl in action_frames)
    )
    return {
        "inventory_size": len(rules.VOCAB),
        "zero_frame_eligible_items": zero_elig,
        "five_action_eligible_items": five_action_elig,
        "five_action_observed_items": sorted(k for k in five_action_elig if all(obs[k].get(sl, 0) > 0 for sl in action_frames)),
        "five_action_ge5_all_frames": five_action_ge5,
        "check_eligible_frames": elig_by_item["check"],
        "eligible_frames_by_item": elig_by_item,
    }


def main():
    from figures_morphosyntax_v2 import render
    from verify_morphosyntax_v2 import verify
    ref = json.loads(BASE.read_bytes())
    if CACHE.exists():
        samples = json.loads(CACHE.read_bytes())
        data = tables(samples)
        summary = summarize(samples, data, ref)
        summary["csv_checks"] = export_tables(data)
        # Anonymous sufficient statistics allow CI replication without the source archives.
        summary["bootstrap_inputs"] = dict(columns=[s+"/"+m for s in MARKERS for m in MARKERS[s]],
                                           strata=[s["clusters"] for s in samples])
        summary["figures"] = render(summary, data)
    else:
        assert OUT.exists(), f"Missing both {CACHE.name} and {OUT.name}"
        summary = json.loads(OUT.read_text(encoding="utf-8"))
    summary.pop("common_noun_equal_weighted", None)
    summary["common_noun_standardized"] = compute_common_noun_standardized()
    summary["diachronic_sensitivities"] = compute_diachronic_sensitivities(ref)
    summary["eligibility_audit"] = compute_eligibility_audit()
    OUT.write_text(json.dumps(summary,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n", encoding="utf8")
    verify()


if __name__ == "__main__":
    main()
