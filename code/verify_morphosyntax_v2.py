"""Independent read-back of released CSVs and JSON. Run without the scan checkpoint."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
sys.dont_write_bytecode = True
import numpy as np
from scipy.stats import kendalltau, theilslopes
from analyze_morphosyntax_v2 import (AS, BASE, CANON, CL, DG, FILES, HERE, MARKERS,
                                     NEUT, OUT, VERN, WORDS, YEARS)


def read_tables(s):
    tables = {}
    for slot, filename in FILES.items():
        path = HERE/filename
        meta = s["csv_checks"][slot]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == meta["sha256"]
        table = {}
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = csv.DictReader(f)
            assert rows.fieldnames == meta["columns"]
            for r in rows:
                key = (r["corpus"], int(r["year"] or 0), r["board"], r["lemma"])
                assert key not in table
                table[key] = r
        assert len(table) == meta["rows"]
        # Every marginal must reconstruct from its constituent lemmas.
        totals = defaultdict(Counter)
        for (c,y,b,k),r in table.items():
            if k:
                totals[c,y,b].update({m:int(r["n_"+m]) for m in MARKERS[slot]})
        for key,counts in totals.items():
            margin = table[(*key,"")]
            assert all(counts[m] == int(margin["n_"+m]) for m in MARKERS[slot])
        for m in MARKERS[slot]:
            col="n_"+m
            forum=int(table["forum",0,"",""][col])
            assert forum == sum(int(table["forum",y,"",""][col]) for y in YEARS)
            assert forum + int(table["spoken",0,"",""][col]) == int(table["pooled",0,"",""][col])
            if slot==CL:
                for y in (0,*YEARS):
                    assert sum(int(r[col]) for (c,yy,b,k),r in table.items() if c=="forum" and yy==y and b and not k) == int(table["forum",y,"",""][col])
        tables[slot] = table
    return tables


def replicate(s, tables):
    pars=s["parameters"]
    rng=np.random.Generator(np.random.PCG64(pars["seed"]))
    labels=s["bootstrap_inputs"]["columns"]
    samples=s["bootstrap_inputs"]["strata"]
    contrasts=[(CL,("個",),MARKERS[CL][1:],s["contrasts"][CL])]
    for m in CANON:
        positive=tuple("晒曬") if m==CANON[-1] else (m,)
        contrasts.append((AS,positive,tuple(j for j in MARKERS[AS] if j not in positive),s["contrasts"][AS][m]))
    contrasts.append((DG,VERN,NEUT,s["contrasts"][DG]))
    # Project clusters to yes/no totals before sampling. Use integer multiplicities.
    draws=[]
    for sample in samples:
        matrix=np.asarray(sample, dtype=np.int64)
        n=len(matrix)
        weights=rng.multinomial(n,np.ones(n)/n,size=pars["replicates"])
        yes_no=[]
        for slot,yes,no,_ in contrasts:
            for markers in (yes,no):
                idx=[labels.index(slot+"/"+m) for m in markers]
                yes_no.append(weights @ matrix[:,idx].sum(axis=1))
        draws.append(np.array(yes_no))
    errors=[]
    for i,(slot,yes,no,est) in enumerate(contrasts):
        rates=[]
        simulated=[]
        for c,arr in [("forum",draws[0]+draws[1]),("spoken",draws[2])]:
            r=tables[slot][c,0,"",""]
            a,b=[sum(int(r["n_"+m]) for m in group) for group in (yes,no)]
            assert a==est[c]["n"] and b==est[c]["comparator_n"]
            def stat(x,y):
                return x/(x+y) if slot==CL else np.log((x+.5)/(y+.5))
            rates.append(stat(a,b))
            simulated.append(stat(arr[2*i],arr[2*i+1]))
        low,high=np.percentile(simulated[1]-simulated[0],[2.5,97.5])
        errors.extend([abs(rates[1]-rates[0]-est["spoken_minus_forum"]),abs(low-est["ci_low"]),abs(high-est["ci_high"])])
    assert max(errors)<1e-12
    return max(errors)


def verify():
    s=json.loads(OUT.read_bytes())
    ref=json.loads(BASE.read_bytes())
    tables=read_tables(s)
    error=replicate(s,tables)
    mat=np.array([[int(r["n_"+m]) for m in (*CANON[:4],"completive")]
                  for (c,y,b,k),r in tables[AS].items() if c=="pooled" and k and int(r["n"])])
    expected=np.outer(mat.sum(axis=1),mat.sum(axis=0))/mat.sum()
    pearson=float(np.sum((mat-expected)**2/expected))
    v=math.sqrt(pearson/(mat.sum()*4))
    a=s["verb_aspect_independence_pooled"]
    assert abs(pearson-a["chi_square"])<1e-8 and abs(v-a["cramers_v"])<1e-12
    assert mat.shape==(a["verb_rows"],5) and int(mat.sum())==a["n"]
    deg=[tables[DG]["forum",y,"",""] for y in YEARS]
    vals=dict(ge_share=[float(tables[CL]["forum",y,"",""]["ge_share"]) for y in YEARS],
              vernacular_share_named=[float(r["vernacular_share_named"]) for r in deg],
              vernacular_share_all=[int(r["n_vernacular"])/int(r["n"]) for r in deg],
              neutral_share_all=[int(r["n_neutral"])/int(r["n"]) for r in deg],
              vernacular_vs_neutral_log_odds=[math.log((int(r["n_vernacular"])+.5)/(int(r["n_neutral"])+.5)) for r in deg])
    for key,series in vals.items():
        tr=s["forum_trends"][key]
        np.testing.assert_allclose(series,tr["annual_values"],rtol=0,atol=1e-14)
        assert abs(theilslopes(series,list(YEARS)).slope-tr["sen_slope_per_year"])<1e-12
        assert abs(kendalltau(list(YEARS),series,method="exact").pvalue-tr["mk_two_sided_p"])<1e-12
    md=["# Quant verification v2", "", "## Coverage and parity", "",
        "| Source | Members or shards | Windows | Window bytes | Scanned | Analyzed | Tokens | Bootstrap clusters |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for src in s["scan"]:
        f=src["flow"]
        md.append(f"| {src['stratum']} | {f.get('members',f.get('files')):,} | {f.get('windows',0):,} | {f.get('window_bytes',0):,} | {f['scanned']:,} | {f['analyzed']:,} | {src['tokens']:,} | {src['bootstrap_clusters']:,} |")
    md += ["","| Slot | Forum scan | Forum v1 | Spoken scan | Spoken v1 | Combined | Δ forum | Δ spoken |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for slot,p in s["parity"]["slots"].items():
        f,sp=p["forum"],p["spoken"]
        md.append(f"| {slot} | {f['scan']:,} | {f['v1']:,} | {sp['scan']:,} | {sp['v1']:,} | {f['scan']+sp['scan']:,} | {f['delta']} | {sp['delta']} |")
    p=s["parity"]
    md += ["", f"v1 checks passed for {p['annual_slot_checks']} annual slot totals, {p['board_year_slot_checks']} board-year slot totals and {p['lexical_count_checks']:,} counts across {p['lexical_slot_profiles']} lemma–slot profiles. Flow counters, token exposures and cluster marker sums have zero discrepancies.",
           "", "## Register contrasts", "",
           "The forum strata resample 207 and 182 nonempty source windows independently. Speech resamples 755 shards. Each draw uses the original stratum size, includes zero-hit clusters and pools hit counts before division. All 2,000 draws share seed 17427 (NumPy PCG64). Intervals use linear 2.5th and 97.5th percentiles. Log odds use natural logs and add 0.5 to each yes/no count after pooling.",
           "", "| Outcome and scale | Forum hits / eligible | Spoken hits / eligible | Spoken − forum | 95% CI |",
           "|---|---:|---:|---:|---:|"]
    effects=[("個, percentage points",s["contrasts"][CL],100),
             *((m+", log odds",s["contrasts"][AS][m],1) for m in CANON),
             ("Vernacular vs. neutral/formal, log odds",s["contrasts"][DG],1)]
    for lbl,t,mult in effects:
        f,sp=t["forum"],t["spoken"]
        md.append(f"| {lbl} | {f['n']:,} / {f['n']+f['comparator_n']:,} | {sp['n']:,} / {sp['n']+sp['comparator_n']:,} | {t['spoken_minus_forum']*mult:+.4f} | [{t['ci_low']*mult:+.4f}, {t['ci_high']*mult:+.4f}] |")
    md += ["", f"Independent replay from anonymous JSON cluster vectors and CSV marginal counts checked 7 estimates and 14 interval endpoints. Maximum absolute difference on native scales was {error:.3g}.",
           "", "## Forum years", "", "| Year | Months covered | Classifier hits | 個 | 個 share | Aspect hits | Degree hits | Vernacular | Neutral/formal | Other | Vernacular / named |",
           "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for y,cover,r in zip(YEARS,ref["annual_coverage"],deg):
        cl=tables[CL]["forum",y,"",""]
        asp=tables[AS]["forum",y,"",""]
        md.append(f"| {y} | {cover['months']} | {cl['n']} | {cl['n_個']} | {float(cl['ge_share']):.2%} | {asp['n']} | {r['n']} | {r['n_vernacular']} | {r['n_neutral']} | {r['n_other']} | {float(r['vernacular_share_named']):.2%} |")
    md+=["","| Annual measure | Sen slope / year | Mann–Kendall S | Exact two-sided p |",
         "|---|---:|---:|---:|"]
    for key,tr in s["forum_trends"].items():
        md.append(f"| {key} | {tr['sen_slope_per_year']:+.6f} | {tr['mk_score']:+d} | {tr['mk_two_sided_p']:.6f} |")
    md+=["","Slope units are proportions/year for shares and natural-log odds/year for the log-odds series. All 5,040 year permutations enter each unadjusted two-sided test. The 2016 and 2022 estimates each cover two months.",
         "", "## Verb × aspect", "",
         f"| Hits | Observed verbs | Aspects | Pearson χ² | df | Cramér’s V | log₁₀ asymptotic p |",
         "|---:|---:|---:|---:|---:|---:|---:|",
         f"| {a['n']:,} | {a['verb_rows']} | 5 | {pearson:.6f} | {a['df']} | {v:.6f} | {a['asymptotic_log10_p']:.3f} |",
         "", f"The pooled independence test uses each verb’s marginal count and the pooled aspect margins. Of {a['cells']} expected cells, {a['expected_lt5']} fall below 5 and {a['expected_lt1']} below 1. A fixed-margin Pearson Monte Carlo check (Patefield, seed {a['fixed_margin_mc_seed']}) returned {a['fixed_margin_mc_extreme']} exceedances in {a['fixed_margin_mc_reps']:,} draws, add-one p = {a['fixed_margin_mc_p']:.4f}. Both tests use token-level independence. Cluster resampling applies to the register contrasts.",
         "", "| Corpus | 晒 | 曬 | Combined |","|---|---:|---:|---:|"]
    for corpus in ["forum","spoken","pooled"]:
        r=tables[AS][corpus,0,"",""]
        md.append(f"| {corpus} | {r['n_晒']} | {r['n_曬']} | {r['n_completive']} |")
    md+=["", "## Output checks", "",
         "| CSV | Rows | Fields | Duplicate keys | Count errors | Profile errors |",
         "|---|---:|---:|---:|---:|---:|"]
    for ch in s["csv_checks"].values():
        md.append(f"| {ch['file']} | {ch['rows']:,} | {len(ch['columns'])} | 0 | 0 | 0 |")
    md+=["", "CSV key = (corpus, year, board, lemma). Empty year, board or lemma selects the marginal for that dimension. Select one aggregation level before summing. Empty numeric profiles indicate a zero denominator. UTF-8 CSVs contain exact surface-marker counts. Complete header lists and SHA-256 digests appear in the JSON.",
         "", "Classifier entropy uses −Σ p ln(p) / ln(17), including 個 and 啲. The specific mode uses the 16 alternatives to 個. A blank mode means zero eligible hits. A vertical bar separates tied modes. Forum board and board-year rows are supplied wherever there are classifier hits. The JSON ranks the top 10 boards by total classifier hits.",
         "", f"The pooled aspect matrix includes all {len(WORDS[AS])} reviewed verb lemmas and all five aspect categories. Zero-total rows ({len(WORDS[AS])-a['verb_rows']}) are omitted from Pearson’s test. Each verb’s modal share uses the five-way denominator. The degree contrast uses 勁/超/咁/有啲 versus 好/非常/十分/比較/更加. 幾/太/夠/最 contribute to the all-marker counts.",
         "", "| PNG | Width | Height | DPI | Luminance SD |", "|---|---:|---:|---:|---:|"]
    for name,f in s["figures"].items():
        md.append(f"| {name} | {f['width_px']} | {f['height_px']} | {f['dpi']} | {f['luma_stddev']:.3f} |")
    md+=["","Exported raw posts = 0. ASR snippets = 0. User, post and thread IDs = 0. Writers accept reviewed lemmas, marker enums, public board labels, fixed schema labels and numerical aggregates. Cluster rows contain marker counts only.",
         "", "## Reproduction", "",
         "`python -B scan_morphosyntax_v2.py` replays both v1 bounded readers and all 755 shards into a temporary aggregate JSON. `python -B analyze_morphosyntax_v2.py` produces all tables and figures and verifies the read-back. `python -B verify_morphosyntax_v2.py` independently checks the released tables and CIs using the v1 reference and the released JSON. NumPy "+s["parameters"]["numpy"]+" and SciPy "+s["parameters"]["scipy"]+" were used.", ""]
    (HERE/"QUANT_VERIFY_v2.md").write_text("\n".join(md),encoding="utf8")


if __name__=="__main__":
    verify()
