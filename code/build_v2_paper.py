"""Build the Paper A v2.0 manuscript directly from frozen Stage-1 and Stage-2 JSON/CSV outputs.

Run: python -X utf8 build_v2_paper.py
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from scipy.stats import chi2_contingency

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent

SUMMARY_V1 = PARENT / "diachronic_summary_v1.json"
LEXICON_V1 = PARENT / "hk_codeswitch_diachronic_lexicon_v1.csv"
MORPH_V2 = HERE / "morphosyntax_deep_v2.json"
HIGHLIGHTS_V2 = HERE / "linguistic_highlights_v2.json"
CL_CSV = HERE / "classifier_selection_v2.csv"
AS_CSV = HERE / "aspect_aktionsart_v2.csv"
DG_CSV = HERE / "degree_intensifier_v2.csv"
AUDIT_MANIFEST = HERE / "_INTERNAL_precision_audit" / "sampling_manifest.json"
LLM_AUDIT_JSON = HERE / "llm_precision_audit_summary_v2.json"
OUT_MD = HERE / "hk_codeswitch_diachronic_v2.0.md"


def md_table(headers: list[str], rows: list[list[object]], left_cols: set[int] | None = None) -> str:
    left = left_cols if left_cols is not None else {0}
    align = ["---" if i in left else "---:" for i in range(len(headers))]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(align) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(lines)


def fmt_pct(x: float, digits: int = 2) -> str:
    return f"{100.0 * x:.{digits}f}%"


def fmt_date_span(d1: str, d2: str) -> str:
    dt1 = date.fromisoformat(d1)
    dt2 = date.fromisoformat(d2)
    nb = "\u00a0"
    if dt1.year == dt2.year:
        return f"{dt1.strftime('%b')}{nb}{dt1.day}{nb}\u2013{nb}{dt2.strftime('%b')}{nb}{dt2.day},{nb}{dt2.year}"
    return f"{dt1.strftime('%b')}{nb}{dt1.day},{nb}{dt1.year}{nb}\u2013{nb}{dt2.strftime('%b')}{nb}{dt2.day},{nb}{dt2.year}"


def load_all() -> dict:
    s1 = json.loads(SUMMARY_V1.read_text(encoding="utf-8"))
    m2 = json.loads(MORPH_V2.read_text(encoding="utf-8"))
    lh = json.loads(HIGHLIGHTS_V2.read_text(encoding="utf-8"))
    am = json.loads(AUDIT_MANIFEST.read_text(encoding="utf-8"))
    la = json.loads(LLM_AUDIT_JSON.read_text(encoding="utf-8"))

    with LEXICON_V1.open(encoding="utf-8-sig", newline="") as f:
        lex = list(csv.DictReader(f))
    with CL_CSV.open(encoding="utf-8-sig", newline="") as f:
        cl_rows = list(csv.DictReader(f))
    with AS_CSV.open(encoding="utf-8-sig", newline="") as f:
        as_rows = list(csv.DictReader(f))
    with DG_CSV.open(encoding="utf-8-sig", newline="") as f:
        dg_rows = list(csv.DictReader(f))

    return {
        "s1": s1,
        "m2": m2,
        "lh": lh,
        "am": am,
        "la": la,
        "lex": lex,
        "cl_rows": cl_rows,
        "as_rows": as_rows,
        "dg_rows": dg_rows,
    }


def build_markdown(d: dict) -> str:
    s1 = d["s1"]
    m2 = d["m2"]
    lh = d["lh"]
    am = d["am"]
    la = d["la"]
    lex = d["lex"]
    cl_rows = d["cl_rows"]
    as_rows = d["as_rows"]
    dg_rows = d["dg_rows"]

    yrs = s1["years"]
    first_yr, last_yr = yrs[0], yrs[-1]
    cov = s1["annual_coverage"]
    first_cov, last_cov = cov[0], cov[-1]

    arc = s1["archives"]
    arc_total = lambda key: sum(a["flow"].get(key, 0) for a in arc)
    spoken = s1["spoken"]
    params = s1["parameters"]

    # Archive provenance shares for 2019 vs 2020
    a1_2019 = arc[0]["dated_by_year"]["2019"]
    a2_2019 = arc[1]["dated_by_year"]["2019"]
    a1_2020 = arc[0]["dated_by_year"]["2020"]
    a2_2020 = arc[1]["dated_by_year"]["2020"]
    pct_a1_2019 = 100.0 * a1_2019 / (a1_2019 + a2_2019)
    pct_a2_2020 = 100.0 * a2_2020 / (a1_2020 + a2_2020)

    slots = {r["slot"]: r for r in s1["slots"]}
    slot_cn = slots["classifier_noun"]
    slot_va = slots["verb_aspect"]
    slot_vo = slots["verb_object"]
    slot_vd = slots["verb_delimitative"]
    slot_lv = slots["light_verb"]
    slot_dg = slots["degree_adjective"]
    slot_dt = slots["discourse_tag"]

    lex_by_pair = {(r["item"], r["slot"]): r for r in lex}
    ok_row = lex_by_pair[("ok", "discourse_tag")]
    btw_row = lex_by_pair[("btw", "discourse_tag")]
    post_cl = lex_by_pair[("post", "classifier_noun")]
    keep_va = lex_by_pair[("keep", "verb_aspect")]
    bill_cl = lex_by_pair[("bill", "classifier_noun")]

    # Multi-frame lemma aggregations & eligibility audit
    by_item = defaultdict(list)
    verbal_by_item = defaultdict(set)
    for r in lex:
        by_item[r["item"]].append(r)
        if r["slot"].startswith("verb_") or r["slot"] == "light_verb":
            verbal_by_item[r["item"]].add(r["slot"])

    ge3_lemmas = sum(1 for v in by_item.values() if len({x["slot"] for x in v}) >= 3)
    ge3_verbal = sum(1 for v in verbal_by_item.values() if len(v) >= 3)
    unobserved_inv = s1["inventory_size"] - s1["lexical_types"]

    elig_audit = m2["eligibility_audit"]
    elig_map = elig_audit["eligible_frames_by_item"]
    five_action_elig = elig_audit["five_action_eligible_items"]
    five_action_obs = elig_audit["five_action_observed_items"]
    five_action_ge5 = elig_audit["five_action_ge5_all_frames"]
    zero_elig_items = elig_audit["zero_frame_eligible_items"]

    five_frame_items = sorted(
        [
            (k, sum(int(x["forum_n"]) + int(x["spoken_n"]) for x in v), {x["slot"]: x for x in v})
            for k, v in by_item.items()
            if len({x["slot"] for x in v}) == 5
        ],
        key=lambda t: -t[1],
    )
    four_frame_items = sorted(
        [
            (k, sum(int(x["forum_n"]) + int(x["spoken_n"]) for x in v), {x["slot"]: x for x in v})
            for k, v in by_item.items()
            if len({x["slot"] for x in v}) == 4
        ],
        key=lambda t: -t[1],
    )

    # Classifier decomposition metrics + 3-way split + leave-one-noun-out + 462-common-noun contrast
    cl_prof = m2["corpus_profiles"]
    cl_forum = cl_prof["forum"]["classifier_noun"]
    cl_spoken = cl_prof["spoken"]["classifier_noun"]
    cl_pooled = cl_prof["pooled"]["classifier_noun"]
    cl_contrast = m2["contrasts"]["classifier_noun"]
    cl_trend = m2["forum_trends"]["ge_share"]
    std_cn = m2["common_noun_standardized"]
    pf_cn = std_cn["pooled_frequency_weighted"]
    eq_cn = std_cn["equal_noun_vote_weighted"]

    cl_pooled_lemmas = {
        r["lemma"]: r
        for r in cl_rows
        if r["corpus"] == "pooled" and r["year"] == "" and r["board"] == "" and r["lemma"] != ""
    }
    cl_corp_lemmas = {
        (r["corpus"], r["lemma"]): r
        for r in cl_rows
        if r["corpus"] in ("forum", "spoken") and r["year"] == "" and r["board"] == "" and r["lemma"] != ""
    }
    cl_board_lemmas = {
        (r["board"], r["lemma"]): r
        for r in cl_rows
        if r["corpus"] == "forum" and r["year"] == "" and r["board"] != "" and r["lemma"] != ""
    }
    cl_2019_bill_boards = {
        r["board"]: int(r["n"])
        for r in cl_rows
        if r["corpus"] == "forum" and r["year"] == "2019" and r["board"] != "" and r["lemma"] == "bill"
    }
    bill_2019_shishi = cl_2019_bill_boards["時事台"]

    post_cl_row = cl_pooled_lemmas["post"]
    post_cl_ge_n = int(post_cl_row["n_個"])
    post_cl_n = int(post_cl_row["n"])
    post_total_4frame = sum(int(x["forum_n"]) + int(x["spoken_n"]) for x in by_item["post"])
    post_cl_pct_of_post = 100.0 * post_cl_n / post_total_4frame
    post_cl_ge_pct = 100.0 * post_cl_ge_n / post_cl_n
    post_ge_of_all_post_pct = 100.0 * post_cl_ge_n / post_total_4frame

    def cl_marker_pct(lemma: str, col: str) -> float:
        r = cl_pooled_lemmas[lemma]
        return 100.0 * int(r[col]) / int(r["n"])

    app_ge_pct = cl_marker_pct("app", "n_個")
    video_ge_pct = cl_marker_pct("video", "n_個")
    point_ge_pct = cl_marker_pct("point", "n_個")
    channel_ge_pct = cl_marker_pct("channel", "n_個")

    game_cl_row = cl_pooled_lemmas["game"]
    game_cl_zek = int(game_cl_row["n_隻"])
    game_cl_n = int(game_cl_row["n"])
    game_zek_pct = 100.0 * game_cl_zek / game_cl_n
    game_ge_pct = 100.0 * int(game_cl_row["n_個"]) / game_cl_n
    game_forum_n = int(cl_corp_lemmas[("forum", "game")]["n"])
    game_spoken_n = int(cl_corp_lemmas[("spoken", "game")]["n"])
    game_youxi_n = int(cl_board_lemmas[("遊戲台", "game")]["n"])
    game_board9_n = int(cl_board_lemmas[("Board 9", "game")]["n"])

    link_cl_row = cl_pooled_lemmas["link"]
    link_cl_tiu = int(link_cl_row["n_條"])
    link_cl_n = int(link_cl_row["n"])
    link_tiu_pct = 100.0 * link_cl_tiu / link_cl_n
    link_ge_pct = 100.0 * int(link_cl_row["n_個"]) / link_cl_n

    def cl_threeway(prof: dict) -> dict:
        n = prof["n"]
        ge = prof["n_個"]
        di = prof["n_啲"]
        sortal = n - ge - di
        return {
            "n": n,
            "ge": ge,
            "di": di,
            "sortal": sortal,
            "ge_pct": ge / n,
            "di_pct": di / n,
            "sortal_pct": sortal / n,
            "ge_singular_pct": ge / (ge + sortal),
        }

    cl3_f = cl_threeway(cl_forum)
    cl3_s = cl_threeway(cl_spoken)
    ge_singular_diff_pp = (cl3_s["ge_singular_pct"] - cl3_f["ge_singular_pct"]) * 100.0

    def cl_drop(lemma: str) -> dict:
        out = {}
        for corp, prof in (("forum", cl_forum), ("spoken", cl_spoken)):
            row = cl_corp_lemmas.get((corp, lemma))
            dn = int(row["n"]) if row else 0
            dge = int(row["n_個"]) if row else 0
            ddi = int(row["n_啲"]) if row else 0
            n = prof["n"] - dn
            ge = prof["n_個"] - dge
            di = prof["n_啲"] - ddi
            sortal = n - ge - di
            out[corp] = {
                "ge_share": ge / n,
                "ge_singular": ge / (ge + sortal),
            }
        return {
            "forum_ge": out["forum"]["ge_share"],
            "spoken_ge": out["spoken"]["ge_share"],
            "diff_pp": (out["spoken"]["ge_share"] - out["forum"]["ge_share"]) * 100.0,
            "forum_sing": out["forum"]["ge_singular"],
            "spoken_sing": out["spoken"]["ge_singular"],
            "sing_diff_pp": (out["spoken"]["ge_singular"] - out["forum"]["ge_singular"]) * 100.0,
        }

    drop_game = cl_drop("game")
    drop_post = cl_drop("post")
    drop_link = cl_drop("link")

    # Full 512 observed-noun leave-one-out range (singular ex-啲)
    obs_cl_lemmas = sorted({lem for (_, lem) in cl_corp_lemmas})
    all_sing_diffs = [cl_drop(lem)["sing_diff_pp"] for lem in obs_cl_lemmas]
    min_sing_diff = min(all_sing_diffs)
    max_sing_diff = max(all_sing_diffs)

    # Aspect & degree decomposition metrics + leave-keep-out sensitivity
    as_forum = cl_prof["forum"]["verb_aspect"]
    as_spoken = cl_prof["spoken"]["verb_aspect"]
    as_pooled = cl_prof["pooled"]["verb_aspect"]
    as_indep = m2["verb_aspect_independence_pooled"]
    as_contrasts = m2["contrasts"]["verb_aspect"]
    as_pooled_lemmas = {
        r["lemma"]: r
        for r in as_rows
        if r["corpus"] == "pooled" and r["year"] == "" and r["board"] == "" and r["lemma"] != ""
    }
    as_zero_rows = sum(1 for r in as_pooled_lemmas.values() if int(r["n"]) == 0)
    post_as_row = as_pooled_lemmas["post"]
    post_as_gwo_zo = int(post_as_row["n_過"]) + int(post_as_row["n_咗"])

    no_keep_rows = [r for r in as_pooled_lemmas.values() if int(r["n"]) > 0 and r["lemma"] != "keep"]
    nk_mat = np.array(
        [[int(r["n_咗"]), int(r["n_緊"]), int(r["n_過"]), int(r["n_住"]), int(r["n_completive"])] for r in no_keep_rows]
    )
    nk_chi, _, nk_df, _ = chi2_contingency(nk_mat, correction=False)
    nk_v = float(np.sqrt(nk_chi / (nk_mat.sum() * (min(nk_mat.shape) - 1))))

    as_corp_keep = {
        r["corpus"]: r
        for r in as_rows
        if r["corpus"] in ("forum", "spoken") and r["year"] == "" and r["board"] == "" and r["lemma"] == "keep"
    }
    nk_f_tot = as_forum["n"] - int(as_corp_keep["forum"]["n"])
    nk_s_tot = as_spoken["n"] - int(as_corp_keep["spoken"]["n"])
    nk_f_zyu = as_forum["n_住"] - int(as_corp_keep["forum"]["n_住"])
    nk_s_zyu = as_spoken["n_住"] - int(as_corp_keep["spoken"]["n_住"])
    nk_f_zo = as_forum["n_咗"] - int(as_corp_keep["forum"]["n_咗"])
    nk_s_zo = as_spoken["n_咗"] - int(as_corp_keep["spoken"]["n_咗"])
    nk_lo_zyu = math.log((nk_s_zyu + 0.5) / (nk_s_tot - nk_s_zyu + 0.5)) - math.log(
        (nk_f_zyu + 0.5) / (nk_f_tot - nk_f_zyu + 0.5)
    )
    nk_lo_zo = math.log((nk_s_zo + 0.5) / (nk_s_tot - nk_s_zo + 0.5)) - math.log(
        (nk_f_zo + 0.5) / (nk_f_tot - nk_f_zo + 0.5)
    )

    dg_forum = cl_prof["forum"]["degree_adjective"]
    dg_spoken = cl_prof["spoken"]["degree_adjective"]
    dg_contrast = m2["contrasts"]["degree_adjective"]
    dg_trend_named = m2["forum_trends"]["vernacular_share_named"]
    dg_pooled_lemmas = {
        r["lemma"]: r
        for r in dg_rows
        if r["corpus"] == "pooled" and r["year"] == "" and r["board"] == "" and r["lemma"] != ""
    }

    # Board rates across slots
    by_board_hits = defaultdict(lambda: defaultdict(int))
    by_board_tokens = defaultdict(int)
    for cell in s1["board_years"]:
        bname = cell["name"]
        by_board_tokens[bname] += cell["tokens"]
        for sl in slots:
            by_board_hits[bname][sl] += cell["hits"][sl]

    def b_rate(bname: str, sl: str) -> float:
        return 10000.0 * by_board_hits[bname][sl] / by_board_tokens[bname]

    # Diachronic lexical & sensitivity stats
    candidates = [r for r in lex if r["bh_q"] != ""]
    strong_hits = [r for r in candidates if float(r["bh_q"]) <= params["fdr"]]
    min_lex_q = min(float(r["bh_q"]) for r in candidates)
    st_counts = s1["trend_counts"]

    sens = m2["diachronic_sensitivities"]
    dt_5yr = sens["five_complete_years_2017_2021"]["discourse_tag"]
    fb_meta = sens["fixed_11_board_7yr"]
    fb_dt = fb_meta["frames"]["discourse_tag"]
    fb_va = fb_meta["frames"]["verb_aspect"]
    dt_no_ob = sens["discourse_tag_without_ok_btw"]

    ok_forum_share = 100.0 * int(ok_row["forum_n"]) / slot_dt["forum_n"]
    ok_spoken_share = 100.0 * int(ok_row["spoken_n"]) / slot_dt["spoken_n"]
    btw_forum_share = 100.0 * int(btw_row["forum_n"]) / slot_dt["forum_n"]

    # Event shocks (true 4-year median)
    shocks = {(x["item"], x["slot"]): x for x in lh["event_shocks_top25"]}
    panel_sh = shocks[("panel", "classifier_noun")]
    gear_sh = shocks[("gear", "classifier_noun")]
    ban_sh = shocks[("ban", "verb_object")]
    deal_sh = shocks[("deal", "classifier_noun")]
    gym_sh = shocks[("gym", "classifier_noun")]
    hall_sh = shocks[("hall", "classifier_noun")]
    code_sh = shocks[("code", "classifier_noun")]

    spoken_skew_n = sum(1 for r in lex if int(r["record_support"]) >= 50 and float(r["ci_low"]) > 0)
    forum_skew_n = sum(1 for r in lex if int(r["record_support"]) >= 50 and float(r["ci_high"]) < 0)

    # Tables
    t1_rows = [
        [
            str(r["year"]),
            f"{r['dated']:,}",
            f"{r['records']:,}",
            f"{r['tokens']:,}",
            str(r["boards"]),
            str(r["months"]),
            fmt_date_span(r["first_day"], r["last_day"]),
        ]
        for r in cov
    ]
    t1_rows.append([
        "Forum total",
        f"{s1['forum_dated']:,}",
        f"{s1['forum_analyzed']:,}",
        f"{s1['forum_tokens']:,}",
        "35",
        "64",
        fmt_date_span(first_cov["first_day"], last_cov["last_day"]),
    ])
    t1_rows.append([
        "Spoken ASR",
        f"{spoken['flow']['scanned']:,}",
        f"{spoken['flow']['analyzed']:,}",
        f"{spoken['tokens']:,}",
        f"{spoken['flow']['files']} shards",
        "Pooled",
        "Undated speech pool",
    ])
    tbl1 = md_table(
        ["Source / Year", "Scanned", "Analyzed", "Tokens", "Boards / Shards", "Months", "Calendar Span"],
        t1_rows,
        left_cols={0, 6},
    )

    tbl2 = md_table(
        ["Frame (Priority)", "Constructed Example & Jyutping", "Morpheme Gloss", "Surface Extraction Rule"],
        [
            [
                "1. Verb + aspect",
                "我 miss 咗班車 (ngo5 miss zo2 baan1 ce1)",
                "1SG miss PERF CL train",
                "Listed verb immediately preceding 咗, 緊, 過, 住, 晒, or 曬",
            ],
            [
                "2. Verb + delimitative",
                "我 check 下先 (ngo5 check haa5 sin1)",
                "1SG check DEL first",
                "Listed verb immediately preceding 下 or 吓",
            ],
            [
                "3. Verb + object",
                "send 呢份 file (send ni1 fan6 file)",
                "send DEM CL file",
                "Listed verb preceding pronoun or demonstrative plus classifier",
            ],
            [
                "4. Light verb + English",
                "一齊做 project (jat1 cai4 zou6 project)",
                "together LV project",
                "做 or 搞 immediately preceding a listed event noun or verb",
            ],
            [
                "5. Degree + adjective",
                "今日好 chill (gam1 jat6 hou2 chill)",
                "today INT chill",
                "One of 13 degree modifiers immediately before a listed adjective",
            ],
            [
                "6. Classifier + noun",
                "開個 app 睇 (hoi1 go3 app tai2)",
                "open CL app look",
                "One of 17 classifiers immediately before a listed noun",
            ],
            [
                "7. Discourse tag",
                "Anyway，聽日講 (anyway, ting1 jat6 gong2)",
                "anyway tomorrow speak",
                "Listed tag bounded by punctuation or edge, adjacent to Han",
            ],
        ],
        left_cols={0, 1, 2, 3},
    )

    def frame_cell(lemma: str, fmap: dict, slot: str) -> str:
        if slot not in elig_map.get(lemma, []):
            return "Ineligible"
        if slot not in fmap:
            return "0"
        return f"{int(fmap[slot]['forum_n']) + int(fmap[slot]['spoken_n']):,}"

    action_5 = ("classifier_noun", "verb_aspect", "verb_delimitative", "verb_object", "light_verb")
    t3_rows = []
    for lemma, tot, fmap in five_frame_items:
        elig_n = sum(1 for sl in action_5 if sl in elig_map.get(lemma, []))
        t3_rows.append([
            f"*{lemma}*",
            f"{elig_n}/5",
            "5",
            f"{tot:,}",
            frame_cell(lemma, fmap, "classifier_noun"),
            frame_cell(lemma, fmap, "verb_aspect"),
            frame_cell(lemma, fmap, "verb_delimitative"),
            frame_cell(lemma, fmap, "verb_object"),
            frame_cell(lemma, fmap, "light_verb"),
        ])
    for lemma, tot, fmap in four_frame_items[:5]:
        elig_n = sum(1 for sl in action_5 if sl in elig_map.get(lemma, []))
        elig_lbl = f"{elig_n}/5 (no CL)" if "classifier_noun" not in elig_map.get(lemma, []) else f"{elig_n}/5 (no LV)"
        t3_rows.append([
            f"*{lemma}*",
            elig_lbl,
            "4",
            f"{tot:,}",
            frame_cell(lemma, fmap, "classifier_noun"),
            frame_cell(lemma, fmap, "verb_aspect"),
            frame_cell(lemma, fmap, "verb_delimitative"),
            frame_cell(lemma, fmap, "verb_object"),
            frame_cell(lemma, fmap, "light_verb"),
        ])
    tbl3 = md_table(
        ["Lemma", "Eligibility", "Obs.", "Total Hits", "Classifier + N", "Verb + Aspect", "Verb + Delim.", "Verb + Object", "Light Verb"],
        t3_rows,
        left_cols={0, 1},
    )

    t4_lemmas = ["post", "game", "app", "friend", "link", "size", "channel", "case", "video", "list"]
    t4_rows = []
    for lem in t4_lemmas:
        r = cl_pooled_lemmas[lem]
        n = int(r["n"])
        ge = int(r["n_個"])
        di = int(r["n_啲"])
        sortal = n - ge - di
        t4_rows.append([
            f"*{lem}*",
            f"{n:,}",
            fmt_pct(ge / n, 1),
            fmt_pct(di / n, 1),
            fmt_pct(sortal / n, 1),
            r["modal_specific"],
            f"{float(r['entropy_norm']):.3f}",
        ])
    t4_rows.append([
        "Forum total",
        f"{cl3_f['n']:,}",
        fmt_pct(cl3_f["ge_pct"], 2),
        fmt_pct(cl3_f["di_pct"], 2),
        fmt_pct(cl3_f["sortal_pct"], 2),
        cl_forum["modal_specific"],
        f"{cl_forum['entropy_norm']:.3f}",
    ])
    t4_rows.append([
        "Spoken total",
        f"{cl3_s['n']:,}",
        fmt_pct(cl3_s["ge_pct"], 2),
        fmt_pct(cl3_s["di_pct"], 2),
        fmt_pct(cl3_s["sortal_pct"], 2),
        cl_spoken["modal_specific"],
        f"{cl_spoken['entropy_norm']:.3f}",
    ])
    tbl4 = md_table(
        ["Noun / Corpus", "Total Hits", "Generic 個", "Plural/Mass 啲", "15 Specific CLs", "Top Non-個", "Entropy"],
        t4_rows,
        left_cols={0, 5},
    )

    t5_verbs = ["keep", "book", "miss", "hold", "send", "block", "cut", "check", "set", "post", "skip", "plan"]
    t5_rows = []
    for vb in t5_verbs:
        r = as_pooled_lemmas[vb]
        n = int(r["n"])
        t5_rows.append([
            f"*{vb}*",
            f"{n:,}",
            fmt_pct(int(r["n_咗"]) / n, 1),
            fmt_pct(int(r["n_緊"]) / n, 1),
            fmt_pct(int(r["n_過"]) / n, 1),
            fmt_pct(int(r["n_住"]) / n, 1),
            fmt_pct(int(r["n_completive"]) / n, 1),
            r["modal_aspect"],
        ])
    t5_rows.append([
        "Forum total",
        f"{as_forum['n']:,}",
        fmt_pct(as_forum["n_咗"] / as_forum["n"], 1),
        fmt_pct(as_forum["n_緊"] / as_forum["n"], 1),
        fmt_pct(as_forum["n_過"] / as_forum["n"], 1),
        fmt_pct(as_forum["n_住"] / as_forum["n"], 1),
        fmt_pct(as_forum["n_completive"] / as_forum["n"], 1),
        as_forum["modal_aspect"],
    ])
    t5_rows.append([
        "Spoken total",
        f"{as_spoken['n']:,}",
        fmt_pct(as_spoken["n_咗"] / as_spoken["n"], 1),
        fmt_pct(as_spoken["n_緊"] / as_spoken["n"], 1),
        fmt_pct(as_spoken["n_過"] / as_spoken["n"], 1),
        fmt_pct(as_spoken["n_住"] / as_spoken["n"], 1),
        fmt_pct(as_spoken["n_completive"] / as_spoken["n"], 1),
        as_spoken["modal_aspect"],
    ])
    tbl5 = md_table(
        ["Verb / Corpus", "Hits", "咗 (Perf.)", "緊 (Prog.)", "過 (Exp.)", "住 (Dur.)", "晒/曬 (Exh.)", "Top Particle"],
        t5_rows,
        left_cols={0, 7},
    )

    slot_order = [
        ("Classifier + noun", slot_cn),
        ("Verb + aspect", slot_va),
        ("Verb + object", slot_vo),
        ("Degree + adjective", slot_dg),
        ("Verb + delimitative", slot_vd),
        ("Discourse tag", slot_dt),
        ("Light verb + English", slot_lv),
    ]
    t6_rows = [
        [
            label,
            f"{row['forum_n']:,}",
            f"{row['forum_per10k']:.2f}",
            f"{row['spoken_n']:,}",
            f"{row['spoken_per10k']:.2f}",
            f"{row['spoken_minus_forum_log_odds']:+.2f}",
            f"[{row['ci_low']:+.2f},\u00a0{row['ci_high']:+.2f}]",
        ]
        for label, row in slot_order
    ]
    tbl6 = md_table(
        ["Syntactic Frame", "Forum Hits", "Forum / 10k", "Spoken Hits", "Spoken / 10k", "Log Odds", "95% CI"],
        t6_rows,
        left_cols={0, 6},
    )

    t7_rows = [
        [
            "Discourse tag (7-yr pooled)",
            f"{slot_dt['per10k_2016']:.3f}",
            f"{slot_dt['per10k_2022']:.3f}",
            f"{slot_dt['sen_slope']:+.3f}",
            f"{slot_dt['mk_p']:.4f}",
            f"{slot_dt['bh_q']:.4f}",
            slot_dt["trend"],
        ],
        [
            "Discourse tag (5-yr, 2017\u20132021)",
            f"{slot_dt['per10k_2017']:.3f}",
            f"{slot_dt['per10k_2021']:.3f}",
            f"{dt_5yr['sen_slope_per_year']:+.3f}",
            f"{dt_5yr['mk_two_sided_p']:.4f}",
            f"{dt_5yr['bh_q_7frames']:.4f}",
            "non-FDR (5-yr)",
        ],
        [
            "Discourse tag (fixed 11 boards)",
            f"{s1['fixed_board_per10k']['discourse_tag']['2016']:.3f}",
            f"{s1['fixed_board_per10k']['discourse_tag']['2022']:.3f}",
            f"{fb_dt['sen_slope_per_year']:+.3f}",
            f"{fb_dt['mk_two_sided_p']:.4f}",
            f"{fb_dt['bh_q_7frames']:.4f}",
            "fading (73.7% exp.)",
        ],
        [
            "Verb + aspect (fixed 11 boards)",
            f"{s1['fixed_board_per10k']['verb_aspect']['2016']:.3f}",
            f"{s1['fixed_board_per10k']['verb_aspect']['2022']:.3f}",
            f"{fb_va['sen_slope_per_year']:+.3f}",
            f"{fb_va['mk_two_sided_p']:.4f}",
            f"{fb_va['bh_q_7frames']:.4f}",
            "rising (73.7% exp.)",
        ],
        [
            "*post* (classifier + noun)",
            f"{float(post_cl['per10k_2016']):.3f}",
            f"{float(post_cl['per10k_2022']):.3f}",
            f"{float(post_cl['sen_slope']):+.3f}",
            f"{float(post_cl['mk_p']):.4f}",
            f"{float(post_cl['bh_q']):.3f}",
            post_cl["trend"],
        ],
        [
            "*keep* (verb + aspect)",
            f"{float(keep_va['per10k_2016']):.3f}",
            f"{float(keep_va['per10k_2022']):.3f}",
            f"{float(keep_va['sen_slope']):+.3f}",
            f"{float(keep_va['mk_p']):.4f}",
            f"{float(keep_va['bh_q']):.3f}",
            keep_va["trend"],
        ],
        [
            "*btw* (discourse tag)",
            f"{float(btw_row['per10k_2016']):.3f}",
            f"{float(btw_row['per10k_2022']):.3f}",
            f"{float(btw_row['sen_slope']):+.3f}",
            f"{float(btw_row['mk_p']):.4f}",
            f"{float(btw_row['bh_q']):.3f}",
            btw_row["trend"],
        ],
        [
            "*ban* (verb + object, 2019 peak)",
            f"{float(lex_by_pair[('ban','verb_object')]['per10k_2016']):.3f}",
            f"{float(lex_by_pair[('ban','verb_object')]['per10k_2022']):.3f}",
            f"{float(lex_by_pair[('ban','verb_object')]['sen_slope']):+.3f}",
            f"{float(lex_by_pair[('ban','verb_object')]['mk_p']):.4f}",
            f"{float(lex_by_pair[('ban','verb_object')]['bh_q']):.3f}",
            lex_by_pair[("ban", "verb_object")]["trend"],
        ],
    ]
    tbl7 = md_table(
        ["Target Series / Sensitivity", "Start / 10k", "End / 10k", "Sen Slope", "Exact p", "FDR q", "Classification"],
        t7_rows,
        left_cols={0, 6},
    )

    tbl9 = md_table(
        ["Artifact File", "Size", "Aggregation Key", "Contents & Privacy Scope"],
        [
            [
                "`hk_codeswitch_diachronic_lexicon_v1.csv`",
                f"{len(lex):,}\u00a0rows",
                "(item, slot)",
                "Annual counts, per-10k rates, Sen slopes, BH q, cluster CIs, top boards",
            ],
            [
                "`diachronic_summary_v1.json`",
                "20\u00a0keys",
                "corpus / year / board",
                "Scan flow, annual coverage, slot marginals, 232 board-year cells, parameters",
            ],
            [
                "`classifier_selection_v2.csv`",
                f"{m2['csv_checks']['classifier_noun']['rows']:,}\u00a0rows",
                "(corpus, year, board, lemma)",
                "Exact 17-classifier counts, 個 share, normalized entropy, modal specific CL",
            ],
            [
                "`aspect_aktionsart_v2.csv`",
                f"{m2['csv_checks']['verb_aspect']['rows']:,}\u00a0rows",
                "(corpus, year, board, lemma)",
                "5-aspect counts (咗/緊/過/住/晒+曬), raw 晒 vs 曬 split, modal aspect",
            ],
            [
                "`degree_intensifier_v2.csv`",
                f"{m2['csv_checks']['degree_adjective']['rows']:,}\u00a0rows",
                "(corpus, year, board, lemma)",
                "13 degree marker counts and vernacular/neutral/residual shares",
            ],
            [
                "`morphosyntax_deep_v2.json`",
                f"{len(m2)}\u00a0keys",
                "corpus / contrast",
                "Parity audit, bootstrap CIs, chi-squared tests, common-noun & trend sensitivities, eligibility",
            ],
            [
                "`llm_precision_audit_summary_v2.json`",
                f"{len(la)}\u00a0keys",
                "stratum / judge",
                "Text-free 350-item blind 3-LLM precision, Wilson CIs, kappa, rejected breakdown",
            ],
        ],
        left_cols={0, 2, 3},
    )

    la_ov = la["positive_overall"]
    la_src = la["positive_by_source"]
    la_slot = la["positive_by_slot"]
    la_ag = la["agreement"]
    la_rej = la["rejected_breakdown"]
    slot_disp = [
        ("Overall positive", la_ov),
        ("LIHKG forum", la_src["LIHKG_forum"]),
        ("Alvanlii ASR", la_src["Alvanlii_ASR"]),
        ("Classifier + noun", la_slot["classifier_noun"]),
        ("Verb + aspect", la_slot["verb_aspect"]),
        ("Verb + object", la_slot["verb_object"]),
        ("Verb + delimitative", la_slot["verb_delimitative"]),
        ("Light verb + X", la_slot["light_verb"]),
        ("Degree + adjective", la_slot["degree_adjective"]),
        ("Discourse tag", la_slot["discourse_tag"]),
    ]
    t8_rows = [
        [
            lbl,
            f"{rec['n']}",
            f"{100*rec['per_judge']['hy4flash']['valid_cs_pct']:.1f}%",
            f"{100*rec['per_judge']['dsflash']['valid_cs_pct']:.1f}%",
            f"{100*rec['per_judge']['haiku55']['valid_cs_pct']:.1f}%",
            f"{100*rec['majority_valid_cs']['pct']:.2f}% [{100*rec['majority_valid_cs']['ci'][0]:.1f}, {100*rec['majority_valid_cs']['ci'][1]:.1f}]",
            f"{100*rec['majority_exact_frame']['pct']:.2f}%",
        ]
        for lbl, rec in slot_disp
    ]
    la_sens = la["sensitivities"]
    tbl8 = md_table(
        ["Stratum", "Items", "Hy4 Flash", "DeepSeek 4.1", "Haiku 5.5", "Majority Valid CS [95% CI]", "Exact Frame"],
        t8_rows,
        left_cols={0, 5},
    )

    total_audit = am["total_items"]
    pos_audit = am["positive_items"]
    neg_audit = am["rejected_items"]
    n_slots = len(slots)
    n_forms = s1["lexical_types"]
    n_rows = s1["item_slot_rows"]
    n_boards_common = fb_meta["n_boards"]
    fb_share_pct = 100.0 * fb_meta["forum_token_share"]
    fb_2016 = s1["fixed_board_per10k"]["discourse_tag"]["2016"]
    fb_2022 = s1["fixed_board_per10k"]["discourse_tag"]["2022"]

    abstract_text = (
        f"Raw token counts conflate grammar-bound English stems with loose discourse tags, obscuring how "
        f"bilingual sentences are structured in Hong Kong Cantonese. "
        f"Across {s1['forum_analyzed']:,} LIHKG forum replies from {first_yr} to {last_yr}, totaling {s1['forum_tokens']:,} tokens, "
        f"and {spoken['flow']['analyzed']:,} Whisper speech segments totaling {spoken['tokens']:,} tokens, we measure exact surface matches "
        f"across seven syntactic frames and a reviewed {s1['inventory_size']}-word inventory spanning {n_forms:,} observed forms and {n_rows:,} pairs. "
        f"Noun identity governs classifier selection. On *post*, {post_cl_pct_of_post:.1f}% of matches enter a classifier frame, "
        f"and {post_cl_ge_pct:.1f}% of those take generic *個* ({post_ge_of_all_post_pct:.1f}% of all *post* hits), "
        f"while *game* favors *隻* at {game_zek_pct:.1f}% and *link* favors *條* at {link_tiu_pct:.1f}%. "
        f"Generic *個* appears higher in speech at {fmt_pct(cl_spoken['ge_share'], 2)} "
        f"than on LIHKG at {fmt_pct(cl_forum['ge_share'], 2)}, a +3.80 percentage-point difference, yet removing *game* reverses that gap to {drop_game['diff_pp']:+.2f} points. "
        f"Excluding plural or mass *啲* so only singular classifier choices are compared, speech leads in generic *個* at {fmt_pct(cl3_s['ge_singular_pct'], 2)} versus {fmt_pct(cl3_f['ge_singular_pct'], 2)}. "
        f"That spoken lead holds across every single-noun exclusion (at least {drop_game['sing_diff_pp']:+.2f} points without *game*) "
        f"and across {std_cn['n_common_nouns']} shared nouns under both pooled token weights ({fmt_pct(pf_cn['spoken_ge_share'], 2)} vs. {fmt_pct(pf_cn['forum_ge_share'], 2)}) "
        f"and equal noun votes ({fmt_pct(eq_cn['spoken_ge_share'], 2)} vs. {fmt_pct(eq_cn['forum_ge_share'], 2)}). "
        f"English verbs associate strongly with specific Cantonese aspect particles (Cramer's V = {as_indep['cramers_v']:.3f}), "
        f"and clause-edge discourse tags decline steadily over seven years (adjusted q = {slot_dt['bh_q']:.4f}). "
        f"Across a 350-item blind evaluation by three independent model families pending human annotation, "
        f"precision reaches {100*la_ov['majority_valid_cs']['pct']:.2f}% unweighted across the packet and {100*la_sens['hit_weighted_14cell_majority_valid_pct']:.2f}% weighted by corpus match volume "
        f"with Fleiss kappa = {la_ag['all_350']['fleiss_kappa']:.3f}."
    )

    md = f"""# English Insertions in Hong Kong Cantonese: A Diachronic Lexicon and Morphosyntactic Grammar Atlas of LIHKG Replies and Transcribed Speech (2016–2022)

