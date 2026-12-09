"""Merge the ratings and compare human and AI playtesters.

  python3 analysis/analyze.py

Inputs
  data/raw_human/P01.csv ... P06.csv  the files participants sent ("Copy my results" text)
  data/ai_scores.csv                  from tools/extract_chatgpt_logs.py
  data/assignment.csv, config/site.json

Outputs
  data/human_scores.csv     labelled human ratings (participant ID only, never names)
  analysis/results.md       tables used in the report
  analysis/figures/*.png    figures used in the report
"""
import argparse
import csv
import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CATS = ["engagement", "functionality", "continue_playing"]
CAT_LABEL = {"engagement": "Engagement", "functionality": "Functionality",
             "continue_playing": "Continue", "total": "Total (/30)"}
VERSIONS = ["original", "modified"]
# reference palette (dataviz skill): categorical slots 1-2, light surface
COLOR = {"original": "#257de0", "modified": "#f47230"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
# tiny samples: scipy warns that exact/normal p-values are approximate; the report says so
warnings.filterwarnings("ignore", category=UserWarning, module="scipy")


def md(df, index=False):
    """Markdown table without the optional 'tabulate' dependency."""
    if index:
        df = df.reset_index()
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if (isinstance(x, float) and np.isnan(x)) else str(x) for x in row) + " |")
    return "\n".join(lines)


def load_human(data, cfg, assignment):
    code2ver = {(g["id"], c): v for g in cfg["games"] for v, c in g["codes"].items()}
    frames = [pd.read_csv(p) for p in sorted((data / "raw_human").glob("*.csv"))]
    if not frames:
        return pd.DataFrame()
    h = pd.concat(frames, ignore_index=True)
    h["version"] = [code2ver[(g, str(c))] for g, c in zip(h["game"], h["version_code"])]
    h = h.merge(assignment[["participant_id", "game", "first_version"]], on=["participant_id", "game"])
    expected = np.where(h["play_position"] == 1, h["first_version"],
                        np.where(h["first_version"] == "original", "modified", "original"))
    bad = h[h["version"] != expected]
    if len(bad):
        raise SystemExit(f"play order does not match data/assignment.csv:\n{bad}")
    h[CATS] = h[CATS].apply(pd.to_numeric)
    h["total"] = h[CATS].sum(axis=1)
    cols = ["participant_id", "game", "version", "play_position", "first_version", *CATS, "total",
            "opened_at", "rated_at", "comment"]
    h = h[cols].sort_values(["game", "participant_id", "play_position"])
    return h


def load_ai(data):
    p = data / "ai_scores.csv"
    if not p.exists():
        return pd.DataFrame()
    a = pd.read_csv(p)
    a = a[a["total"].notna()].copy()
    if "excluded" in a:   # runs replaced for a procedural reason (agent/DEVIATIONS.md)
        a = a[a["excluded"].fillna("").astype(str).str.strip() == ""].copy()
    # a retry replaces the failed run of the same trial
    a["base"] = a["session_id"].str.replace(r"-retry\d*$", "", regex=True)
    a = a.sort_values("retry").groupby("base").tail(1)
    a[CATS + ["total"]] = a[CATS + ["total"]].apply(pd.to_numeric)
    return a


def summary_table(df, who, games):
    rows = []
    for g in games:
        for v in VERSIONS:
            d = df[(df["game"] == g["id"]) & (df["version"] == v)]
            row = {"rater": who, "game": g["name"], "version": v, "n": len(d)}
            for c in CATS + ["total"]:
                row[c] = f"{d[c].mean():.2f} ({d[c].std(ddof=1):.2f})" if len(d) > 1 else (f"{d[c].mean():.2f}" if len(d) else "")
            rows.append(row)
    return pd.DataFrame(rows)


def compare(h, a, games):
    rows = []
    for g in games:
        for c in CATS + ["total"]:
            row = {"game": g["name"], "category": CAT_LABEL[c]}
            if len(h):
                hh = h[h["game"] == g["id"]].pivot(index="participant_id", columns="version", values=c)
                d = (hh["modified"] - hh["original"]).dropna()
                row["human_diff"] = d.mean()
                row["human_p"] = stats.wilcoxon(d).pvalue if (d != 0).any() else 1.0
            if len(a):
                ao = a[(a["game"] == g["id"]) & (a["version"] == "original")][c]
                am = a[(a["game"] == g["id"]) & (a["version"] == "modified")][c]
                if len(ao) and len(am):
                    row["ai_diff"] = am.mean() - ao.mean()
                    row["ai_p"] = stats.mannwhitneyu(am, ao, alternative="two-sided").pvalue
            if "human_diff" in row and "ai_diff" in row:
                sgn = lambda x: "modified" if x > 0 else ("original" if x < 0 else "tie")  # noqa: E731
                row["human_prefers"], row["ai_prefers"] = sgn(row["human_diff"]), sgn(row["ai_diff"])
                row["agree"] = row["human_prefers"] == row["ai_prefers"]
            rows.append(row)
    return pd.DataFrame(rows)


def trial_label(a, game):
    if not len(a):
        return "0"
    n = a[a["game"] == game].groupby("version").size()
    return f"{n.min()}" if n.min() == n.max() else f"{n.min()}–{n.max()}"


