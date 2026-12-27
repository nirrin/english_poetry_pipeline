#!/usr/bin/env python3
"""
Generate a dark-themed 100% Stacked Bar Chart of Author Dominance in Core A
Avian Motif Candidates (Birds & Birdsong, N = 3,273 across 89 authors, 1798-1929).

Outputs:
  - outputs/topic_discovery/avian_author_dominance.svg
  - data/topics/avian_author_dominance.svg
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "motif_expansion/review_package/02_retrieval/poem_family_signals.csv"
OUT_PRIMARY = ROOT / "outputs/topic_discovery/avian_author_dominance.svg"
OUT_MIRROR = ROOT / "data/topics/avian_author_dominance.svg"

PERIODS = ["1798–1839", "1840–1869", "1870–1899", "1900–1929"]

HIGHLIGHT_COLORS = {
    "Felicia Hemans": ("#F59E0B", "#070B14"),   # Amber fill, dark navy text
    "Emily Dickinson": ("#E11D48", "#FFF1F2"),  # Rose fill, crisp light text
}
SECONDARY_PALETTE = [
    ("#38BDF8", "#070B14"),  # Sky blue fill, dark text for high contrast
    ("#64748B", "#F8FAFC"),  # Slate-500 fill, light text
    ("#475569", "#F8FAFC"),  # Slate-600 fill, light text
    ("#334155", "#F8FAFC"),  # Slate-700 fill, light text (rank 4 when no highlight)
]
OTHER_COLOR = "#1E293B"
OTHER_EDGE = "#334155"


def load_core_a_avian_candidates(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    if "family" in df.columns and "lexical" in df.columns:
        df = df[(df["family"] == "birds") & (df["lexical"] == True)].copy()  # noqa: E712
    required = {"poem_id", "author", "period"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns {sorted(missing)} in {csv_path}")
    return df


def compute_period_metrics(df: pd.DataFrame) -> list[dict]:
    records = []
    for period in PERIODS:
        sub = df[df["period"] == period]
        counts = sub["author"].value_counts()
        total = int(counts.sum())
        n_authors = int(len(counts))
        shares = counts / total
        n_eff = float(1.0 / (shares ** 2).sum())
        records.append(
            {
                "period": period,
                "total": total,
                "n_authors": n_authors,
                "n_eff": n_eff,
                "counts": counts,
                "shares": shares,
            }
        )
    return records


def build_figure(metrics: list[dict], transparent: bool = True) -> plt.Figure:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Liberation Sans", "Arial", "sans-serif"]
    plt.rcParams["svg.fonttype"] = "path"
    plt.rcParams["mathtext.fontset"] = "dejavusans"

    fig, ax = plt.subplots(figsize=(11.2, 6.6), dpi=150)
    if transparent:
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")
    else:
        fig.patch.set_facecolor("#0C0802")
        ax.set_facecolor("#0C0802")

    x_positions = np.arange(len(metrics))
    bar_width = 0.56

    for idx, rec in enumerate(metrics):
        shares = rec["shares"]
        total = rec["total"]
        n_authors = rec["n_authors"]
        n_eff = rec["n_eff"]

        top_authors = shares.iloc[:4]
        other_share = float(shares.iloc[4:].sum())

        bottom = 0.0
        sec_idx = 0

        for author, share in top_authors.items():
            pct = float(share * 100.0)
            if author in HIGHLIGHT_COLORS:
                color, text_color = HIGHLIGHT_COLORS[author]
                weight = "bold"
            else:
                color, text_color = SECONDARY_PALETTE[sec_idx % len(SECONDARY_PALETTE)]
                sec_idx += 1
                weight = "bold" if color == "#38BDF8" else "normal"

            ax.bar(
                idx,
                pct,
                bottom=bottom,
                width=bar_width,
                color=color,
                edgecolor="#0C0802",
                linewidth=1.2,
                zorder=3,
            )

            if pct >= 7.0:
                short_name = author.split()[-1] if len(author) > 16 else author
                label_fs = 8.2 if pct < 9.5 else 9.0
                ax.text(
                    idx,
                    bottom + pct / 2.0,
                    f"{short_name}\n{pct:.1f}%",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=label_fs,
                    fontweight=weight,
                    linespacing=1.15,
                    zorder=4,
                )
            bottom += pct

        if other_share > 0:
            other_pct = other_share * 100.0
            n_other = n_authors - len(top_authors)
            ax.bar(
                idx,
                other_pct,
                bottom=bottom,
                width=bar_width,
                color=OTHER_COLOR,
                edgecolor=OTHER_EDGE,
                linewidth=1.0,
                zorder=3,
            )
            if other_pct >= 8.0:
                ax.text(
                    idx,
                    bottom + other_pct / 2.0,
                    f"Other ({n_other} poets)\n{other_pct:.1f}%",
                    ha="center",
                    va="center",
                    color="#CBD5E1",
                    fontsize=8.8,
                    zorder=4,
                )

        # Top annotation: N, distinct authors (A), and N_eff
        ax.text(
            idx,
            102.2,
            f"N = {total:,}  |  A = {n_authors}\n$N_{{\\mathrm{{eff}}}}$ = {n_eff:.2f}",
            ha="center",
            va="bottom",
            color="#FCD34D",
            fontsize=9.2,
            fontweight="bold",
            linespacing=1.35,
            zorder=5,
        )

    ax.set_xticks(x_positions)
    ax.set_xticklabels(PERIODS, color="#F8FAFC", fontsize=11, fontweight="bold")
    ax.tick_params(axis="x", pad=8, color="#334155", labelcolor="#F8FAFC")
    ax.tick_params(axis="y", color="#334155", labelcolor="#94A3B8")
    ax.set_ylim(0, 115)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], color="#94A3B8", fontsize=9.5)
    ax.set_ylabel("Share of Avian Candidate Poems (%)", color="#CBD5E1", fontsize=10.5, labelpad=10)

    ax.set_title(
        "Author Dominance in Avian Motif Candidates Across Historical Periods (Core A)",
        color="#FFFBEB",
        fontsize=13.5,
        fontweight="bold",
        pad=24,
    )
    ax.text(
        0.5,
        1.018,
        "100% stacked share of top 4 poets per period (N = 3,273 avian candidates across 89 authors) with Inverse Simpson Effective Authors ($N_{\\mathrm{eff}}$)",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        color="#94A3B8",
        fontsize=9.2,
    )

    ax.yaxis.grid(True, linestyle="--", alpha=0.22, color="#94A3B8", zorder=0)
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#334155")

    legend_handles = [
        Patch(facecolor="#F59E0B", edgecolor="#0C0802", label="Felicia Hemans (1798–1839 leader)"),
        Patch(facecolor="#E11D48", edgecolor="#0C0802", label="Emily Dickinson (1840–1869 leader)"),
        Patch(facecolor="#38BDF8", edgecolor="#0C0802", label="Leading / Rank 2 Non-Dominant Poet"),
        Patch(facecolor="#64748B", edgecolor="#0C0802", label="Ranks 3–4 Poets"),
        Patch(facecolor=OTHER_COLOR, edgecolor=OTHER_EDGE, label="Other Poets (Grouped)"),
    ]
    leg = ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=3,
        frameon=False,
        fontsize=8.8,
        handlelength=1.4,
        columnspacing=1.6,
    )
    for txt in leg.get_texts():
        txt.set_color("#CBD5E1")

    fig.tight_layout(rect=(0.0, 0.04, 1.0, 0.98))
    return fig


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Core A Avian Author Dominance SVG.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--preview-png", type=Path, default=None, help="Optional dark-bg PNG preview path.")
    args = parser.parse_args()

    df = load_core_a_avian_candidates(args.input)
    metrics = compute_period_metrics(df)

    total_poems = sum(m["total"] for m in metrics)
    total_authors = int(df["author"].nunique())
    print(f"Loaded Core A avian candidates: N = {total_poems:,} poems across {total_authors} distinct authors")
    for m in metrics:
        leader = m["shares"].index[0]
        leader_pct = m["shares"].iloc[0] * 100.0
        print(
            f"  {m['period']}: N={m['total']:,}, A={m['n_authors']}, "
            f"N_eff={m['n_eff']:.2f}, leader={leader} ({leader_pct:.1f}%)"
        )

    fig = build_figure(metrics, transparent=True)
    for out_path in (OUT_PRIMARY, OUT_MIRROR):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, format="svg", transparent=True, bbox_inches="tight")
        # Namespace internal SVG IDs so inline embedding never collides with other SVGs
        svg_text = out_path.read_text(encoding="utf-8")
        import re as _re
        ids = set(_re.findall(r'\bid="([^"]+)"', svg_text))
        for raw_id in sorted(ids, key=len, reverse=True):
            ns_id = f"avian_{raw_id}"
            svg_text = svg_text.replace(f'id="{raw_id}"', f'id="{ns_id}"')
            svg_text = svg_text.replace(f'url(#{raw_id})', f'url(#{ns_id})')
            svg_text = svg_text.replace(f'href="#{raw_id}"', f'href="#{ns_id}"')
        out_path.write_text(svg_text, encoding="utf-8")
        print(f"Saved SVG: {out_path} ({out_path.stat().st_size:,} bytes)")
    plt.close(fig)

    if args.preview_png is not None:
        args.preview_png.parent.mkdir(parents=True, exist_ok=True)
        fig_preview = build_figure(metrics, transparent=False)
        fig_preview.savefig(args.preview_png, format="png", dpi=150, bbox_inches="tight", facecolor="#0C0802")
        plt.close(fig_preview)
        print(f"Saved preview PNG: {args.preview_png}")


if __name__ == "__main__":
    main()