Peter Pang · Independent Researcher, Hong Kong · ORCID 0009-0006-5503-0604

Preprint v2.1

## Abstract

{abstract_text}

**Keywords:** Hong Kong Cantonese, code-switching, Matrix Language Frame, diachronic corpus linguistics, classifier selection, surface morphosyntax, digital registers

## 1. Introduction

Bilingual speakers in Hong Kong weave English nouns, verbs, adjectives, and discourse tags smoothly into Cantonese sentences without breaking conversational flow. A speaker can pair a digital object with a native classifier such as *個 app* (*go3 app*, meaning an app), attach an aspect marker to an English verb stem such as *check 咗* (*check zo2*, meaning checked), place a degree word before an English adjective such as *好 chill* (*hou2 chill*, meaning very chill), or open a turn with an edge tag such as *Anyway*. Plain word counts lump all of these patterns together as undifferentiated English tokens. Grouping a loose edge tag with a verb carrying Cantonese aspect hides how deeply English words enter local grammar, while mixing forum writing with spoken clips hides how setting, word mix, and topic guide each choice.

Contact between Cantonese and English has long anchored research on bilingual speech because Hong Kong pairs lasting institutional English contact with strong Cantonese use in daily life (Luke 1998, Li 2000, Chan 2003). Under the Matrix Language Frame model, Cantonese supplies functional markers and clause order while English contributes content words (Myers-Scotton 1993). Yet four major questions remain open at community scale. First, we still do not know whether English nouns simply default to the generic classifier *個* (*go3*), or whether speakers retain specific matches like *隻 game* and *條 link* once plural *啲* (*di1*) and word-mix skews are accounted for. Second, no study has measured across millions of replies how strongly English verbs prefer particular Cantonese aspect markers (*咗*, *緊*, *過*, *住*, *晒/曬*) or how English adjectives split between casual and formal degree words. Third, while scholars note clear gaps between online writing and face-to-face speech (Gonzales and Tsang 2023, Xiang et al. 2025), both registers have rarely been tested side by side under matching rules and cluster intervals. Fourth, earlier word lists are largely static, leaving open whether insertion rates drift steadily across years or surge around brief public events.