def fig_totals(h, a, games, out):
    fig, axes = plt.subplots(1, len(games), figsize=(11, 3.6), sharey=True)
    rng = np.random.default_rng(0)
    for ax, g in zip(axes, games):
        for gi, (who, df) in enumerate([("Humans", h), ("AI", a)]):
            if not len(df):
                continue
            d = df[df["game"] == g["id"]]
            if who == "Humans":   # paired lines: one participant, both versions
                pv = d.pivot(index="participant_id", columns="version", values="total")
                for _, r in pv.iterrows():
                    ax.plot([gi * 3, gi * 3 + 1], [r["original"], r["modified"]], color=GRID, lw=1, zorder=1)
            for vi, v in enumerate(VERSIONS):
                x = gi * 3 + vi
                vals = d[d["version"] == v]["total"].to_numpy()
                jitter = rng.uniform(-0.12, 0.12, len(vals))
                ax.scatter(x + jitter, vals, s=22, color=COLOR[v], alpha=.55, edgecolor="white", linewidth=1, zorder=2)
                if len(vals):
                    ax.plot([x - .3, x + .3], [vals.mean()] * 2, color=COLOR[v], lw=2.5, solid_capstyle="round", zorder=3)
                    ax.text(x, vals.mean() + .9, f"{vals.mean():.1f}", ha="center", fontsize=8, color=INK)
        ax.set_xticks([0.5, 3.5], [f"Humans\n(n={h['participant_id'].nunique() if len(h) else 0})",
                                   f"AI\n({trial_label(a, g['id'])} trials)"])
        ax.set_title(g["name"], fontsize=10, color=INK)
        ax.set_xlim(-0.7, 4.7)
        ax.set_ylim(3, 31)
        ax.grid(axis="y", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        for s in ["top", "right", "left"]:
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=INK2, labelsize=8.5)
    axes[0].set_ylabel("Total rating (3-30)", color=INK2, fontsize=9)
    handles = [plt.Line2D([], [], color=COLOR[v], lw=2.5, label=f"{v.capitalize()} (bar = mean, dots = ratings)") for v in VERSIONS]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out / "totals_by_game.png", dpi=200)
    plt.close(fig)


def fig_diffs(cmp, games, out):
    if "human_diff" not in cmp or "ai_diff" not in cmp:
        return
    fig, axes = plt.subplots(1, len(games), figsize=(11, 3.2), sharex=True)
    cats = [CAT_LABEL[c] for c in CATS + ["total"]]
    for ax, g in zip(axes, games):
        d = cmp[cmp["game"] == g["name"]].set_index("category").loc[cats]
        y = np.arange(len(cats))[::-1]
        ax.axvline(0, color=INK2, lw=1)
        ax.scatter(d["human_diff"], y + .12, s=40, color=INK, label="Humans (paired mean)", zorder=3)
        ax.scatter(d["ai_diff"], y - .12, s=40, facecolor="white", edgecolor=INK, marker="D", label="AI (difference of means)", zorder=3)
        ax.set_yticks(y, cats if g is games[0] else [""] * len(cats))
        ax.set_title(g["name"], fontsize=10, color=INK)
        ax.grid(axis="x", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        for s in ["top", "right", "left"]:
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=INK2, labelsize=8.5)
        ax.set_xlabel("Modified − original", color=INK2, fontsize=8.5)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out / "differences.png", dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT, help="project root (default: this repo)")
    root = ap.parse_args().root
    data, out = root / "data", root / "analysis"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    cfg = json.loads((root / "config" / "site.json").read_text())
    games = cfg["games"]
    assignment = pd.read_csv(data / "assignment.csv")

    h = load_human(data, cfg, assignment)
    a = load_ai(data)
    if len(h):
        h.to_csv(data / "human_scores.csv", index=False, quoting=csv.QUOTE_MINIMAL)

    parts = ["# Results (generated by analysis/analyze.py)\n"]
    tables = [summary_table(df, who, games) for who, df in [("Humans", h), ("AI", a)] if len(df)]
    if tables:
        parts += ["## Mean (SD) ratings by game and version\n", md(pd.concat(tables)), ""]
    cmp = compare(h, a, games)
    if len(cmp.columns) > 2:
        show = cmp.copy()
        for c in ["human_diff", "ai_diff"]:
            if c in show:
                show[c] = show[c].map(lambda x: f"{x:+.2f}")
        for c in ["human_p", "ai_p"]:
            if c in show:
                show[c] = show[c].map(lambda x: f"{x:.3f}")
        parts += ["## Modified − original\n",
                  "Humans: paired difference over the 6 participants, Wilcoxon signed-rank p. "
                  "AI: difference of the two trial means, Mann-Whitney U p (5 trials per version; 6 for Retroban original, see agent/DEVIATIONS.md). "
                  "With n = 6 and 5 the tests have little power; read p-values as descriptive.\n",
                  md(show), ""]
    if len(h):
        order = h.assign(game=h["game"].map({g["id"]: g["name"] for g in games})).groupby(["game", "play_position"])["total"].mean().unstack()
        order.columns = ["played first", "played second"]
        parts += ["## Order check (humans): mean total by play position\n", md(order.round(2), index=True), ""]
    (out / "results.md").write_text("\n".join(parts))
    fig_totals(h, a, games, out / "figures")
    fig_diffs(cmp, games, out / "figures")
    print(f"humans: {h['participant_id'].nunique() if len(h) else 0} participants, {len(h)} rows; "
          f"AI: {len(a)} trials -> {out / 'results.md'}")


if __name__ == "__main__":
    main()
