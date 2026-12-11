"""Mine rich linguistic insights from the frozen Paper A v1.0 aggregate CSV & JSON."""
from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ART = Path(__file__).resolve().parent
CSV_PATH = BASE / "hk_codeswitch_diachronic_lexicon_v1.csv"
SUM_PATH = BASE / "diachronic_summary_v1.json"

SLOTS = [
    "classifier_noun",
    "verb_aspect",
    "verb_object",
    "verb_delimitative",
    "light_verb",
    "degree_adjective",
    "discourse_tag",
]
YEARS = ["2016", "2017", "2018", "2019", "2020", "2021", "2022"]


def fnum(val: str) -> float | None:
    if val is None or val == "":
        return None
    return float(val)


def main() -> None:
    with CSV_PATH.open("r", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    summary = json.loads(SUM_PATH.read_text(encoding="utf-8"))

    # 1. Top 15 per frame (by combined forum + spoken hits)
    top_by_frame = {}
    for slot in SLOTS:
        sub = [r for r in rows if r["slot"] == slot]
        sub.sort(key=lambda r: int(r["forum_n"]) + int(r["spoken_n"]), reverse=True)
        top_by_frame[slot] = [
            {
                "item": r["item"],
                "forum_n": int(r["forum_n"]),
                "spoken_n": int(r["spoken_n"]),
                "forum_per10k": round(float(r["forum_per10k"]), 4),
                "spoken_per10k": round(float(r["spoken_per10k"]), 4),
                "log_odds": round(float(r["spoken_minus_forum_log_odds"]), 3),
                "top_boards": r["top_boards_by_hits"],
                "trend": r["trend"],
            }
            for r in sub[:15]
        ]

    # 2. Multi-frame morphosyntactic integration (lemmas appearing in >= 3 frames)
    by_item = defaultdict(list)
    for r in rows:
        by_item[r["item"]].append(r)

    multi_frame = []
    full_verbal_paradigm = []
    for item, lst in by_item.items():
        slots_present = sorted({r["slot"] for r in lst})
        tot_hits = sum(int(r["forum_n"]) + int(r["spoken_n"]) for r in lst)
        if len(slots_present) >= 3:
            multi_frame.append(
                {
                    "item": item,
                    "n_frames": len(slots_present),
                    "frames": {
                        r["slot"]: {"forum_n": int(r["forum_n"]), "spoken_n": int(r["spoken_n"])}
                        for r in lst
                    },
                    "total_hits": tot_hits,
                }
            )
        verbal_frames = {s for s in slots_present if s.startswith("verb_") or s == "light_verb"}
        if len(verbal_frames) >= 3:
            full_verbal_paradigm.append(
                {
                    "item": item,
                    "verbal_frames": sorted(verbal_frames),
                    "total_hits": tot_hits,
                }
            )
    multi_frame.sort(key=lambda x: (-x["n_frames"], -x["total_hits"]))
    full_verbal_paradigm.sort(key=lambda x: (-len(x["verbal_frames"]), -x["total_hits"]))

    # 3. Sharpest register contrasts (record_support >= 50, 95% CI excluding 0)
    eligible_reg = [
        r
        for r in rows
        if int(r["record_support"]) >= 50
        and (
            float(r["ci_low"]) > 0
            or float(r["ci_high"]) < 0
        )
    ]
    spoken_skewed = sorted(
        [r for r in eligible_reg if float(r["ci_low"]) > 0],
        key=lambda r: float(r["spoken_minus_forum_log_odds"]),
        reverse=True,
    )[:20]
    forum_skewed = sorted(
        [r for r in eligible_reg if float(r["ci_high"]) < 0],
        key=lambda r: float(r["spoken_minus_forum_log_odds"]),
    )[:20]

    def fmt_reg(r: dict) -> dict:
        return {
            "item": r["item"],
            "slot": r["slot"],
            "forum_n": int(r["forum_n"]),
            "spoken_n": int(r["spoken_n"]),
            "forum_per10k": round(float(r["forum_per10k"]), 4),
            "spoken_per10k": round(float(r["spoken_per10k"]), 4),
            "log_odds": round(float(r["spoken_minus_forum_log_odds"]), 3),
            "ci95": [round(float(r["ci_low"]), 3), round(float(r["ci_high"]), 3)],
            "top_boards": r["top_boards_by_hits"],
        }

    # 4. Event shocks (>= 3x jump vs other interior years, min year hits >= 20) & top trends/anchors
    event_shocks = []
    for r in rows:
        yr_rates = {y: float(r[f"per10k_{y}"]) for y in YEARS}
        yr_hits = {y: int(r[f"n_{y}"]) for y in YEARS}
        interior = [y for y in ["2017", "2018", "2019", "2020", "2021"]]
        max_y = max(interior, key=lambda y: yr_rates[y])
        other_med = statistics.median(yr_rates[y] for y in interior if y != max_y)
        if yr_hits[max_y] >= 20 and other_med > 0 and yr_rates[max_y] / other_med >= 2.5:
            event_shocks.append(
                {
                    "item": r["item"],
                    "slot": r["slot"],
                    "peak_year": int(max_y),
                    "peak_n": yr_hits[max_y],
                    "peak_per10k": round(yr_rates[max_y], 4),
                    "other_interior_median_per10k": round(other_med, 4),
                    "spike_ratio": round(yr_rates[max_y] / other_med, 2),
                    "top_boards": r["top_boards_by_hits"],
                }
            )
    event_shocks.sort(key=lambda x: (-x["spike_ratio"], -x["peak_n"]))

    anchors = [
        {
            "item": r["item"],
            "slot": r["slot"],
            "forum_n": int(r["forum_n"]),
            "spoken_n": int(r["spoken_n"]),
            "sen_slope": round(float(r["sen_slope"]), 5),
        }
        for r in rows
        if r["trend"] == "descriptively stable"
    ]
    anchors.sort(key=lambda x: -(x["forum_n"] + x["spoken_n"]))

    # 5. Board ecology summary from JSON
    board_totals = summary.get("board_totals") or summary.get("top_boards") or {}

    out = {
        "n_lexicon_rows": len(rows),
        "n_distinct_forms": len(by_item),
        "top_by_frame": top_by_frame,
        "multi_frame_integration_ge3": multi_frame[:40],
        "full_verbal_paradigm_ge3": full_verbal_paradigm[:30],
        "spoken_skewed_top20": [fmt_reg(r) for r in spoken_skewed],
        "forum_skewed_top20": [fmt_reg(r) for r in forum_skewed],
        "event_shocks_top25": event_shocks[:25],
        "descriptively_stable_top20": anchors[:20],
        "board_summary_keys": list(summary.keys()),
    }
    (ART / "linguistic_highlights_v2.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md = [
        "# Linguistic Highlights Mined from Frozen v1.0 Paper A Data",
        "",
        f"- **Lexicon rows:** {len(rows):,} | **Distinct English forms:** {len(by_item):,}",
        f"- **Forms integrated into >= 3 frames:** {len(multi_frame)} (verbal paradigm >= 3 frames: {len(full_verbal_paradigm)})",
        f"- **Spoken-skewed items (`support >= 50`, CI > 0):** {len([r for r in eligible_reg if float(r['ci_low']) > 0])}",
        f"- **Forum-skewed items (`support >= 50`, CI < 0):** {len([r for r in eligible_reg if float(r['ci_high']) < 0])}",
        "",
        "## Top Multi-Frame Lemmas (Morphosyntactic Integration)",
    ]
    for m in multi_frame[:15]:
        frames_str = ", ".join(f"{k} ({v['forum_n']}+{v['spoken_n']})" for k, v in m["frames"].items())
        md.append(f"- **{m['item']}** ({m['n_frames']} frames, {m['total_hits']} hits): {frames_str}")
    md.append("")
    md.append("## Sharpest Register Divide (Top 10 Spoken-Skewed vs. Forum-Skewed)")
    md.append("### Spoken-Skewed (Higher in Alvanlii ASR)")
    for x in out["spoken_skewed_top20"][:10]:
        md.append(
            f"- **{x['item']}** (`{x['slot']}`): log-odds `{x['log_odds']:+.2f}` (forum `{x['forum_n']}`, spoken `{x['spoken_n']}`)"
        )
    md.append("### Forum-Skewed (Higher in LIHKG)")
    for x in out["forum_skewed_top20"][:10]:
        md.append(
            f"- **{x['item']}** (`{x['slot']}`): log-odds `{x['log_odds']:+.2f}` (forum `{x['forum_n']}`, spoken `{x['spoken_n']}`, boards: {x['top_boards']})"
        )
    md.append("")
    md.append("## Event-Shock Spikes (2017–2021 Peak Ratio >= 2.5x Median Other Interior Years)")
    for x in out["event_shocks_top25"][:15]:
        md.append(
            f"- **{x['item']}** (`{x['slot']}`): peaked **{x['peak_year']}** (`{x['peak_n']}` hits, `{x['peak_per10k']}/10k` = **{x['spike_ratio']}x** other years, boards: {x['top_boards']})"
        )
    md.append("")
    md.append("## Top Descriptively Stable Anchors")
    for x in out["descriptively_stable_top20"][:12]:
        md.append(f"- **{x['item']}** (`{x['slot']}`): forum `{x['forum_n']}`, spoken `{x['spoken_n']}`, slope `{x['sen_slope']}`")
    (ART / "LINGUISTIC_INSIGHTS_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Saved linguistic_highlights_v2.json and LINGUISTIC_INSIGHTS_REPORT.md")


if __name__ == "__main__":
    main()