To answer these questions, we build a reproducible diachronic atlas from {s1['forum_analyzed']:,} dated LIHKG forum replies ({first_yr}–{last_yr}) and {spoken['flow']['analyzed']:,} Whisper speech clips. We release summary tables by word, frame, year, and forum board alongside classifier, aspect, and degree breakdowns, while keeping all raw posts and speech clips private on disk. Every count reflects an exact surface match over a reviewed {s1['inventory_size']}-word list, paired with a blind three-model quality check across our {total_audit}-item validation sample while human coding remains pending. Four core research questions guide the study.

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

*Forum archive sampling.* Our written corpus comes from two compressed LIHKG archives holding thread reply logs across 36 sub-archives in the earlier collection and 21 in the later collection. Extracting entire multi-gigabyte dumps to disk is slow and creates needless privacy exposure, so an in-memory block reader sampled {params['window_mib']} MiB slices evenly across the edges and interior of each of the 57 verified sub-archives without writing raw posts to disk, collecting {arc_total('windows'):,} text windows totaling 4.89 GB of decompressed archive logs. Member boundaries receive slightly denser sampling under this block schedule, and very long reply pages run a higher chance of crossing slice edges. Archive 1 and archive 2 also divide across 2019 and 2020. Archive 1 supplies {pct_a1_2019:.2f}% of dated 2019 replies ({a1_2019:,} vs. {a2_2019:,}), while archive 2 supplies {pct_a2_2020:.2f}% of 2020 replies ({a2_2020:,} vs. {a1_2020:,}), so comparisons across 2019–2020 cross an archive boundary.

