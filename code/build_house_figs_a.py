"""Generate all 6 house-styled figures for Paper A in figs_house/.

Uses frozen Stage-1 (../diachronic_summary_v1.json, ../hk_codeswitch_diachronic_lexicon_v1.csv)
and Stage-2 (morphosyntax_deep_v2.json, scan_morphosyntax_v2) artifacts read-only.
Never deletes ../figs/ or figs_v2/.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import matplotlib.colors as mc
import matplotlib.pyplot as plt
from matplotlib import ticker
import numpy as np

HERE = Path(__file__).resolve().parent
WAVE7 = HERE.parent.parent
PARENT = HERE.parent
sys.path.insert(0, str(WAVE7))
sys.path.insert(0, str(HERE))

import house_fig_style as hfs  # type: ignore  # noqa: E402

FIGS_HOUSE = HERE / "figs_house"
FIGS_HOUSE.mkdir(exist_ok=True)
AS = "verb_aspect"
CL = "classifier_noun"
DG = "degree_adjective"
CL_MARKERS = ["個", "啲", "隻", "張", "份", "間", "部", "條", "件", "款", "套", "本", "種", "架", "班", "堆", "組"]
AS_MARKERS = ["咗", "緊", "過", "住", "晒", "曬"]


def load_csv_pooled() -> dict:
    data: dict = {CL: {}, AS: {}}
    with (HERE / "classifier_selection_v2.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["corpus"] == "pooled" and r["year"] == "" and r["board"] == "" and r["lemma"]:
                data[CL][("pooled", "", "", r["lemma"])] = {m: int(r[f"n_{m}"]) for m in CL_MARKERS}
    with (HERE / "aspect_aktionsart_v2.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["corpus"] == "pooled" and r["year"] == "" and r["board"] == "" and r["lemma"]:
                data[AS][("pooled", "", "", r["lemma"])] = {m: int(r[f"n_{m}"]) for m in AS_MARKERS}
    return data

LABELS = {
    "classifier_noun": "Classifier + noun",
    "verb_aspect": "Verb + aspect",
    "degree_adjective": "Degree + adjective",
    "verb_object": "Verb + object",
    "verb_delimitative": "Verb + delimitative",
    "discourse_tag": "Discourse tag",
    "light_verb": "Light verb + English",
}
ORDER = [
    "classifier_noun",
    "verb_aspect",
    "verb_object",
    "degree_adjective",
    "verb_delimitative",
    "discourse_tag",
    "light_verb",
]
SHORT = {
    "classifier_noun": "Classifier",
    "verb_aspect": "Aspect",
    "verb_object": "Object",
    "degree_adjective": "Degree",
    "verb_delimitative": "Delimitative",
    "discourse_tag": "Discourse tag",
    "light_verb": "Light verb",
}


def ranked(tab: dict, limit: int):
    return sorted(
        ((item, c) for (src, _y, _b, item), c in tab.items() if src == "pooled" and item),
        key=lambda p: (-sum(p[1].values()), p[0]),
    )[:limit]


def extremes(lex: list[dict], limit: int = 5) -> list[dict]:
    common = [r for r in lex if r["bh_q"] != ""]
    ranked_rows = sorted(common, key=lambda r: (float(r["sen_slope"]), r["item"], r["slot"]))
    return (
        [r for r in ranked_rows if float(r["sen_slope"]) < 0][:limit]
        + [r for r in ranked_rows[::-1] if float(r["sen_slope"]) > 0][:limit]
    )


def render_fig1_yearly(s1: dict) -> None:
    years = s1["years"]
    slots = {r["slot"]: r for r in s1["slots"]}
    fig, axs = plt.subplots(2, 4, figsize=(10.2, 4.4), sharex=True)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.82, bottom=0.14, wspace=0.22, hspace=0.34)
    for ax, slot in zip(axs.flat, ORDER):
        obs = [slots[slot][f"per10k_{y}"] for y in years]
        ax.plot(years, obs, color=hfs.BLUE, marker="o", ms=3.8, lw=1.9, zorder=3)
        fixed = s1["fixed_board_per10k"].get(slot, {})
        if fixed:
            fx = [fixed.get(str(y), np.nan) for y in years]
            ax.plot(years, fx, color=hfs.ORANGE, ls="--", lw=1.5, zorder=2)
        hfs.add_zone(ax, 2018.6, 2019.4, "", axis="x", color=hfs.WARM_BG)
        ax.set_ylim(bottom=0, top=max(obs) * 1.18)
        ax.set_title(LABELS[slot], fontsize=9.6, fontweight="bold", loc="left", pad=5)
        ax.set_xticks(years[::2])
        ax.set_xticklabels([f"'{str(y)[2:]}" for y in years[::2]], fontsize=8.4)
        ax.yaxis.set_major_locator(ticker.MaxNLocator(4))
        hfs.style_axes(ax, grid_axis="y", show_bottom_spine=True)
    axs.flat[-1].set_visible(False)
    fig.text(0.015, 0.48, "Matches per 10,000 tokens", rotation=90, va="center", ha="center", fontsize=9.8, color=hfs.INK)
    fig.text(0.53, 0.03, "Reply year (Hong Kong time; shaded band = 2019 calendar year)", ha="center", fontsize=9.3, color=hfs.MUTE)
    hfs.add_house_head(
        fig,
        "Discourse tags decline monotonically while structural frames hold steady",
        "Annual LIHKG forum rates across all seven syntactic frames, 2016–2022 (N = 2,595,184 replies)",
        legend_items=[
            ("\u25cf", hfs.BLUE, "Observed corpus rate"),
            ("\u2500", hfs.ORANGE, "Fixed-board-mix reweighted"),
        ],
        title_fs=14.6,
    )
    hfs.polish_and_save(fig, FIGS_HOUSE / "fig1_yearly_slot_trajectories.png", grid_axis="y")


def render_fig2_contrast(s1: dict) -> None:
    slots = {r["slot"]: r for r in s1["slots"]}
    fig, ax = plt.subplots(figsize=(9.2, 3.6))
    fig.subplots_adjust(left=0.22, right=0.96, top=0.77, bottom=0.16)
    ax.axvline(0, color="#999999", lw=1.1, ls=(0, (3, 3)), zorder=1)
    for y, slot in enumerate(ORDER[::-1]):
        r = slots[slot]
        x = r["spoken_minus_forum_log_odds"]
        col = hfs.GREEN if x > 0 else hfs.ORANGE
        ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=col, lw=2.4, zorder=3)
        ax.scatter([x], [y], s=52, color=col, zorder=4)
        offset = 0.06 if x >= 0 else -0.06
        ha = "left" if x >= 0 else "right"
        pos_x = r["ci_high"] + 0.06 if x >= 0 else r["ci_low"] - 0.06
        ax.text(pos_x, y, f"{x:+.2f}", va="center", ha=ha, fontsize=8.4, color=hfs.DARK)
    ax.set_yticks(range(len(ORDER)))
    ax.set_yticklabels([LABELS[k] for k in ORDER[::-1]], fontsize=9.2)
    ax.set_xlim(-1.46, 1.72)
    ax.set_ylim(-0.6, len(ORDER) - 0.35)
    ax.set_xlabel("Log-odds difference (spoken ASR minus LIHKG forum, 95% cluster CI)", fontsize=9.6)
    hfs.add_house_head(
        fig,
        "Spoken Cantonese favors discourse tags; forum prose favors light verbs",
        "Modality log-odds contrasts across 52.59M forum tokens and 96.71M spoken ASR tokens",
        legend_items=[
            ("\u25cf", hfs.GREEN, "Higher in spoken ASR"),
            ("\u25cf", hfs.ORANGE, "Higher in LIHKG forum"),
        ],
        title_fs=14.4,
    )
    hfs.polish_and_save(fig, FIGS_HOUSE / "fig2_spoken_vs_forum_slots.png", grid_axis="x")


def render_fig3_extremes(lex: list[dict]) -> None:
    items = sorted(extremes(lex), key=lambda r: float(r["sen_slope"]))
    fig, ax = plt.subplots(figsize=(9.2, 4.3))
    fig.subplots_adjust(left=0.28, right=0.96, top=0.79, bottom=0.14)
    ax.axvline(0, color="#999999", lw=1.1, ls=(0, (3, 3)), zorder=1)
    for y, r in enumerate(items):
        slope = float(r["sen_slope"])
        sig = float(r["bh_q"]) <= 0.05
        col = hfs.ORANGE if slope < 0 else hfs.GREEN
        ax.hlines(y, 0, slope, color=col, lw=2.3, zorder=2)
        ax.scatter(
            [slope], [y], s=54,
            edgecolor=col, facecolor=col if sig else "white", linewidth=1.6, zorder=4,
        )
        dx = 0.008 if slope >= 0 else -0.008
        ha = "left" if slope >= 0 else "right"
        ax.text(slope + dx, y, f"{slope:+.4f}", va="center", ha=ha, fontsize=8.2, color=hfs.DARK)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{r['item']}  ({SHORT[r['slot']]})" for r in items], fontsize=9.0)
    slopes_all = [float(r["sen_slope"]) for r in items]
    smin, smax = min(slopes_all), max(slopes_all)
    ax.set_xlim(smin - 0.068, smax + 0.068)
    ax.set_ylim(-0.65, len(items) - 0.35)
    ax.set_xlabel("Theil–Sen annual slope (matches per 10,000 tokens per year)", fontsize=9.6)
    hfs.add_house_head(
        fig,
        "Zero individual item slopes survive FDR correction across seven years",
        "Largest negative and positive 2016–2022 trajectories among 233 tested item–frame pairs (open = FDR q > 0.05)",
        legend_items=[
            ("\u25cb", hfs.ORANGE, "Declining slope (uncorrected)"),
            ("\u25cb", hfs.GREEN, "Rising slope (uncorrected)"),
        ],
        title_fs=14.4,
    )
    hfs.polish_and_save(fig, FIGS_HOUSE / "fig3_top_rising_falling_terms.png", grid_axis="x")


def render_fig4_heatmap(s1: dict) -> None:
    groups: dict[int, list] = {}
    for r in s1["board_years"]:
        b = r["board"]
        if b not in groups:
            groups[b] = [r["name"], 0, np.zeros(len(ORDER))]
        g = groups[b]
        g[1] += r["tokens"]
        g[2] += [r["hits"][slot] for slot in ORDER]
    top = sorted(groups, key=lambda b: (-groups[b][1], b))[:8]
    vals = np.array([groups[b][2] * 10000 / groups[b][1] for b in top])
    cmap = mc.LinearSegmentedColormap.from_list("house_teal", ["#f4f8f7", "#bfe0d8", "#489b8d", "#185d5a"])

    fig, ax = plt.subplots(figsize=(9.8, 4.3))
    fig.subplots_adjust(left=0.22, right=0.97, top=0.77, bottom=0.06)
    ax.imshow(vals, cmap=cmap, aspect="auto", vmin=0)
    for y in range(len(top)):
        for x, v in enumerate(vals[y]):
            ax.text(
                x, y, f"{v:.2f}",
                ha="center", va="center",
                color="white" if v > vals.max() * 0.56 else hfs.INK,
                fontsize=9.2, fontweight="bold" if v > 8 else "normal",
            )
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels([groups[b][0] for b in top], fontsize=9.6)
    ax.set_xticks(range(len(ORDER)))
    ax.set_xticklabels([SHORT[k] for k in ORDER], fontsize=9.2, fontweight="bold")
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=6)
    ax.set_xticks(np.arange(0.5, len(ORDER)), minor=True)
    ax.set_yticks(np.arange(0.5, len(top)), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.6)
    ax.tick_params(which="minor", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    hfs.add_house_head(
        fig,
        "Digital and gaming boards reach tenfold higher noun insertion than news",
        "Insertion density per 10,000 tokens across the eight largest LIHKG boards and seven frames",
        title_fs=14.4,
    )
    hfs.polish_and_save(fig, FIGS_HOUSE / "fig4_board_domain_heatmap.png", grid_axis="none")


def render_fig5_classifiers(s2: dict, data: dict) -> None:
    fig = plt.figure(figsize=(11.6, 5.9), facecolor="white")
    # Left panel: top 12 nouns with rounded horizontal bars
    ax = fig.add_axes([0.05, 0.13, 0.48, 0.59])
    ax.set(xlim=(0, 1.02), ylim=(11.6, -1.0))
    ax.axis("off")
    ax.text(-0.0, 1.09, "A  Most frequent nouns (pooled counts)", transform=ax.transAxes, fontsize=10.5, fontweight="bold", color=hfs.INK, clip_on=False)
    for x, t, ha in [(0, "Noun", "left"), (0.31, "Hits", "right"), (0.345, "Share with generic 個", "left"), (0.87, "個", "right"), (0.97, "Mode¹", "center")]:
        ax.text(x, -0.78, t, va="center", ha=ha, color=hfs.MUTE, fontsize=8.6)
    for i, (item, c) in enumerate(ranked(data[CL], 12)):
        total = sum(c.values())
        frac = c["個"] / total
        ax.text(0, i, item, va="center", fontsize=9.3, color=hfs.INK)
        ax.text(0.31, i, f"{total:,}", va="center", ha="right", fontsize=8.8, color=hfs.MUTE)
        ax.barh(i, 0.42, color="#e6ecef", left=0.345, height=0.52)
        hfs.draw_aa_hbar(ax, i, 0.345 + 0.42 * frac, base=0.345, height=0.52, color=hfs.BLUE)
        ax.text(0.87, i, f"{100 * frac:.1f}%", ha="right", va="center", fontsize=8.8, color=hfs.INK)
        best = max(c[m] for m in CL_MARKERS[1:])
        modal = "·".join(m for m in CL_MARKERS[1:] if c[m] == best) if best else "—"
        ax.text(0.97, i, modal, ha="center", va="center", fontsize=9.4, color=hfs.INK)
    game_c = data[CL][("pooled", "", "", "game")]
    link_c = data[CL][("pooled", "", "", "link")]
    game_zek_pct = 100.0 * game_c["隻"] / sum(game_c.values())
    link_tiu_pct = 100.0 * link_c["條"] / sum(link_c.values())
    fig.text(
        0.05,
        0.045,
        f"¹ Most frequent alternative among the 16 non-個 classifiers (e.g., 隻 game {game_zek_pct:.1f}%, 條 link {link_tiu_pct:.1f}%).",
        fontsize=8.6,
        color=hfs.MUTE,
    )

    # Top-right panel: Forum vs Spoken 個 share (All 17, Singular ex-啲, Pooled-freq & Equal-vote 462 common nouns)
    ax_b = fig.add_axes([0.675, 0.49, 0.275, 0.23])
    ax_b.set(xlim=(0, 1.12), ylim=(3.65, -0.65))
    ax_b.axis("off")
    ax_b.text(-0.34, 1.12, "B  Generic 個 share by modality", transform=ax_b.transAxes, fontsize=10.5, fontweight="bold", color=hfs.INK, clip_on=False)
    effect = s2["contrasts"][CL]
    cl_f = s2["corpus_profiles"]["forum"][CL]
    cl_s = s2["corpus_profiles"]["spoken"][CL]
    f_sing = cl_f["n_個"] / (cl_f["n"] - cl_f["n_啲"])
    s_sing = cl_s["n_個"] / (cl_s["n"] - cl_s["n_啲"])
    std_cn = s2["common_noun_standardized"]
    pf_cn = std_cn["pooled_frequency_weighted"]
    eq_cn = std_cn["equal_noun_vote_weighted"]
    b_rows = [
        ("All 17 markers", effect["forum"]["share"], effect["spoken"]["share"]),
        ("Singular (ex-啲)", f_sing, s_sing),
        ("462 nouns (pooled wt)", pf_cn["forum_ge_share"], pf_cn["spoken_ge_share"]),
        ("462 nouns (equal wt)", eq_cn["forum_ge_share"], eq_cn["spoken_ge_share"]),
    ]
    for i, (lbl, vf, vs) in enumerate(b_rows):
        ax_b.text(-0.04, i, lbl, ha="right", va="center", fontsize=8.4, color=hfs.INK)
        hfs.draw_aa_hbar(ax_b, i - 0.14, vf, base=0.0, height=0.22, color=hfs.ORANGE, label_val=f"{100 * vf:.2f}%", label_fs=7.9)
        hfs.draw_aa_hbar(ax_b, i + 0.14, vs, base=0.0, height=0.22, color=hfs.GREEN, label_val=f"{100 * vs:.2f}%", label_fs=7.9)
    lo, hi = (100 * effect[k] for k in ("ci_low", "ci_high"))
    fig.text(0.585, 0.435, f"All-marker CI: {100 * effect['spoken_minus_forum']:+.2f} pp [{lo:+.2f}, {hi:+.2f}]; ex-game reverses (-0.39 pp)", fontsize=8.2, color=hfs.MUTE)

    # Bottom-right panel: Annual forum 個 share
    ax_c = fig.add_axes([0.625, 0.11, 0.335, 0.215])
    fig.text(0.585, 0.375, "C  Annual LIHKG forum 個 share", fontsize=10.5, fontweight="bold", color=hfs.INK)
    tr = s2["forum_trends"]["ge_share"]
    x, y = np.array(tr["years"]), 100 * np.array(tr["annual_values"])
    ax_c.plot(x, y, color=hfs.ORANGE, marker="o", ms=5.0, lw=2.0, zorder=3)
    ax_c.set_xlim(2015.7, 2022.3)
    ax_c.set_ylim(math.floor((y.min() - 3) / 5) * 5, math.ceil((y.max() + 3) / 5) * 5)
    ax_c.yaxis.set_major_locator(ticker.MultipleLocator(5))
    ax_c.yaxis.set_major_formatter(ticker.PercentFormatter(100, decimals=0))
    ax_c.set_xticks(x)
    ax_c.set_xticklabels([f"'{str(yy)[2:]}" for yy in x], fontsize=8.5)
    for xx, yy in zip(x, y):
        ax_c.text(xx, yy + 0.9, f"{yy:.1f}", ha="center", va="bottom", fontsize=8.3, color=hfs.DARK)
    hfs.style_axes(ax_c, grid_axis="y", show_bottom_spine=True)
    fig.text(0.585, 0.035, f"Sen slope {tr['sen_slope_per_year'] * 100:+.2f} pp/yr · Exact MK p = {tr['mk_two_sided_p']:.3f}", fontsize=8.4, color=hfs.MUTE)

    hfs.add_house_head(
        fig,
        "Semantic classifier selection resists collapse onto generic 個",
        "84,973 classifier + English noun hits across 17 markers (35,178 forum; 49,795 spoken ASR)",
        legend_items=[
            ("\u25cf", hfs.BLUE, "Pooled 個 share"),
            ("\u25cf", hfs.ORANGE, "LIHKG forum"),
            ("\u25cf", hfs.GREEN, "Spoken ASR"),
        ],
        title_fs=15.0,
    )
    hfs.polish_and_save(fig, FIGS_HOUSE / "fig5_classifier_specificity.png", grid_axis="y")


def render_fig6_aspect_degree(s2: dict, data: dict) -> None:
    fig = plt.figure(figsize=(11.6, 6.2), facecolor="white")
    rows = ranked(data[AS], 12)
    ax = fig.add_axes([0.165, 0.11, 0.345, 0.56])
    z = np.array([[*(c[m] for m in AS_MARKERS[:4]), c["晒"] + c["曬"]] for _, c in rows], dtype=float)
    z = z / z.sum(axis=1)[:, None] * 100.0
    cmap = mc.LinearSegmentedColormap.from_list("aspect_house", ["#f4f8f7", "#bfe0d8", "#489b8d", "#185d5a"])
    ax.imshow(z, aspect="auto", cmap=cmap, vmin=0, vmax=100, interpolation="none")
    ax.set_xticks(range(5))
    ax.set_xticklabels(["咗", "緊", "過", "住", "晒/曬"], fontsize=9.6)
    ax.xaxis.tick_top()
    ax.set_yticks([])
    ax.tick_params(length=0, pad=5)
    ax.set_xticks(np.arange(0.5, 5), minor=True)
    ax.set_yticks(np.arange(0.5, 12), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.6)
    ax.tick_params(which="minor", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for i, (item, c) in enumerate(rows):
        ax.text(-0.34, i, item, ha="left", va="center", transform=ax.get_yaxis_transform(), fontsize=9.3, color=hfs.INK)
        ax.text(-0.025, i, f"{sum(c.values()):,}", ha="right", va="center", transform=ax.get_yaxis_transform(), fontsize=8.4, color=hfs.MUTE)
        for j, x in enumerate(z[i]):
            ax.text(j, i, f"{x:.1f}", va="center", ha="center", color="white" if x > 66 else hfs.INK, fontsize=8.6)
    ax.text(-0.34, 1.13, "A  Aspect profile by verb (row %)", transform=ax.transAxes, fontsize=10.5, fontweight="bold", color=hfs.INK, clip_on=False)
    st = s2["verb_aspect_independence_pooled"]
    fig.text(0.048, 0.040, f"All {st['verb_rows']} nonzero verbs: χ²({st['df']}) = {st['chi_square']:,.2f}, Cramér's V = {st['cramers_v']:.3f}", fontsize=8.6, color=hfs.MUTE)

    ax_r = fig.add_axes([0.695, 0.31, 0.255, 0.36])
    ax_r.set(xlim=(0, 0.92), ylim=(2.5, -0.7))
    ax_r.axis("off")
    ax_r.text(-0.47, 1.19, "B  Degree modifier register split", transform=ax_r.transAxes, fontsize=10.5, fontweight="bold", color=hfs.INK, clip_on=False)
    for i, (group, label) in enumerate([("vernacular", "Vernacular"), ("neutral", "Neutral/formal"), ("other", "Other")]):
        ax_r.text(-0.06, i, label, ha="right", va="center", fontsize=9.5, color=hfs.INK)
        for offset, corpus, clr in [(-0.16, "forum", hfs.ORANGE), (0.16, "spoken", hfs.GREEN)]:
            p = s2["corpus_profiles"][corpus][DG]
            rate = p["n_" + group] / p["n"]
            hfs.draw_aa_hbar(ax_r, i + offset, rate, base=0.0, height=0.25, color=clr, label_val=f"{100 * rate:.1f}%", label_fs=8.8)

    t = s2["contrasts"][DG]
    fig.text(0.575, 0.215, f"Spoken − forum vernacular log odds: {t['spoken_minus_forum']:+.3f} (95% CI {t['ci_low']:+.3f} to {t['ci_high']:+.3f})", fontsize=9.2, color=hfs.INK)
    fig.text(0.575, 0.165, "Vernacular: 勁 超 咁 有啲   ·   Neutral: 好 非常 十分 比較 更加", fontsize=8.6, color=hfs.MUTE)

    hfs.add_house_head(
        fig,
        "Verb–aspect surface co-occurrence by stem; degree adverbs track register",
        "Left: 19,812 verb + aspect hits; Right: 9,008 degree + English adjective hits",
        legend_items=[
            ("\u25cf", hfs.ORANGE, "LIHKG forum"),
            ("\u25cf", hfs.GREEN, "Spoken ASR"),
        ],
        title_fs=14.2,
    )
    hfs.polish_and_save(fig, FIGS_HOUSE / "fig6_aspect_aktionsart_matrix.png", grid_axis="none")


def main() -> None:
    hfs.apply_house_rc()
    s1 = json.loads((PARENT / "diachronic_summary_v1.json").read_text(encoding="utf-8"))
    with (PARENT / "hk_codeswitch_diachronic_lexicon_v1.csv").open(encoding="utf-8-sig", newline="") as f:
        lex = list(csv.DictReader(f))
    s2 = json.loads((HERE / "morphosyntax_deep_v2.json").read_text(encoding="utf-8"))
    data = load_csv_pooled()

    render_fig1_yearly(s1)
    render_fig2_contrast(s1)
    render_fig3_extremes(lex)
    render_fig4_heatmap(s1)
    render_fig5_classifiers(s2, data)
    render_fig6_aspect_degree(s2, data)
    print("Generated Paper A figs_house:", sorted(x.name for x in FIGS_HOUSE.glob("*.png")))


if __name__ == "__main__":
    main()