Across {arc_total('page_lines'):,} complete page lines, {arc_total('invalid_page_lines'):,} lacked a readable reply list and were dropped before counting replies. Each reply timestamp was mapped to Hong Kong local time (UTC+8), leaving {s1['forum_scanned']:,} forum replies, all with valid timestamps from {first_cov['first_day']} to {last_cov['last_day']}. Inside each archive we kept only the first copy of each thread-and-reply key, removing {arc_total('duplicate'):,} duplicates, {arc_total('missing_or_oversize_body'):,} missing or oversized texts above {params['max_body_chars']:,} characters, and {arc_total('no_han'):,} lines without Chinese characters. The final forum set holds {s1['forum_analyzed']:,} Han-containing replies across {first_yr}–{last_yr} and {s1['forum_tokens']:,} exposure tokens. Because collection opened on {first_cov['first_day']} and closed on {last_cov['last_day']}, 2016 and 2022 cover only two months each and may reflect holiday seasonality, while 2017 through 2021 cover twelve full months across up to 35 boards (Table 1).

*Spoken ASR collection and tokenization.* To compare online writing against spoken Hong Kong Cantonese, we scanned every row across all {spoken['flow']['files']} local Alvanlii Whisper speech shards. Out of {spoken['flow']['scanned']:,} speech lines, {spoken['flow']['no_han']:,} held no Han text after cleaning and were removed, leaving {spoken['flow']['analyzed']:,} speech segments and {spoken['tokens']:,} tokens. Those audio clips stem mainly from Hong Kong YouTube channels and stay pooled without calendar dates because upload times were not paired to forum dates. A static reference vocabulary list served purely as a reference check and added zero tokens or counts to any atlas table.

Across both sources, we stripped HTML tags, quoted blocks, code fences, links, email addresses, and user handles before applying standard Unicode text normalization (NFKC). We counted one exposure token for each Chinese character, contiguous letter run, or digit string, skipping spaces and punctuation. Each multi-word phrase counts once, and all rates scale per {params['rate_scale']:,} exposure tokens across every retained reply or clip, including units with zero English words.

**Table 1. Corpus coverage across 2,595,184 LIHKG forum replies and 1,020,378 spoken ASR segments.** Endpoint years 2016 and 2022 cover partial two-month windows, while 2017–2021 span twelve full months.

{tbl1}

### 3.2 Reviewed Lexical Inventory, Frame Eligibility, and Rule Cascade

To prevent raw text, names, or link fragments from slipping into public files, every candidate English run was lowercased and matched solely against a reviewed {s1['inventory_size']}-word list of verbs, nouns, adjectives, edge tags, and fixed phrases. Unlisted multi-word spans stayed grouped as whole runs so single words inside an unlisted phrase could not spark false matches. Every hit also had to sit right next to a Chinese character after punctuation trimming, locking matches to mixed Cantonese contexts and ignoring all-English sentences. Overall, {n_forms:,} of the {s1['inventory_size']} listed items matched inside at least one frame across {n_rows:,} word-frame pairs, while {unobserved_inv} listed items stayed unobserved in valid frames.

**Table 2. Seven prioritized syntactic frames with constructed examples, Jyutping romanization, and morpheme glosses.** Priority runs from frame 1 down to frame 7. All examples are hand-authored grammatical frames following Chan (2022a) and Matthews and Yip (2011), never raw corpus quotes.

{tbl2}

Because words like *check*, *post*, and *show* work as both nouns and verbs, our fixed cascade checks Frame 1 down to Frame 7 in strict order (Table 2). Right-attached verb endings outrank left-side light verbs or classifiers, so a phrase like *做 test 咗* lands cleanly in `verb_aspect` with zero double counting. List membership (`VERBS`, `NOUNS`, `ADJS`, `TAGS`, `LIGHT`) fixes which frames each word can enter. Four of the {s1['inventory_size']} entries (*full time*, *game over*, *on call*, *part time*) belong only to standalone phrases and qualify for zero frames. Meanwhile, just {len(five_action_elig)} words (*backup*, *design*, *interview*, *review*, *show*, *test*, *update*) appear in `VERBS`, `NOUNS`, and `LIGHT` together, making them the only words allowed in all five noun and verb action slots.

Across the corpus, {ge3_lemmas} words appear in three or more distinct frames and {ge3_verbal} enter three or more verb or light-verb frames simultaneously. All {len(five_action_obs)} of the {len(five_action_elig)} five-action words turn up in every allowed slot (`7/7` observed), with {len(five_action_ge5)} (*review*, *show*, *test*, *update*) exceeding five hits per frame, while *backup*, *design*, and *interview* dip to 4, 3, and 2 delimitative hits (Table 3). Missing cells among top four-frame words also trace directly back to rule design. For example, *check* records zero classifier matches because the noun list excludes *check*, marking that cell `Ineligible` by rule, while *post*, *link*, *share*, and *book* sit outside the light-verb list. Reporting observed counts alongside explicit rule eligibility separates rule constraints from empirical patterns.

**Table 3. Observed coverage against explicit rule eligibility across the seven five-action-eligible words and the five highest-volume four-frame items.** Counts pool LIHKG forum and Alvanlii spoken ASR surface-frame matches.

{tbl3}

### 3.3 Sub-Frame Morphosyntactic Decompositions

To evaluate finer grammatical structure without altering the seven-frame classification rules in Section 3.2, we extracted exact marker counts across three dense frames and verified numerical parity across 21 annual totals, 696 board-year totals, and 7,227 word profiles. In the classifier frame across {slot_cn['forum_n']:,} forum hits and {slot_cn['spoken_n']:,} spoken hits, we evaluated generic *個* (*go3*) against 16 alternatives and separated occurrences into generic singular *個*, plural or mass *啲* (*di1*), and 15 specific singular classifiers (*隻*, *條*, *張*, *份*, *部*, *間*, *本*, *班*, *堆*, *種*, *套*, *件*, *款*, *組*, *架*).

To prevent rare nouns or shifting topics from distorting the register comparison, we conducted two matched comparisons across the {std_cn['n_common_nouns']} nouns observed in both registers after removing *啲*. Pooled-frequency weighting weights each shared noun by its {pf_cn['pooled_eligible_tokens']:,} combined eligible tokens across both datasets, while equal noun-vote weighting grants each of the {eq_cn['n_nouns']} shared nouns one equal vote. Diversity across all 17 markers follows normalized Shannon entropy, dividing raw entropy by the natural log of 17 so values scale smoothly from 0 to 1.

In the verb-plus-aspect frame covering {slot_va['forum_n']:,} forum hits and {slot_va['spoken_n']:,} spoken hits, we combined spelling variants *晒* and *曬* into one complete *晒/曬* column while archiving raw character frequencies separately. That distribution covers all {len(as_pooled_lemmas)} listed verbs, separating {len(as_pooled_lemmas) - as_zero_rows} active verbs from {as_zero_rows} undetected stems archived for transparency. In the degree-plus-adjective frame across {slot_dg['forum_n']:,} forum hits and {slot_dg['spoken_n']:,} spoken hits, we classified the 13 degree words into vernacular Cantonese adverbs (*勁*, *超*, *咁*, *有啲*), neutral or formal adverbs (*好*, *非常*, *十分*, *比較*, *更加*), and residual markers (*幾*, *太*, *夠*, *最*).

### 3.4 Statistical Estimation and Precision Audit Design

*Diachronic slopes, sensitivities, and multiple testing.* Annual forum trends follow non-parametric Theil–Sen median slopes over all seven years (2016–2022), checked against five full years (2017–2021) and stable board weights. Exact two-sided permutation Mann–Kendall tests check all 5,040 seven-year and 120 five-year rankings while keeping ties intact, followed by Benjamini–Hochberg false discovery control at a {params['fdr']:.2f} cutoff. We adjust p-values separately for the {n_slots} pooled frames and the {len(candidates)} word-frame pairs with at least {params['minimum_hits']} forum hits across at least {params['minimum_nonzero_years']} active years, while saving full-list adjusted probabilities across all {n_rows:,} pairs. Pairs that miss significance yet shift less than {100 * params['stable_span_fraction']:.0f}% over seven years qualify as descriptively stable. To hold topical board shifts steady, fixed-board weights lock in the pooled token shares of the {n_boards_common} boards holding at least {params['minimum_common_board_tokens']:,} tokens every year ({fb_share_pct:.2f}% of forum volume).

*Cluster bootstrap and support thresholds.* Register differences use natural log-odds comparisons with a {params['continuity_correction']:.1f} continuity step alongside percentage-point differences for *個* classifier shares. To capture document grouping inside thread archives and audio batches, {params['bootstrap_replicates']:,} bootstrap draws resample the {arc[0]['bootstrap_clusters']} archive-1 windows, {arc[1]['bootstrap_clusters']} archive-2 windows, and {spoken['bootstrap_clusters']} spoken shards independently with replacement, retaining empty clusters and taking 2.5th and 97.5th quantiles. Document support counts distinct forum replies and speech segments with at least one match, requiring 50 occurrences before flagging lexical differences.

*Verb-aspect matrix and stability check.* Across the {len(as_pooled_lemmas) - as_zero_rows}-by-5 verb matrix, because 569 of 885 expected counts fall under 5, we pair Pearson's chi-squared statistic and Cramér's *V* with {m2['verb_aspect_independence_pooled']['fixed_margin_mc_reps']:,} fixed-margin Monte Carlo draws (Patefield's method). Because both matrix tests assume token independence across {as_pooled['n']:,} hits without cluster resampling, we verify that one dominant word does not drive the pattern by re-estimating the matrix without the top verb (*keep*).

*Stratified validation packet and blind multi-family LLM adjudication.* To check matching precision without quoting raw posts or faking human scores, we built an internal {total_audit}-item validation packet holding {pos_audit} positive frame hits and {neg_audit} rejected mixed-language lines. Each frame contributes 21 forum hits balanced evenly at 3 per year (2016–2022) and 21 spoken hits drawn across 21 even strata over all 755 shards, while rejected lines split evenly between listed unframed words and unlisted Han-adjacent English words. Until dual native-speaker coding completes, three unrelated model families rated all {total_audit} items blindly via OpenCode endpoints, using Tencent Hy4 Flash, DeepSeek v4.1 Flash, and Claude Haiku 5.5.

Each prompt omitted source, year, rule, and rejection labels so every judge scored positive matches and excluded contexts under identical rules as valid seven-frame code-switches, other valid Cantonese loans, non-switches, or unclear lines alongside a predicted frame tag. We report both unweighted packet precision and corpus-weighted precision re-weighted across all 14 frame-by-register cells spanning {la_sens['hit_weighted_14cell_total_hits']:,} matches. Because post-hoc review flagged one item overlapping an illustrative verb-object example and one spoken segment duplicated across two audit entries, we also report overlap-excluded sensitivity estimates. Automated judgments serve strictly as interim calibration with 95% Wilson confidence intervals pending dual human annotation.

## 4. Results

### 4.1 Classifier Selectivity, Plural *啲*, and the Common-Noun Contrast

Across {cl_pooled['n']:,} classifier-plus-noun surface matches, marker choice tracks individual English nouns and never collapses uniformly onto generic *個* (*go3*, Figure 1A, Table 4). Forum-heavy *post* accounts for {post_cl_n:,} classifier matches, making up {post_cl_pct_of_post:.1f}% of all *post* hits at {post_cl_n:,} / {post_total_4frame:,} across four frames, and selects *個* in {post_cl_ge_pct:.1f}% of classifier hits at {post_cl_ge_n:,} / {post_cl_n:,}, or {post_ge_of_all_post_pct:.1f}% of all *post* hits. Digital abstractions exhibit parallel generic shares, led by *app* at {app_ge_pct:.1f}% *個*, *video* at {video_ge_pct:.1f}%, *point* at {point_ge_pct:.1f}%, and *channel* at {channel_ge_pct:.1f}%. Conversely, nouns linked to established Cantonese object schemas resist *個* consistently. Specifically, *game* takes specific *隻* (*zek3*) in {game_zek_pct:.1f}% of {game_cl_n:,} matches, numbering {game_cl_zek:,} hits and leaving {game_ge_pct:.1f}% *個*, while *link* takes elongated *條* (*tiu4*) in {link_tiu_pct:.1f}% of {link_cl_n:,} hits, numbering {link_cl_tiu:,} hits and leaving {link_ge_pct:.1f}% *個*. Topical boards reinforce this distributional pattern. On the gaming board *遊戲台*, *game* supplies {game_youxi_n:,} of the {game_forum_n:,} whole-forum *game* hits while *Board 9* adds {game_board9_n:,}, lowering generic *個* share to 43.2% with normalized entropy 0.456 against 81.6% *個* and entropy 0.291 on the current-affairs board *時事台*.

![Figure 1. Classifier selection around English nouns across (A) the twelve most frequent pooled nouns, (B) generic 個 share across all 17 markers, singular selections excluding 啲, and 462 shared nouns under pooled-frequency and equal noun-vote weighting, and (C) annual forum 個 share from 2016 to 2022.](figs_house/fig5_classifier_specificity.png)

Across all 17 classifiers, generic *個* represents {fmt_pct(cl_forum['ge_share'], 2)} (25,732 of 35,178) on LIHKG and {fmt_pct(cl_spoken['ge_share'], 2)} (38,315 of 49,795) in spoken audio, yielding a raw spoken excess of {cl_contrast['spoken_minus_forum']*100:+.2f} percentage points with a 95% cluster confidence interval from {cl_contrast['ci_low']*100:+.2f} to {cl_contrast['ci_high']*100:+.2f} (Figure 1B). Normalized Shannon entropy is higher in forum prose ({cl_forum['entropy_norm']:.3f}) than in spoken clips ({cl_spoken['entropy_norm']:.3f}). Across 2016–2022, annual forum *個* share displays no reliable long-term trend, posting a Theil–Sen slope of {cl_trend['sen_slope_per_year']*100:+.2f} points per year and an exact Mann–Kendall p-value of {cl_trend['mk_two_sided_p']:.3f} (Figure 1C). However, single-noun removal reverses the raw 17-way register gap. Because *game* strongly prefers *隻* and occurs {game_forum_n:,} times on LIHKG against {game_spoken_n:,} times in speech, dropping *game* flips the 17-marker gap from {cl_contrast['spoken_minus_forum']*100:+.2f} to {drop_game['diff_pp']:+.2f} points ({fmt_pct(drop_game['forum_ge'], 2)} forum vs. {fmt_pct(drop_game['spoken_ge'], 2)} speech).

Setting plural or mass *啲* (*di1*) apart from the 15 specific shape classifiers clarifies why that flip happens and reveals a steady underlying contrast (Table 4). On LIHKG, *啲* takes {fmt_pct(cl3_f['di_pct'], 2)} ({cl3_f['di']:,} hits) while the 15 specific classifiers take {fmt_pct(cl3_f['sortal_pct'], 2)} ({cl3_f['sortal']:,} hits). In spoken audio, *啲* nearly doubles to {fmt_pct(cl3_s['di_pct'], 2)} ({cl3_s['di']:,} hits) while specific classifiers fall to {fmt_pct(cl3_s['sortal_pct'], 2)} ({cl3_s['sortal']:,} hits). Restricting the denominator to singular choices (*個* against the 15 specific markers) widens the spoken *個* lead to {ge_singular_diff_pp:+.2f} percentage points ({fmt_pct(cl3_s['ge_singular_pct'], 2)} speech vs. {fmt_pct(cl3_f['ge_singular_pct'], 2)} forum). Under this singular view, speech still uses more *個* after dropping any single word among all {len(obs_cl_lemmas)} nouns, spanning {min_sing_diff:+.2f} points without *game* ({fmt_pct(drop_game['spoken_sing'], 2)} vs. {fmt_pct(drop_game['forum_sing'], 2)}), {drop_link['sing_diff_pp']:+.2f} without *link*, and {max_sing_diff:+.2f} without *post*. Reweighting across all {std_cn['n_common_nouns']} shared nouns confirms that topic mix alone does not drive the gap. Pooled-frequency weights over {pf_cn['pooled_eligible_tokens']:,} eligible tokens give {fmt_pct(pf_cn['spoken_ge_share'], 2)} in speech against {fmt_pct(pf_cn['forum_ge_share'], 2)} in writing ({pf_cn['spoken_minus_forum_pp']:+.2f} points), and equal noun-vote weights give {fmt_pct(eq_cn['spoken_ge_share'], 2)} against {fmt_pct(eq_cn['forum_ge_share'], 2)} ({eq_cn['spoken_minus_forum_pp']:+.2f} points, Figure 1B).

**Table 4. Classifier choice splits sharply between digital abstractions under *個* and semantic nouns like *game* and *link*.** Columns separate generic *個*, plural/mass *啲*, and the 15 specific sortal classifiers across ten frequent nouns and corpus totals.

{tbl4}

### 4.2 Verb–Aspect Surface Co-Occurrence and Degree Intensifier Stratification

Across {as_pooled['n']:,} verb-plus-aspect matches covering {len(as_pooled_lemmas) - as_zero_rows} active English verbs, particle choice varies sharply by stem (Figure 2A, Table 5). On the {len(as_pooled_lemmas) - as_zero_rows}-by-5 table, Pearson's chi-squared equals {as_indep['chi_square']:,.2f} across {as_indep['df']} degrees of freedom (Cramér's *V* = {as_indep['cramers_v']:.3f}, asymptotic base-10 log p = {as_indep['asymptotic_log10_p']:.3f}). Every one of {m2['verb_aspect_independence_pooled']['fixed_margin_mc_reps']:,} fixed-margin Monte Carlo draws falls below the observed score (add-one p = {m2['verb_aspect_independence_pooled']['fixed_margin_mc_p']:.4f}). Because *keep* contributes {int(as_pooled_lemmas['keep']['n']):,} of {as_pooled['n']:,} hits (35.6%) and pairs with durative *住* 98.3% of the time, we re-tested the table without *keep*. Across the remaining {len(no_keep_rows)} verbs ({nk_mat.sum():,} hits), strong dependence remains at chi-squared = {nk_chi:,.2f} (700 degrees of freedom, Cramér's *V* = {nk_v:.3f}), proving the signal reaches well past one common phrase.

![Figure 2. Surface verb–aspect co-occurrence and degree-intensifier stratification across (A) aspectual row shares for the twelve highest-frequency English verbs and (B) vernacular versus neutral/formal degree markers by corpus.](figs_house/fig6_aspect_aktionsart_matrix.png)

Individual verbs distribute systematically across Cantonese aspect particles (Table 5). Stative predicates such as *keep* at 98.3% *住* and *hold* at 91.8% *住* across 768 hits combine predominantly with durative *住* (*zyu6*), while completed-event verbs such as *miss*, *book*, *skip*, *send*, and *cut* select perfective *咗* (*zo2*) between 72% and 94% of occurrences. Verbs expressing checking or sharing activities such as *check* at 47.7% and *post* at 43.2% attract experiential *過* (*gwo3*), *plan* prefers progressive *緊* (*gan2*) at 43.9%, and *show*, *block*, and *cut* receive substantial shares of exhaustive *晒/曬* (*saai3*). Because surface counts carry no word-sense annotations, lexical semantics, conventionalized expressions, and recurring discussion topics may all contribute to these distributional contrasts.

Speech and forum prose also differ in aspect, spelling, and degree choice. In spoken audio, *咗* (+0.654 log-odds, CI +0.570 to +0.733) and *住* (+0.142, CI +0.064 to +0.227) appear more frequently than on LIHKG, while forum replies favor *過* (-1.190), *緊* (-0.888), and *晒/曬* (-0.705). Removing *keep* strengthens both spoken shifts, moving *住* to {nk_lo_zyu:+.3f} log-odds ({100*nk_s_zyu/nk_s_tot:.2f}% vs. {100*nk_f_zyu/nk_f_tot:.2f}%) and *咗* to {nk_lo_zo:+.3f} log-odds ({100*nk_s_zo/nk_s_tot:.2f}% vs. {100*nk_f_zo/nk_f_tot:.2f}%). Spelling diverges sharply on the exhaustive marker, where LIHKG writes {as_forum['n_晒']} *晒* against {as_forum['n_曬']} traditional *曬* tokens across {as_forum['n_completive']} forum hits ({100*as_forum['n_曬']/as_forum['n_completive']:.1f}% *曬*), while Whisper transcripts log {as_spoken['n_晒']} *晒* and only {as_spoken['n_曬']} *曬* token out of {as_spoken['n_completive']} hits ({100*as_spoken['n_曬']/as_spoken['n_completive']:.2f}% *曬*). In the degree-plus-adjective frame across 3,210 forum and 5,798 spoken hits, casual Cantonese adverbs (*勁*, *超*, *咁*, *有啲*) supply {fmt_pct(dg_forum['vernacular_share_named'], 2)} of named choices on LIHKG versus {fmt_pct(dg_spoken['vernacular_share_named'], 2)} in speech ({dg_contrast['spoken_minus_forum']:+.3f} log-odds, Figure 2B). Over seven forum years, casual degree share shows no reliable drift (slope {dg_trend_named['sen_slope_per_year']:+.4f}, Mann–Kendall p = {dg_trend_named['mk_two_sided_p']:.3f}).

**Table 5. English verbs exhibit distinct surface co-occurrence profiles across Cantonese aspectual particles.** Percentages sum across each row, and the exhaustive marker (*晒/曬*) combines both written variants.

{tbl5}

### 4.3 Corpus-and-Modality Divide and Board Ecology

Across the seven grammatical frames, forum replies and YouTube speech segments separate substantially in normalized frequency (Figure 3, Table 6). Clause-edge tags appear {dt_no_ob['all_rate_ratio_spoken_over_forum']:.2f} times as often in spoken audio ({slot_dt['spoken_per10k']:.2f} per 10,000 tokens, {slot_dt['spoken_n']:,} hits) as on LIHKG ({slot_dt['forum_per10k']:.2f} per 10,000 tokens, {slot_dt['forum_n']:,} hits), marking a {slot_dt['spoken_minus_forum_log_odds']:+.2f} log-odds gap with a 95% confidence interval from {slot_dt['ci_low']:+.2f} to {slot_dt['ci_high']:+.2f}. Just two expressions explain most of this divergence. Spoken transcripts rely heavily on *ok*, which supplies {int(ok_row['spoken_n']):,} of {slot_dt['spoken_n']:,} spoken tag hits ({ok_spoken_share:.1f}%) against {int(ok_row['forum_n']):,} on LIHKG ({ok_forum_share:.1f}%), while forum replies rely on *btw* ({int(btw_row['forum_n']):,} hits, {btw_forum_share:.1f}%) with zero spoken hits. Excluding both *ok* and *btw* leaves {dt_no_ob['spoken_residual_hits']:,} spoken hits ({dt_no_ob['spoken_residual_per10k']:.2f} per 10,000) against {dt_no_ob['forum_residual_hits']:,} forum hits ({dt_no_ob['forum_residual_per10k']:.2f} per 10,000), lowering the rate ratio from {dt_no_ob['all_rate_ratio_spoken_over_forum']:.2f}x to {dt_no_ob['residual_rate_ratio_spoken_over_forum']:.2f}x. Meanwhile, light verbs ({slot_lv['spoken_minus_forum_log_odds']:+.2f} log-odds) and delimitative verbs ({slot_vd['spoken_minus_forum_log_odds']:+.2f}) occur at higher rates in forum prose, followed by smaller forum advantages in classifiers ({slot_cn['spoken_minus_forum_log_odds']:+.2f}) and verbal aspect ({slot_va['spoken_minus_forum_log_odds']:+.2f}).

![Figure 3. Corpus-and-modality contrast across all seven syntactic frames expressed as spoken-ASR minus LIHKG-forum natural log-odds differences with 95% cluster-bootstrap intervals.](figs_house/fig2_spoken_vs_forum_slots.png)

At the individual word level, {spoken_skew_n} pairs appearing in at least 50 records skew toward spoken clips and {forum_skew_n} skew toward LIHKG. Speech transcripts attract evaluative adjectives such as *normal* (+4.73 log-odds, 104 vs. 0) and *interesting* (+4.66, 97 vs. 0), creator calls like *subscribe* (+3.80, 1,112 vs. 13), and everyday nouns such as *video* (+3.61), *mask* (+2.83), and *menu* (+2.54). By contrast, LIHKG concentrates forum shorthand and affective slang led by *btw* (-8.36 log-odds, 1,160 vs. 0), *reply* (-4.29), *sad* (-3.91, 557 vs. 20), *load* (-3.57), *post* (-3.51), *google* (-3.07), and *block* (-2.97). Those lexical contrasts reflect speaking versus typing, automated transcript punctuation, and YouTube monologue topics versus anonymous forum banter.

**Table 6. Spoken transcripts favor discourse tags while forum prose favors light verbs and delimitative particles.** Intervals derive from 2,000 stratified cluster-bootstrap replicates across 389 forum windows and 755 spoken shards.

{tbl6}

Looking inside LIHKG exposes tenfold swings across individual boards (Figure 4). Across the eight largest boards by word volume, the gaming board *遊戲台* hits {b_rate('遊戲台', 'classifier_noun'):.2f} classifier-noun matches per 10,000 tokens, over ten times the storytelling board *講故台* at {b_rate('講故台', 'classifier_noun'):.2f}, where story prose leans toward standard written Chinese. Film and television (*影視台*) leads in degree adjectives at {b_rate('影視台', 'degree_adjective'):.2f} right beside relationships (*感情台*) at {b_rate('感情台', 'degree_adjective'):.2f}, and *感情台* also tops both verbal aspect ({b_rate('感情台', 'verb_aspect'):.2f}) and verb-object mixes ({b_rate('感情台', 'verb_object'):.2f}).

![Figure 4. Insertion density per 10,000 tokens across the eight highest-volume LIHKG boards and all seven syntactic frames.](figs_house/fig4_board_domain_heatmap.png)

### 4.4 Forum Timeline, Sensitivity Tests, and Localized Event Spikes

Across the 2016–2022 forum timeline, six of seven frames display no steady seven-year trend (all adjusted q at least 0.836, Figure 5, Table 7). Because overall rates span two orders of magnitude across frames, each panel in Figure 5 uses its own vertical axis so smaller shifts stay clear. Only pooled discourse tags drop monotonically every year, falling from {slot_dt['per10k_2016']:.2f} per 10,000 tokens in 2016 (53 hits) down to {slot_dt['per10k_2022']:.2f} in 2022 (16 hits), posting a slope of {slot_dt['sen_slope']:.3f} per year and adjusted q = {slot_dt['bh_q']:.4f}. Two checks bound that drop carefully. Limiting the rank test to the five complete years from 2017 to 2021 keeps the downward slope at {dt_5yr['sen_slope_per_year']:.5f} per year, yet drops permutation power to 120 year orders and moves exact p to {dt_5yr['mk_two_sided_p']:.4f} and adjusted q to {dt_5yr['bh_q_7frames']:.4f} (Table 7). Holding board weights steady across the {n_boards_common} core boards contributing at least 10,000 tokens per year ({fb_share_pct:.2f}% of forum volume) preserves a downward tag shift from {fb_2016:.2f} to {fb_2022:.2f} (adjusted q = {fb_dt['bh_q_7frames']:.4f}), while uncovering a modest rise in verbal aspect from 1.025 to 1.600 per 10,000 (adjusted q = {fb_va['bh_q_7frames']:.4f}). Within tags, *btw* drops from 0.416 in 2016 to 0.143 in 2022 overall, aside from a brief 2021 bump from 0.166 to 0.177.

![Figure 5. Annual LIHKG forum rates across all seven syntactic frames on frame-specific vertical scales (2016–2022). Dashed curves hold common-board token weights fixed across years, and outer points mark partial two-month endpoints.](figs_house/fig1_yearly_slot_trajectories.png)

At the individual pair level, {len(candidates)} word-frame pairs met the testing floor of at least 35 forum hits across at least four active years. Yet {len(strong_hits)} pairs survived false-discovery control, with the lowest adjusted q = {min_lex_q:.3f} shared by *post* in `classifier_noun` and *btw* in `discourse_tag` (Figure 6, Table 7). Under our stability rule, {st_counts['descriptively stable']} pairs held fitted seven-year changes within 25% of their pooled rate, led by *keep* in verbal aspect (2,576 hits, slope -0.0028), *case* in classifiers (559 hits, slope +0.0024), *like* in verb-object (151 hits, slope -0.0004), and *cut* in verbal aspect (292 hits, slope -0.0012). Meanwhile, {st_counts['inconclusive']} pairs stayed inconclusive and {st_counts['insufficient support']} fell below the testing floor.

![Figure 6. Largest positive and negative Theil–Sen lexical slope estimates among the 233 eligible item–frame pairs. Open circles indicate non-significance after Benjamini–Hochberg FDR correction.](figs_house/fig3_top_rising_falling_terms.png)

Long-run stability across years goes hand in hand with sharp single-year spikes above the four-year interior median. In 2019, classifier *bill* jumps from zero hits during 2016–2018 to {int(bill_cl['n_2019'])} hits ({float(bill_cl['per10k_2019']):.4f} per 10,000 tokens), with {bill_2019_shishi} of {int(bill_cl['n_2019'])} appearing on *時事台*. That same year, *panel* spikes to {panel_sh['spike_ratio']:.2f}x its four-year median (27 hits across *時事台*, *硬件台*, and *上班台*), *gear* peaks at {gear_sh['spike_ratio']:.2f}x (25 hits led by *時事台*), *ban* in verb-object reaches {ban_sh['spike_ratio']:.2f}x ({int(lex_by_pair[('ban','verb_object')]['n_2019'])} hits), and *deal* hits {deal_sh['spike_ratio']:.2f}x (28 hits). Earlier 2017 spikes center on *hall* ({hall_sh['spike_ratio']:.2f}x, 31 hits), *code* ({code_sh['spike_ratio']:.2f}x, 238 hits), and *gym* ({gym_sh['spike_ratio']:.2f}x, 35 hits). Because our store keeps annual board counts only for classifiers and lacks word-sense labels, and because 2019–2020 crosses the archive boundary ({pct_a1_2019:.2f}% archive 1 in 2019 vs. {pct_a2_2020:.2f}% archive 2 in 2020), ties to 2019 bill protests, gear demand, or moderation shifts stand strictly as open historical hypotheses.

**Table 7. Discourse-tag trajectories vary across seven-year, five-year, and fixed-board windows, while individual lexical slopes remain stable or inconclusive.** Representative series cover pooled sensitivities, directional candidates, a stable anchor, and a 2019 spike item.

{tbl7}

### 4.5 Stratified Automated Precision and Rejected-Context Audit

Across all {total_audit} blindly reviewed lines, the three independent model families achieve strong binary agreement, yielding a three-model Fleiss kappa of {la_ag['all_350']['fleiss_kappa']:.3f}, pairwise raw agreement from {100*la_ag['all_350']['pairwise']['hy4flash_vs_haiku55']['raw_agree']:.2f}% to {100*la_ag['all_350']['pairwise']['hy4flash_vs_dsflash']['raw_agree']:.2f}%, and Cohen kappa from {la_ag['all_350']['pairwise']['hy4flash_vs_haiku55']['cohens_kappa']:.3f} to {la_ag['all_350']['pairwise']['hy4flash_vs_dsflash']['cohens_kappa']:.3f} (Table 8). Within the {pos_audit} balanced positive hits, majority consensus classifies {la_ov['majority_valid_cs']['k']} / {pos_audit} as genuine bilingual switches or loanwords, reaching {100*la_ov['majority_valid_cs']['pct']:.2f}% with a 95% Wilson confidence interval from {100*la_ov['majority_valid_cs']['ci'][0]:.1f}% to {100*la_ov['majority_valid_cs']['ci'][1]:.1f}%, while {la_ov['unanimous_valid_cs']['k']} / {pos_audit} or {100*la_ov['unanimous_valid_cs']['pct']:.2f}% receive unanimous consensus across all three models. Weighting all 14 source-by-frame cells by actual corpus match volume across {la_sens['hit_weighted_14cell_total_hits']:,} tokens yields {100*la_sens['hit_weighted_14cell_majority_valid_pct']:.2f}% majority validity.

Sensitivity tests confirm uniform extraction precision across registers and grammatical frames. Excluding overlapping item PA-001 leaves {la_sens['excl_pa001_majority_valid_cs']['k']} / {la_sens['excl_pa001_n']} valid at {100*la_sens['excl_pa001_majority_valid_cs']['pct']:.2f}% and {la_sens['excl_pa001_majority_exact_frame']['k']} / {la_sens['excl_pa001_n']} exact-frame matches at {100*la_sens['excl_pa001_majority_exact_frame']['pct']:.2f}%. Balanced source validity reaches {100*la_src['LIHKG_forum']['majority_valid_cs']['pct']:.2f}% on LIHKG and {100*la_src['Alvanlii_ASR']['majority_valid_cs']['pct']:.2f}% in spoken audio (Table 8), with {la_ov['majority_valid_slot']['k']} / {pos_audit} fitting a target frame. Even without extractor labels, models assign the exact matching frame on {la_ov['majority_exact_frame']['k']} / {pos_audit} items at {100*la_ov['majority_exact_frame']['pct']:.2f}%, reaching 100.00% on verbal aspect, light verbs, and degree adjectives alongside {100*la_slot['verb_object']['majority_exact_frame']['pct']:.2f}% on `verb_object`, where eight misses divide across {la_sens['verb_object_exact_misses']['classifier_noun']} `classifier_noun`, {la_sens['verb_object_exact_misses']['other_valid_cs']} `other_valid_cs`, {la_sens['verb_object_exact_misses']['light_verb']} `light_verb`, and {la_sens['verb_object_exact_misses']['none']} invalid decision.

Across the {neg_audit} rejected contexts, automated ratings quantify the precision-recall balance of our strict whitelist cascade. All {la_rej['in_vocab_unresolved']['majority_valid_other_or_slot_k']} / {la_rej['in_vocab_unresolved']['n']} rejected tokens already listed in our inventory (`in_vocab_unresolved`, 100.0%) prove to be genuine bilingual insertions, mainly bare unframed nouns or modifiers, with {la_rej['in_vocab_unresolved']['majority_missed_7frame_k']} / {la_rej['in_vocab_unresolved']['n']} at {100*la_rej['in_vocab_unresolved']['majority_missed_7frame_pct']:.1f}% representing candidate seven-frame matches. By contrast, among {la_rej['out_of_vocab_adjacent_han']['n']} unlisted Han-adjacent English tokens, {la_rej['out_of_vocab_adjacent_han']['majority_invalid_k']} / {la_rej['out_of_vocab_adjacent_han']['n']} at {100*la_rej['out_of_vocab_adjacent_han']['majority_invalid_k']/la_rej['out_of_vocab_adjacent_han']['n']:.1f}% are brands, proper names, titles, or abbreviations, while only {la_rej['out_of_vocab_adjacent_han']['majority_missed_7frame_k']} / {la_rej['out_of_vocab_adjacent_han']['n']} at {100*la_rej['out_of_vocab_adjacent_han']['majority_missed_7frame_pct']:.1f}% fit a target frame. Inside the positive subset alone, near-ceiling agreement at {100*la_ag['positive_294']['mean_pairwise_raw_agree']:.2f}% mean pairwise agreement compresses kappa to {la_ag['positive_294']['fleiss_kappa']:.3f} via base-rate prevalence, showing why mixed audit packets remain essential.

**Table 8. Blind three-family automated LLM adjudication across 294 positive frame matches.** Values reflect majority consensus (at least two of three models) without human gold coding, and all-350 Fleiss kappa equals {la_ag['all_350']['fleiss_kappa']:.3f}.

{tbl8}

## 5. Discussion, Implications, and Limitations

### 5.1 Implications for Matrix Language Theory and Contact Typology

Our findings sharpen three debates in Cantonese–English contact grammar. First, English nouns do not collapse blindly onto generic *個* (*go3*) once plural *啲* (*di1*) and lexical habits are separated. Generic *個* dominates newer digital abstractions such as *post* at {post_cl_ge_pct:.1f}%, *video* at {video_ge_pct:.1f}%, and *app* at {app_ge_pct:.1f}%, yet established physical or digital schemas preserve specific classifiers such as *隻 game* at {game_zek_pct:.1f}% and *條 link* at {link_tiu_pct:.1f}%. Even more directly, the apparent `+3.80 pp` raw spoken excess in *個* reverses to `{drop_game['diff_pp']:+.2f} pp` without *game*. Setting plural *啲* aside exposes a genuine spoken excess of *個* over the 15 specific classifiers (`{fmt_pct(cl3_s['ge_singular_pct'], 2)}` vs. `{fmt_pct(cl3_f['ge_singular_pct'], 2)}`) that survives all {len(obs_cl_lemmas)} single-noun exclusions and holds across {std_cn['n_common_nouns']} shared nouns under pooled-frequency (`{fmt_pct(pf_cn['spoken_ge_share'], 2)}` vs. `{fmt_pct(pf_cn['forum_ge_share'], 2)}`) and equal noun-vote weights (`{fmt_pct(eq_cn['spoken_ge_share'], 2)}` vs. `{fmt_pct(eq_cn['forum_ge_share'], 2)}`). Second, the {len(as_pooled_lemmas) - as_zero_rows}-by-5 verb matrix (*V* = {as_indep['cramers_v']:.3f} overall, *V* = {nk_v:.3f} without *keep*) shows sharp stem-level particle structure matching Chan's (2008, 2022a) account, while leaving sense-level causes for coded follow-ups. Third, checking observed frames beside rule boundaries confirms that all 7 of 7 fully eligible stems enter every allowed slot cleanly.

### 5.2 Implications for Cantonese and Code-Mixed NLP

For Cantonese computational linguistics, these findings demonstrate why unparsed Chinese character counts distort bilingual distribution (Xiang et al. 2024, 2025) and extend recent classifier prediction research (Zhang et al. 2025) directly to code-switching. Zhang et al. (2025) observed that autoregressive language models lag behind bidirectional encoders when predicting Chinese classifiers from following noun semantics, while bilingual speakers anchor classifier choices directly onto lexicalized noun schemas (*隻 game* vs. *條 link* vs. *個 post*). First, identical English strings fulfill contrasting syntactic roles that surface counts merge. Counting *post* indiscriminately mixes {post_cl_ge_n:,} *個 post* phrases (`{post_cl_n:,}` total classifier hits) with {post_as_gwo_zo:,} *post 過* or *post 咗* verbal matches (`{int(post_as_row['n']):,}` aspect hits). Second, automated speech transcriptions diverge systematically from asynchronous forum discussions. In spoken YouTube segments, *ok* reaches {int(ok_row['spoken_n']):,} discourse-tag matches against {int(ok_row['forum_n']):,} on LIHKG, so excluding *ok* and *btw* lowers the tag rate ratio from {dt_no_ob['all_rate_ratio_spoken_over_forum']:.2f}x to {dt_no_ob['residual_rate_ratio_spoken_over_forum']:.2f}x. Without matched human audio transcripts, our analysis cannot isolate conversational speech habits from Whisper punctuation patterns, creator monologues, amplified plural *啲*, or sparse traditional *曬* characters (1 spoken hit vs. 237 forum hits). Multi-register evaluations should benchmark speech systems against human reference transcripts alongside written forums.

### 5.3 Limitations and Open Practices

Four clear limits govern conclusions from this atlas. First, although three-model blind review accepts {la_ov['majority_valid_cs']['k']} / {pos_audit} positive hits ({100*la_ov['majority_valid_cs']['pct']:.2f}% balanced, {100*la_sens['hit_weighted_14cell_majority_valid_pct']:.2f}% hit-weighted, {100*la_ov['majority_exact_frame']['pct']:.2f}% exact frame, {la_ag['all_350']['fleiss_kappa']:.3f} kappa across {total_audit} items), automated judges cannot replace native bilingual linguists, our local review sheet still needs rule tags hidden before human coding, and dual human annotation stays queued before journal review. Counts stay bounded to exact matches within our {s1['inventory_size']}-word list ({unobserved_inv} items unobserved) without open-ended syntactic parsing. Second, 2016 and 2022 hold only two months each, archive 1 hands off to archive 2 across 2019–2020, and block sampling pulls adjacent thread messages. Third, Mann–Kendall tests treat annual ranks as independent, fixed-board sums track 11 core boards (`{fb_share_pct:.2f}%` of exposure) without author controls, and Pearson chi-squared and Patefield tests check token counts across {as_pooled['n']:,} hits without cluster resampling. Fourth, YouTube speech differs from LIHKG across topic, speaker roles, and automated punctuation, so Table 6 reflects joint corpus and register shifts.

To protect user privacy and keep every metric checkable, no raw forum posts, speech lines, thread IDs, or user names appear anywhere in this paper or its release files. All grammar fragments in Table 2 are hand-built, and all tables compute straight from the frozen aggregate files in Table 9. Public release files cover `hk_codeswitch_diachronic_v2.0.md`, `paper_v2_house.tex` (with relative `figs_house/` paths), `figs_house/`, `linguistic_highlights_v2.json`, `morphosyntax_deep_v2.json`, `llm_precision_audit_summary_v2.json`, and the aggregate Table 9 files, while local logs, samplers, and raw-snippet packets stay strictly offline. For exact reproducibility, the offline archive reader scanned {arc_total('window_bytes'):,} decompressed tar-member bytes, cross-checked a static reference file (`codemix/en_in_yue.json`), fixed bootstrap seed {params['bootstrap_seed']} and Patefield seed {m2['verb_aspect_independence_pooled']['fixed_margin_mc_seed']}, and queried OpenCode endpoints `opencode-go/hy4-flash`, `opencode-go/deepseek-v4.1-flash`, and `opencode-go/claude-haiku-5-5`.

**Table 9. Companion zero-raw-text data files and aggregation keys.** All files contain aggregated counts, rates, or SHA-256 verification digests without raw user text.

{tbl9}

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
"""
    return md.strip() + "\n"


def check_prose_lint(md: str) -> list[str]:
    issues = []
    in_refs = False
    for idx, line in enumerate(md.splitlines(), 1):
        if line.startswith("## References"):
            in_refs = True
            continue
        if (
            in_refs
            or not line.strip()
            or line.startswith("#")
            or line.startswith("|")
            or line.startswith("**Keywords:")
            or line.startswith("Peter Pang")
            or line.startswith("Preprint ")
        ):
            continue
        clean = re.sub(r"https?://\S+", "", line)
        if ":" in clean:
            issues.append(f"L{idx}: colon in prose -> {clean[:90]}")
        if ";" in clean:
            issues.append(f"L{idx}: semicolon in prose -> {clean[:90]}")
        if "—" in clean:
            issues.append(f"L{idx}: em-dash in prose -> {clean[:90]}")
        for banned in [
            "rather than",
            "therefore",
            "thus",
            "instead",
            "whereas",
            "crucially",
            "most strikingly",
            "worse still",
            "taken together",
            "remarkably",
            "notably",
            "solves an apparent contradiction",
            "proves directly",
            "pin down",
            "earns its cost",
            "truly matters",
        ]:
            if re.search(rf"\b{re.escape(banned)}\b", clean, flags=re.I):
                issues.append(f"L{idx}: banned phrase '{banned}' -> {clean[:90]}")
    return issues


def main() -> None:
    data = load_all()
    md = build_markdown(data)
    issues = check_prose_lint(md)
    OUT_MD.write_text(md, encoding="utf-8")

    words = len(md.split())
    abs_match = re.search(r"## Abstract\s+(.*?)\s+\*\*Keywords:", md, flags=re.S)
    abs_words = len(abs_match.group(1).split()) if abs_match else 0
    print(f"Wrote {OUT_MD.name} | whitespace words={words} | abstract words={abs_words} | lint issues={len(issues)}")
    for iss in issues:
        print("  LINT:", iss)


if __name__ == "__main__":
    main()
