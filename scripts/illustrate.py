"""Generate the graphical abstract, plates, evidence figures and registry from JSON.

Every number drawn or written into a figure, caption or alt description is read
from the committed measurement records at generation time.  The script is
deterministic and runs offline with matplotlib and Pillow.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT)]

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402
import yaml  # noqa: E402

SPEC = json.loads((ROOT / "scripts/edition.json").read_text())
PILOT = json.loads((ROOT / "evidence/pilot.json").read_text())
ROBUST = json.loads((ROOT / "evidence/robustness.json").read_text())
EXTENSION = json.loads((ROOT / "evidence/extension.json").read_text())
GENERATIVE = json.loads((ROOT / "evidence/generative.json").read_text())
PRIMARY = json.loads((ROOT / "evidence/primary.json").read_text())
SECOND = json.loads((ROOT / "evidence/second.json").read_text())
VALIDATION_PRIMARY = json.loads((ROOT / "evidence/validation-primary.json").read_text())
VALIDATION_SECOND = json.loads((ROOT / "evidence/validation-second.json").read_text())
VALIDATION_SUMMARY = json.loads((ROOT / "evidence/validation-summary.json").read_text())
PUBLIC = json.loads((ROOT / "evidence/public-summary.json").read_text())
DOMAIN = json.loads((ROOT / "evidence/domain-check.json").read_text())
DESIGN = {
    "primary": json.loads((ROOT / "studies/primary/design.json").read_text()),
    "second": json.loads((ROOT / "studies/second/design.json").read_text()),
}
PROTOCOL = {
    "primary": json.loads((ROOT / "studies/primary/protocol.json").read_text()),
    "second": json.loads((ROOT / "studies/second/protocol.json").read_text()),
}
EXPLORE = {
    "primary": json.loads((ROOT / "exploratory/primary.json").read_text()),
    "second": json.loads((ROOT / "exploratory/second.json").read_text()),
}

DPI = 160
INK = "#102d42"
MUTED = "#465d70"
RULE = "#c9d5dd"
GRID = "#dde6ec"
BLUE = SPEC["color"]
LIGHT = SPEC["light"]
TEAL = "#006958"
ORANGE = "#ae4b16"
PALEBLUE = "#eef3fa"
WHITE = "#ffffff"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "svg.fonttype": "none",
    }
)


def minus(text: str) -> str:
    return text.replace("-", "\u2212")


def fmt(value: float, digits: int = 4) -> str:
    if value == 0:
        return "0"
    return minus(format(value, f".{digits}g"))


def fmt_signed(value: float, digits: int = 4) -> str:
    if value == 0:
        return "0"
    return minus(format(value, f"+.{digits}g"))


def fmt_pm(mean: float, se: float, digits: int = 4) -> str:
    if mean == 0 and se == 0:
        return "0 (SE 0)"
    return f"{fmt(mean, digits)} (SE {fmt(se, digits)})"


def save_rgb(fig, path: Path) -> None:
    fig.savefig(path, dpi=DPI, facecolor=WHITE, edgecolor="none")
    plt.close(fig)
    with Image.open(path) as im:
        im.convert("RGB").save(path)


def canvas(width: int, height: int):
    fig = plt.figure(figsize=(width / DPI, height / DPI), dpi=DPI, facecolor=WHITE)
    return fig


def bare_axes(fig, rect):
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    return ax


def box(ax, x, y, w, h, *, fill=WHITE, edge=BLUE, lw=1.4, radius=0.025, z=1):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.006,rounding_size={radius}",
        facecolor=fill,
        edgecolor=edge,
        linewidth=lw,
        zorder=z,
    )
    ax.add_patch(patch)
    return patch


def arrow(ax, x0, y0, x1, y1, *, color=BLUE, lw=1.6, style="-|>", ls="-", z=2):
    patch = FancyArrowPatch(
        (x0, y0),
        (x1, y1),
        arrowstyle=style,
        mutation_scale=14,
        color=color,
        linewidth=lw,
        linestyle=ls,
        shrinkA=0,
        shrinkB=0,
        zorder=z,
    )
    ax.add_patch(patch)
    return patch


def footer(fig, left: str, right: str = "evidence written from committed JSON"):
    fig.text(0.045, 0.032, left, fontsize=8.8, color=MUTED, ha="left", va="center")
    fig.text(0.955, 0.032, right, fontsize=8.8, color=MUTED, ha="right", va="center")
    fig.lines.append(
        plt.Line2D(
            [0.045, 0.955],
            [0.060, 0.060],
            transform=fig.transFigure,
            color=RULE,
            linewidth=0.8,
        )
    )


def plate_header(fig, index: int, title: str, subtitle: str):
    fig.text(0.045, 0.956, "GNN  /  " + SPEC["series"].upper(), fontsize=10.5, color=BLUE, weight="bold")
    fig.text(0.955, 0.956, f"PLATE {index:02d}  /  04", fontsize=10.5, color=INK, family="DejaVu Sans Mono", ha="right")
    fig.lines.append(
        plt.Line2D([0.045, 0.955], [0.935, 0.935], transform=fig.transFigure, color=BLUE, linewidth=2.4)
    )
    fig.text(0.045, 0.885, title, fontsize=21, color=INK, weight="bold", va="center")
    fig.text(0.045, 0.842, subtitle, fontsize=11.5, color=BLUE, va="center")


def interpretation_block(fig, text: str, source_line: str):
    fig.text(0.045, 0.145, "INTERPRETATION", fontsize=9, color=BLUE, weight="bold", va="center")
    fig.text(0.045, 0.104, text, fontsize=10.2, color=INK, va="center", wrap=True)
    footer(fig, source_line)


# ---------------------------------------------------------------- plates 00a-00d


def plate_one():
    values = PILOT["panels"][0]["values"]
    labels = PILOT["panels"][0]["labels"]
    means = PILOT["pilot"]["means"]
    fast = means["deadline"]["class_totals"]["fast"]["count"]
    slow = means["deadline"]["class_totals"]["slow"]["count"]
    contrasts = [
        ("Deadline \u2212 Uncertainty", PILOT["pilot"]["deadline_minus_uncertainty"]["mean_log_loss"]["mean"], PILOT["pilot"]["deadline_minus_uncertainty"]["mean_log_loss"]["world_se"]),
        ("Deadline \u2212 Info/min", PILOT["pilot"]["deadline_minus_information_rate"]["mean_log_loss"]["mean"], PILOT["pilot"]["deadline_minus_information_rate"]["mean_log_loss"]["world_se"]),
    ]
    fig = canvas(2000, 1240)
    plate_header(fig, 1, PILOT["panels"][0]["title"], "nats per source (lower is better) · matched synthetic worlds")
    ax = fig.add_axes([0.205, 0.235, 0.465, 0.555])
    colors = [MUTED, TEAL, TEAL, BLUE]
    markers = ["o", "s", "^", "D"]
    y = list(range(len(labels)))[::-1]
    for yi, lab, val, c, m in zip(y, labels, values, colors, markers):
        ax.hlines(yi, 0, val, color=c, lw=2.4, alpha=0.75, zorder=2)
        ax.scatter([val], [yi], s=95, color=c, marker=m, zorder=3, edgecolor=WHITE, linewidth=1.1)
        ax.text(val + max(values) * 0.035, yi, fmt(val), va="center", ha="left", fontsize=11.5, color=INK, family="DejaVu Sans Mono")
    ax.set_yticks(y, labels, fontsize=11.5)
    ax.set_xlim(0, max(values) * 1.32)
    ax.set_ylim(-0.65, len(labels) - 0.35)
    ax.set_xlabel("nats per source (lower is better)", fontsize=10.5)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.tick_params(axis="x", labelsize=9.5)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_title(f"10 matched worlds · fast n={fast}, slow n={slow} terminal decisions", fontsize=10.5, loc="left", color=MUTED, pad=10)

    inset = fig.add_axes([0.705, 0.32, 0.255, 0.40])
    ys = [1, 0]
    for yi, (lab, mean, se) in zip(ys, contrasts):
        inset.errorbar([mean], [yi], xerr=[1.96 * se], fmt="o", color=ORANGE if yi == 1 else TEAL, capsize=4, lw=2.0, ms=7)
        inset.text(mean, yi + 0.28, f"{fmt(mean)} ± {fmt(1.96 * se)}", ha="center", va="bottom", fontsize=8.6, color=INK)
    inset.axvline(0, color=MUTED, lw=1)
    inset.set_yticks(ys, [c[0] for c in contrasts], fontsize=8.8)
    inset.set_xlim(-0.25, 0.15)
    inset.set_ylim(-0.55, 1.65)
    inset.set_xlabel("ordinary log-loss contrast, 1.96 world SE\n(negative favors Deadline)", fontsize=8.0)
    inset.tick_params(axis="both", labelsize=8.2, length=0)
    inset.grid(axis="x", color=GRID, lw=0.7)
    inset.set_axisbelow(True)
    inset.set_title("Paired contrasts vs Deadline", fontsize=9.4, loc="left", color=INK, weight="bold")
    interpretation_block(
        fig,
        SPEC["interpretation"][0],
        f"Evidence: evidence/pilot.json · 10 worlds × 3 sources · balanced class loss",
    )
    save_rgb(fig, FIG / "panel-1.png")
    return values, labels, fast, slow, contrasts


def plate_two():
    values = PILOT["panels"][1]["values"]
    labels = PILOT["panels"][1]["labels"]
    means = PILOT["pilot"]["means"]
    keys = ("first-visible", "uncertainty", "information-rate", "deadline")
    fast_total = means["deadline"]["class_totals"]["fast"]["count"]
    slow_states = {
        (means[k]["class_totals"]["slow"]["correct"], means[k]["class_totals"]["slow"]["count"])
        for k in keys
    }
    assert len(slow_states) == 1
    slow_correct, slow_total = next(iter(slow_states))
    counts = [means[k]["class_totals"]["fast"]["correct"] for k in keys]
    fig = canvas(2000, 1240)
    plate_header(fig, 2, PILOT["panels"][1]["title"], f"fraction of fast sources recovered · denominator n={fast_total} fast-source decisions")
    ax = fig.add_axes([0.04, 0.225, 0.92, 0.585])
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.7, len(labels) - 0.15)
    ax.axis("off")
    rows_y = [len(labels) - 1 - i for i in range(len(labels))]
    for yi, lab, val, correct in zip(rows_y, labels, values, counts):
        ax.text(0.015, yi, lab, fontsize=12, va="center", ha="left", color=INK)
        for j in range(fast_total):
            x = 0.25 + j * 0.042
            filled = j < correct
            ax.scatter([x], [yi], s=210, marker="o", facecolor=BLUE if filled else WHITE, edgecolor=BLUE if filled else MUTED, linewidth=1.5, zorder=3)
        ax.text(0.25 + fast_total * 0.042 + 0.02, yi, f"{correct} of {fast_total}  ({fmt(val, 4)})", fontsize=11.5, va="center", ha="left", family="DejaVu Sans Mono", color=INK)
    legend_y = (len(labels) - 0.302, len(labels) - 0.56)
    ax.scatter([0.79], [legend_y[0]], s=90, marker="o", facecolor=BLUE, edgecolor=BLUE, zorder=3)
    ax.text(0.815, legend_y[0], "correct class", fontsize=9.2, va="center", color=MUTED)
    ax.scatter([0.79], [legend_y[1]], s=90, marker="o", facecolor=WHITE, edgecolor=MUTED, linewidth=1.5, zorder=3)
    ax.text(0.815, legend_y[1], "incorrect class", fontsize=9.2, va="center", color=MUTED)
    ax.text(0.015, -0.42, f"Slow class: {slow_correct} of {slow_total} correct for every policy. Equal class weights give fast and slow sources equal influence.", fontsize=9.6, color=MUTED)
    interpretation_block(
        fig,
        SPEC["interpretation"][1],
        "Evidence: evidence/pilot.json · 10 matched worlds · same fast sources for every policy",
    )
    save_rgb(fig, FIG / "panel-2.png")
    return values, labels, counts, fast_total


def plate_three():
    values = PILOT["panels"][2]["values"]
    labels = PILOT["panels"][2]["labels"]
    keys = ("first-visible", "uncertainty", "information-rate", "deadline")
    counts = []
    for key in keys:
        worlds = PILOT["pilot"]["worlds"][key]
        per_world = [len(w["unvisited"]) for w in worlds]
        counts.append(sum(per_world))
        assert abs(sum(per_world) / len(per_world) - PILOT["pilot"]["means"][key]["mean_unvisited"]) < 1e-12
    total = len(PILOT["pilot"]["seeds"]) * PILOT["fixture"]["source_count"]
    fig = canvas(2000, 1360)
    plate_header(fig, 3, PILOT["panels"][2]["title"], "mean sources never attempted per world · 3 sources × 10 worlds = 30 evaluations per policy")
    ax = fig.add_axes([0.04, 0.205, 0.92, 0.615])
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, len(labels) - 0.25)
    ax.axis("off")
    for row, (yi, lab, val, count) in enumerate(zip([len(labels) - 1 - i for i in range(len(labels))], labels, values, counts)):
        ax.text(0.012, yi, lab, fontsize=12, va="center", ha="left", color=INK)
        for j in range(total):
            col = j // PILOT["fixture"]["source_count"]
            src = j % PILOT["fixture"]["source_count"]
            x = 0.21 + col * 0.035 + src * 0.0105
            y0 = yi - 0.20 + 0.0
            filled = j < count
            ax.add_patch(
                Rectangle(
                    (x, y0),
                    0.0085,
                    0.14,
                    facecolor=BLUE if filled else WHITE,
                    edgecolor=BLUE if filled else MUTED,
                    linewidth=0.7,
                    zorder=2,
                )
            )
        ax.text(0.60, yi, f"{count} of {total}   mean {fmt(val, 3)} / world", fontsize=11.5, va="center", ha="left", family="DejaVu Sans Mono", color=INK)
    ax.text(0.012, -0.32, "Filled tiles: source visibility closed before any exposure was attempted. Open tiles: an exposure was attempted (a missing result still counts as an attempt).", fontsize=9.5, color=MUTED)
    interpretation_block(
        fig,
        SPEC["interpretation"][2],
        "Evidence: evidence/pilot.json · world-level unvisited source lists · n=10 worlds",
    )
    save_rgb(fig, FIG / "panel-3.png")
    return values, labels, counts, total


def plate_four():
    values = PILOT["panels"][3]["values"]
    labels = PILOT["panels"][3]["labels"]
    keys = ("first-visible", "uncertainty", "information-rate", "deadline")
    ranges = []
    for key in keys:
        mins = [w["spent_minutes"] for w in PILOT["pilot"]["worlds"][key]]
        ranges.append((min(mins), max(mins)))
    cap = PILOT["fixture"]["budget_minutes"]
    fig = canvas(2000, 1240)
    plate_header(fig, 4, PILOT["panels"][3]["title"], f"mean minutes per world across 10 matched worlds · budget ceiling {cap} minutes")
    ax = fig.add_axes([0.205, 0.245, 0.70, 0.54])
    y = list(range(len(labels)))[::-1]
    colors = [MUTED, TEAL, TEAL, BLUE]
    markers = ["o", "s", "^", "D"]
    for yi, lab, val, (lo, hi), c, m in zip(y, labels, values, ranges, colors, markers):
        ax.hlines(yi, lo, hi, color=c, lw=7, alpha=0.35, zorder=2)
        ax.scatter([val], [yi], s=120, color=c, marker=m, zorder=3, edgecolor=WHITE, linewidth=1.0)
        ax.text(lo - 0.35, yi, f"{fmt(val, 4)} · range {fmt(lo, 3)}\u2013{fmt(hi, 3)}", fontsize=10.8, va="center", ha="right", color=INK, family="DejaVu Sans Mono")
    ax.axvline(cap, color=ORANGE, lw=1.8, ls="--", zorder=1)
    ax.text(cap - 0.12, len(labels) - 0.55, f"cap {cap} min", color=ORANGE, fontsize=9.8, ha="right", va="bottom")
    ax.set_yticks(y, labels, fontsize=11.5)
    ax.set_xlim(0, 17.2)
    ax.set_ylim(-0.65, len(labels) - 0.35)
    ax.set_xlabel("minutes per world", fontsize=10.5)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.tick_params(axis="x", labelsize=9.5)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    interpretation_block(
        fig,
        SPEC["interpretation"][3],
        "Evidence: evidence/pilot.json · per-world spent_minutes · n=10 worlds",
    )
    save_rgb(fig, FIG / "panel-4.png")
    return values, labels, ranges, cap


# --------------------------------------------------------- in-text evidence figures


def panel_five():
    values_panel = ROBUST["panel"]["values"]
    all_worlds = ROBUST["outputs"]["all_worlds"]["balanced_loss_difference"]
    omissions = ROBUST["outputs"]["omissions"]
    extremes = ROBUST["outputs"]["balanced_loss_extremes"]
    seeds = sorted(int(k) for k in omissions)
    vals = [omissions[str(s)]["balanced_loss_difference"] for s in seeds]
    assert abs(vals[seeds.index(1)] - values_panel[1]) < 5e-4
    assert abs(vals[seeds.index(7)] - values_panel[2]) < 5e-4
    assert abs(all_worlds - values_panel[0]) < 5e-4
    fig = canvas(2000, 1100)
    fig.text(0.05, 0.93, "World influence on the Deadline\u2212Uncertainty gap", fontsize=20, weight="bold", color=INK)
    fig.text(0.05, 0.885, "Balanced log-loss difference, Deadline \u2212 Uncertainty (nats per source; positive means Deadline is worse)", fontsize=11, color=BLUE)
    ax = fig.add_axes([0.115, 0.235, 0.80, 0.59])
    ax.axvline(0, color=MUTED, lw=1.1)
    ax.hlines(seeds, 0, vals, color=BLUE, lw=1.6, alpha=0.45, zorder=2)
    for s, v in zip(seeds, vals):
        color = ORANGE if s == extremes["maximum_seed"] else TEAL if s == extremes["minimum_seed"] else MUTED
        marker = "D" if s == extremes["maximum_seed"] else "o"
        size = 100 if s == extremes["maximum_seed"] else 55
        ax.scatter([v], [s], color=color, marker=marker, s=size, zorder=3, edgecolor=WHITE, linewidth=0.8)
        ax.text(0.085, s, fmt_signed(v, 4), va="center", ha="left", fontsize=9.3, color=color if s in (1, 7) else INK, family="DejaVu Sans Mono")
    ax.axvline(all_worlds, color=INK, lw=1.4, ls=":")
    ax.text(-0.185, -0.55, f"all 10 worlds: {fmt_signed(all_worlds, 4)}", ha="left", va="center", fontsize=9.6, color=INK)
    ax.set_yticks(seeds, [str(s) for s in seeds], fontsize=9.5)
    ax.set_ylim(9.8, -0.9)
    ax.set_xlim(-0.19, 0.145)
    ax.set_xlabel("balanced log-loss difference (nats/source)", fontsize=10)
    ax.set_ylabel("omitted world seed", fontsize=10)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    fig.text(0.05, 0.155, f"Omit world {extremes['maximum_seed']}: {fmt_signed(vals[seeds.index(extremes['maximum_seed'])], 4)} (sign reversal)   ·   Omit world {extremes['minimum_seed']}: {fmt_signed(vals[seeds.index(extremes['minimum_seed'])], 4)} (largest favorable contrast)", fontsize=9.8, color=INK)
    footer(fig, "Synthetic pilot · 10 matched worlds · 3 sources/world · evidence/robustness.json")
    save_rgb(fig, FIG / "panel-5.png")
    caption = (
        "Balanced log-loss difference (Deadline minus Uncertainty) across all 10 matched pilot worlds and after omitting each world. "
        f"The full-pilot difference is {fmt_signed(all_worlds, 4)} nats per source; omitting world {extremes['maximum_seed']} gives {fmt_signed(vals[seeds.index(extremes['maximum_seed'])], 4)} "
        f"(sign reversal) and omitting world {extremes['minimum_seed']} gives {fmt_signed(vals[seeds.index(extremes['minimum_seed'])], 4)}. Positive values mean Deadline is worse; "
        "this is an influence diagnostic within the synthetic pilot, not sampling uncertainty."
    )
    alt = (
        f"Dot plot of balanced log-loss difference (Deadline minus Uncertainty, nats per source) for omitted world seeds 0 to 9 and all 10 worlds ({fmt_signed(all_worlds, 4)}). "
        f"Omitting world {extremes['minimum_seed']} gives {fmt_signed(vals[seeds.index(extremes['minimum_seed'])], 4)}; omitting world {extremes['maximum_seed']} gives {fmt_signed(vals[seeds.index(extremes['maximum_seed'])], 4)}, the only reversal above zero."
    )
    return values_panel, caption, alt


def panel_six():
    values = EXTENSION["plot"]["values"]
    labels = EXTENSION["plot"]["labels"]
    fig = canvas(2000, 1120)
    fig.text(0.05, 0.925, EXTENSION["plot"]["title"], fontsize=20, weight="bold", color=INK)
    fig.text(0.05, 0.875, "Fully contingent minus rolling-plan expected class information (expected nats; positive favors contingent scheduling)", fontsize=11, color=BLUE)
    ax = fig.add_axes([0.11, 0.235, 0.81, 0.585])
    xs = list(range(len(labels)))
    ax.axhline(0, color=MUTED, lw=1.0)
    ax.plot(xs, values, color=BLUE, lw=2.0, zorder=2)
    markers = ["o", "s", "^", "D"]
    for x, y, lab in zip(xs, values, labels):
        ax.scatter([x], [y], s=85, marker=markers[x], color=BLUE if y > 0 else MUTED, zorder=3, edgecolor=WHITE, linewidth=1.0)
        ax.annotate(
            fmt(y, 4),
            (x, y),
            textcoords="offset points",
            xytext=(-10 if x == len(xs) - 1 else 8, 12 if x < len(xs) - 1 else -18),
            fontsize=10.5,
            family="DejaVu Sans Mono",
            color=INK,
        )
    ax.set_xticks(xs, labels, fontsize=11)
    ax.set_xlim(-0.35, len(xs) - 0.55)
    ax.set_ylim(-0.003, max(values) * 1.28)
    ax.set_xlabel("flash last scored window (extended deadline)", fontsize=10.5)
    ax.set_ylabel("expected nats (contingent \u2212 rolling)", fontsize=10.5)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9.8)
    fig.text(0.05, 0.155, "All sources equal weight · ceiling 15 exposure minutes · equal-weight 15-minute rows of the 16 enumerated deadline/budget/weight conditions", fontsize=9.6, color=INK)
    footer(fig, "Earlier fixed-template extension · 16 enumerated conditions; equal-weight 15-minute rows shown · evidence/extension.json")
    save_rgb(fig, FIG / "panel-6.png")
    caption = (
        "Fully contingent minus rolling-plan expected class information across four flash-deadline windows. "
        "All sources have equal weight and the ceiling is 15 exposure minutes; positive values favor contingent scheduling. "
        "Values are zero for windows 0 and 1 and appear at windows 2 and 3."
    )
    alt = "Expected class-information difference (contingent minus rolling, expected nats) by flash deadline window: " + ", ".join(f"{lab} {fmt(v, 5)}" for lab, v in zip(labels, values)) + "."
    return values, caption, alt


def panel_seven():
    data = GENERATIVE["phases"]["heldout"]
    scores = data["scores"]
    order = ["rolling", "contingent", "fixed", "myopic"]
    values = [scores[k]["mean"] for k in order]
    ses = [scores[k]["se"] for k in order]
    contrast = data["contrast"]
    fig = canvas(2000, 1180)
    fig.text(0.05, 0.93, "Held-out decision loss per pair of sources", fontsize=20, weight="bold", color=INK)
    fig.text(0.05, 0.882, "Mean decision loss per pair of sources across 128 held-out worlds (lower is better); first two rows are the paired comparison", fontsize=11, color=BLUE)
    ax = fig.add_axes([0.155, 0.24, 0.50, 0.58])
    ys = list(range(len(order)))[::-1]
    colors = [MUTED, BLUE, TEAL, ORANGE]
    markers = ["s", "o", "^", "D"]
    for yi, key, val, se, c, m in zip(ys, order, values, ses, colors, markers):
        ax.errorbar([val], [yi], xerr=[1.96 * se], fmt=m, color=c, ecolor=c, capsize=4, lw=2.0, ms=8, zorder=3)
        ax.text(1.025, yi, f"{fmt(val, 5)} ± {fmt(1.96 * se, 3)}", va="center", ha="left", fontsize=10.2, color=INK, family="DejaVu Sans Mono", transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_yticks(ys, [k for k in order], fontsize=11.5)
    ax.set_xlim(0.395, 0.575)
    ax.set_ylim(-0.65, len(order) - 0.35)
    ax.set_xlabel("decision loss per pair of sources (lower is better)", fontsize=10.5)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.tick_params(axis="x", labelsize=9.6)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    fig.text(0.05, 0.155, f"Paired contingent \u2212 rolling: {fmt_pm(contrast['mean'], contrast['se'], 4)} \u00b7 {contrast['ties']} of {data['n']} worlds tied \u00b7 favorable {contrast['favorable']}, adverse {contrast['adverse']}", fontsize=10.0, color=INK)
    fig.text(0.05, 0.112, "Whiskers show 1.96 world standard errors of each policy mean; the paired contrast uses within-world differences and is exactly tied.", fontsize=9.2, color=MUTED)
    footer(fig, "Earlier generative queue study · evidence/generative.json · n=128 held-out worlds")
    save_rgb(fig, FIG / "panel-7.png")
    caption = (
        "Mean decision loss per pair of sources across 128 held-out worlds in the earlier generative queue study (lower is better). "
        f"Rolling and contingent are the paired comparison (paired difference {fmt(contrast['mean'], 4)}, SE {fmt(contrast['se'], 4)}; "
        f"{contrast['ties']}/{data['n']} ties). Whiskers extend 1.96 world standard errors of each policy mean."
    )
    alt = "Decision loss per pair of sources across 128 held-out worlds: " + ", ".join(f"{k} {fmt(v, 5)}" for k, v in zip(order, values)) + f"; paired difference {fmt(contrast['mean'], 4)} (SE {fmt(contrast['se'], 4)}), {contrast['ties']} ties."
    return values, caption, alt


def paired_plot():
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = Figure(figsize=(12.5, 8.8), dpi=DPI, facecolor=WHITE)
    FigureCanvasAgg(fig)
    axes = fig.subplots(2, 1)
    fig.subplots_adjust(left=0.255, right=0.79, top=0.835, bottom=0.10, hspace=0.66)
    panel_meta = []
    for i, (key, ax) in enumerate(zip(("primary", "second"), axes)):
        spec = DESIGN[key]
        data = json.loads((ROOT / "evidence" / (key + ".json")).read_bytes())
        summaries = [data["phases"][n]["summary"] for n in ("mechanism", "stress")]
        direction = 1 if spec["direction"] == "max" else -1
        original = [direction * s["delta"] for s in summaries]
        original_se = [s["se"] for s in summaries]
        replication = json.loads((ROOT / "evidence" / f"validation-{key}.json").read_bytes())
        held = [replication["phases"][n]["summary"]["gain"] for n in ("mechanism", "stress")]
        rows = [
            ("Mechanism · original 128", original[0], original_se[0], "s", MUTED),
            ("Mechanism · validation 512", held[0][0], held[0][1], "o", TEAL),
            ("Stress · original 128", original[1], original_se[1], "s", MUTED),
            ("Stress · validation 512", held[1][0], held[1][1], "o", ORANGE),
        ]
        bound = max(abs(v) + 2 * se for _, v, se, _, _ in rows) or 1
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_xlim(-1.12 * bound, 1.12 * bound)
        ax.set_ylim(3.65, -0.65)
        ax.set_yticks(range(4), [r[0] for r in rows], fontsize=9.4)
        ax.tick_params(axis="both", length=0, labelsize=9.2, labelcolor=INK, pad=5)
        ax.ticklabel_format(style="plain", axis="x", useOffset=False)
        ax.locator_params(axis="x", nbins=5)
        unit = "loss per queue (lower is better)" if key == "primary" else "squared prevalence error per field (lower is better)"
        title = ("A   Study I · scheduling loss per queue" if i == 0 else "B   Study II · squared prevalence error per field") + " · lower is better"
        ax.set_title(title, loc="left", fontsize=11.0, color=INK, fontweight="bold", pad=10)
        for j, (_, v, se, marker, color) in enumerate(rows):
            ax.errorbar(v, j, xerr=1.96 * se if se else 0, color=color, fmt=marker, capsize=4, lw=1.9, ms=6)
            ax.text(
                1.04,
                j,
                "0 (SE 0)" if v == 0 and se == 0 else f"{fmt_signed(v, 3)} (SE {fmt(se, 2)})",
                color=color,
                va="center",
                ha="left",
                fontsize=9.0,
                transform=ax.get_yaxis_transform(),
                clip_on=False,
                family="DejaVu Sans Mono",
            )
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=0.5, color=GRID)
        panel_meta.append((key, rows))
    fig.text(0.04, 0.965, "Paired policy contrasts: original held-out and independent validation samples", fontsize=15.5, weight="bold", color=INK)
    fig.text(0.04, 0.932, "Point = oriented mean paired contrast; whiskers = 1.96 paired standard errors; positive values favor the proposed rule. Panels use different units.", fontsize=9.8, color=MUTED)
    fig.text(0.04, 0.025, "Squares mark original 128-pair held-out samples; circles mark independent-validation 512-pair samples. Mechanism and stress reuse labels within each sample.", fontsize=8.6, color=MUTED)
    path = FIG / "paired.png"
    fig.savefig(path, dpi=DPI, facecolor=WHITE)
    with Image.open(path) as im:
        im.convert("RGB").save(path)
    parts = []
    for key, rows in panel_meta:
        label = "Study I" if key == "primary" else "Study II"
        parts.append(
            label
            + ": "
            + "; ".join(
                f"{name} {fmt_signed(v, 3)} (SE {fmt(se, 2)})" if not (v == 0 and se == 0) else f"{name} 0 (SE 0)"
                for name, v, se, _, _ in rows
            )
        )
    caption = (
        "Paired policy contrasts in the original 128-pair (" + "squares" + ") and independent-validation 512-pair (" + "circles" + ") samples under mechanism and stress settings. "
        "Whiskers extend 1.96 paired standard errors either side of each oriented mean. Positive values favor the proposed rule; panels use different units and scales."
    )
    alt = "Oriented paired contrasts (positive favors proposal) with 1.96 paired SE. " + ". ".join(parts) + "."
    return caption, alt


def protocol_figure():
    d1 = DESIGN["primary"]
    d2 = DESIGN["second"]
    p1 = d1["parameters"]
    s1 = d1["settings"]["stress"]
    p2 = d2["parameters"]
    s2 = d2["settings"]["stress"]
    fig = canvas(2000, 1120)
    fig.text(0.04, 0.945, "Design of the two paired synthetic studies", fontsize=20, weight="bold", color=INK)
    fig.text(0.04, 0.902, "Each study holds the information boundary fixed and compares one proposed policy with one comparator on matched worlds", fontsize=11, color=BLUE)
    # Study I panel
    ax1 = bare_axes(fig, [0.035, 0.165, 0.445, 0.69])
    ax1.text(0.0, 0.97, "STUDY I  \u00b7  SCHEDULING WITH DELAYED PHOTOMETRY", fontsize=10.6, weight="bold", color=BLUE, va="top")
    ax1.text(0.0, 0.89, "rolling (comparator) vs contingent (proposal) \u00b7 loss per queue, lower is better", fontsize=8.6, color=MUTED, va="top")
    ys = 0.57
    for t in range(4):
        x = 0.05 + t * 0.16
        box(ax1, x, ys, 0.135, 0.125, fill=WHITE, edge=BLUE, lw=1.3)
        ax1.text(x + 0.0675, ys + 0.0625, f"window {t}", ha="center", va="center", fontsize=8.2, color=INK)
        if t < 3:
            arrow(ax1, x + 0.135, ys + 0.0625, x + 0.16, ys + 0.0625, color=MUTED, lw=1.1)
    ax1.plot([0.367, 0.367], [ys - 0.03, ys + 0.16], color=ORANGE, lw=1.5, ls="--")
    ax1.text(0.367, ys + 0.18, "early deadline\nstress 2  \u00b7  mech 3", ha="center", va="bottom", fontsize=7.0, color=ORANGE, linespacing=1.3)
    ax1.plot([0.755, 0.755], [ys - 0.03, ys + 0.16], color=BLUE, lw=1.5, ls="--")
    ax1.text(0.755, ys + 0.18, "late deadline 4", ha="center", va="bottom", fontsize=7.0, color=BLUE)
    ax1.text(0.05, ys - 0.085, f"release delay {p1['release_delay']} (mechanism) / {s1['release_delay']} (stress); records released before next decision", fontsize=7.6, color=INK)
    ax1.text(0.0, 0.405, (
        f"Weather Markov chain: clear {p1['clear_rate']:.2f} (stress {s1['clear_rate']:.2f}); "
        f"persistence {p1['weather_persistence']:.2f} (stress {s1['weather_persistence']:.2f})"
    ), fontsize=8.2, color=INK)
    ax1.text(0.0, 0.34, (
        f"Symmetric binary reading: accuracy {p1['accuracy']:.2f}; decay {p1['early_decay']:.2f}/{p1['late_decay']:.2f} "
        f"(stress {s1['early_decay']:.2f}/{s1['late_decay']:.2f})"
    ), fontsize=8.2, color=INK)
    ax1.text(0.0, 0.275, (
        f"Actions: cap {p1['capacity']} exposures; fee {p1['exposure_cost']:.3f}; abstention {p1['abstention']:.2f}; "
        "one telescope, two sources"
    ), fontsize=8.2, color=INK)
    box(ax1, 0.0, 0.065, 0.97, 0.15, fill=WHITE, edge=RULE, lw=1.0)
    ax1.text(0.025, 0.155, "Information boundary: released photometry and public weather only; infeasible releases are dropped.", fontsize=7.8, color=INK)
    ax1.text(0.025, 0.098, "Primary outcome: classification, abstention and exposure loss per queue.", fontsize=7.6, color=MUTED)
    # Study II panel
    ax2 = bare_axes(fig, [0.515, 0.165, 0.45, 0.69])
    ax2.text(0.0, 0.97, "STUDY II  \u00b7  PREVALENCE UNDER SPECTROSCOPIC SELECTION", fontsize=10.6, weight="bold", color=BLUE, va="top")
    ax2.text(0.0, 0.89, "spectroscopic_fraction vs weighted_fraction \u00b7 squared prevalence error per field", fontsize=8.6, color=MUTED, va="top")
    box(ax2, 0.02, 0.67, 0.42, 0.13, fill=WHITE, edge=BLUE, lw=1.2)
    ax2.text(0.04, 0.755, f"Field population: {p2['population']} objects", fontsize=8.8, weight="bold", color=INK)
    ax2.text(0.04, 0.70, f"Generating rapid prevalence \u03b8 = {p2['prevalence']:.2f}", fontsize=8.2, color=INK)
    box(ax2, 0.53, 0.64, 0.45, 0.17, fill=WHITE, edge=BLUE, lw=1.2)
    ax2.text(0.55, 0.775, "Calibrated inclusion \u03c0(k,b)", fontsize=8.8, weight="bold", color=INK)
    ax2.text(0.55, 0.722, f"bright {p2['bright_follow']:.2f}; faint {p2['faint_follow']:.2f} \u2192 {s2['faint_follow']:.2f}", fontsize=8.0, color=INK)
    ax2.text(0.55, 0.678, f"rapid efficiency {p2['rapid_efficiency']:.2f} \u2192 {s2['rapid_efficiency']:.2f}", fontsize=8.0, color=INK)
    arrow(ax2, 0.445, 0.735, 0.52, 0.735, color=MUTED, lw=1.2)
    ax2.text(0.02, 0.585, "Class \u00d7 brightness strata", fontsize=8.0, weight="bold", color=INK)
    for i, (cls, frac) in enumerate((("rapid", p2["rapid_bright"]), ("slow", p2["slow_bright"]))):
        y = 0.43 - i * 0.115
        box(ax2, 0.02, y, 0.20, 0.08, fill=WHITE, edge=RULE, lw=1.0)
        ax2.text(0.12, y + 0.04, f"{cls} class", ha="center", va="center", fontsize=7.8, color=INK)
        box(ax2, 0.25, y, 0.22, 0.08, fill=WHITE, edge=RULE, lw=1.0)
        ax2.text(0.36, y + 0.04, f"bright prob. {frac:.2f}", ha="center", va="center", fontsize=7.6, color=INK)
    ax2.text(0.50, 0.605, "released spectra: counts N(k,b)", fontsize=7.8, color=INK)
    arrow(ax2, 0.48, 0.47, 0.50, 0.47, color=MUTED, lw=1.1)
    box(ax2, 0.50, 0.10, 0.48, 0.42, fill=WHITE, edge=RULE, lw=1.0)
    ax2.text(0.52, 0.47, "Raw:  \u03a3_b N(1,b) / \u03a3_kb N(k,b)", fontsize=7.4, color=INK)
    ax2.text(0.52, 0.405, "Weighted:  [\u03a3_b N(1,b)/\u03c0(1,b)] /", fontsize=7.4, color=INK)
    ax2.text(0.57, 0.36, "[\u03a3_kb N(k,b)/\u03c0(k,b)]", fontsize=7.4, color=INK)
    ax2.text(0.52, 0.28, "Fallback 0.5 when no spectra are released", fontsize=7.2, color=MUTED)
    ax2.text(0.52, 0.21, "Primary: squared error to \u03b8", fontsize=7.2, color=MUTED)
    ax2.text(0.52, 0.155, "Recovery: |estimate \u2212 realized field fraction|", fontsize=7.2, color=MUTED)
    box(ax2, 0.0, 0.015, 0.97, 0.06, fill=WHITE, edge=RULE, lw=1.0)
    ax2.text(0.015, 0.045, "Paired fields: one label per world across mechanism, stress and restored settings (n=512 labels/study).", fontsize=6.5, color=INK)
    fig.text(0.04, 0.105, "Both studies report paired world-level differences with standard errors; the registered primary estimate is the stress mean paired gain.", fontsize=8.6, color=INK)
    footer(fig, "Synthetic shared worlds \u00b7 64 development / 128 earlier held-out / 512 validation / 512 prospective labels per study")
    save_rgb(fig, FIG / "protocol.png")
    caption = (
        "Design of the two paired synthetic studies. Left: four-window scheduling queue with two source deadlines, Markov weather, delayed photometry release, "
        f"exposure cap {p1['capacity']}, fee {p1['exposure_cost']:.3f} and abstention loss {p1['abstention']:.2f}; mechanism and stress values come from the design record. "
        "Right: two-class, two-brightness survey field with calibrated inclusion probabilities and competing raw-fraction and inverse-inclusion estimators. "
        "Both studies pair policies on the same world and reuse one label across settings."
    )
    alt = (
        "Two-panel design schematic. Study I: four observing windows with release delay "
        f"{p1['release_delay']} mechanism / {s1['release_delay']} stress, early deadline {p1['early_deadline']} / {s1['early_deadline']}, late deadline 4, "
        f"weather clear {p1['clear_rate']:.2f} / {s1['clear_rate']:.2f}, persistence {p1['weather_persistence']:.2f} / {s1['weather_persistence']:.2f}, "
        f"capacity {p1['capacity']}, fee {p1['exposure_cost']:.3f}, abstention {p1['abstention']:.2f}. "
        f"Study II: field of {p2['population']} objects, generating rapid prevalence {p2['prevalence']:.2f}, bright follow {p2['bright_follow']:.2f}, "
        f"faint follow {p2['faint_follow']:.2f} / {s2['faint_follow']:.2f}, rapid efficiency {p2['rapid_efficiency']:.2f} / {s2['rapid_efficiency']:.2f}; "
        "raw spectroscopic fraction compared with inverse-inclusion weighted fraction, fallback 0.5."
    )
    return caption, alt


def sensitivity_figure():
    sec = EXPLORE["second"]
    pri = EXPLORE["primary"]
    levels = sec["levels"]
    contexts = sec["contexts"]
    grid = {}
    for cell in sec["cells"]:
        grid[(cell["value"], cell["context"])] = cell
    values = [[grid[(lvl, ctx)]["gain"][0] for ctx in contexts] for lvl in levels]
    ses = [[grid[(lvl, ctx)]["gain"][1] for ctx in contexts] for lvl in levels]
    fig = canvas(2040, 1180)
    fig.text(0.04, 0.945, "Exploratory two-factor sensitivity (post hoc, 512 matched labels per cell)", fontsize=18.5, weight="bold", color=INK)
    fig.text(0.04, 0.902, "Positive gain favors the proposed policy; cells show paired mean gain (paired SE). Grids are descriptive and uncorrected for multiple comparisons.", fontsize=9.8, color=BLUE)
    ax = fig.add_axes([0.095, 0.32, 0.39, 0.51])
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("editionblues", ["#f7fafe", "#c5dff0", "#6e9fd6", BLUE])
    im = ax.imshow(values, aspect="auto", cmap=cmap, origin="lower")
    peak_max = max(max(row) for row in values)
    for i, lvl in enumerate(levels):
        for j, ctx in enumerate(contexts):
            v, se = values[i][j], ses[i][j]
            color = WHITE if v > 0.70 * peak_max else INK
            ax.text(j, i, f"{fmt(v, 4)}\n({fmt(se, 3)})", ha="center", va="center", fontsize=8.4, color=color, family="DejaVu Sans Mono")
            if cell_is_peak(sec, lvl, ctx):
                ax.add_patch(Rectangle((j - 0.48, i - 0.48), 0.96, 0.96, fill=False, edgecolor=ORANGE, linewidth=2.0))
    ax.set_xticks(range(len(contexts)), [f"{c:.2g}" for c in contexts], fontsize=9.2)
    ax.set_yticks(range(len(levels)), [f"{v:g}" for v in levels], fontsize=9.2)
    ax.set_xlabel(f"{sec['nuisance'].replace('_', ' ')} (alternative context)", fontsize=9.2, labelpad=5)
    ax.set_ylabel(f"{sec['factor'].replace('_', ' ')} (grid level)", fontsize=9.2, labelpad=5)
    ax.set_title("Study II \u00b7 paired gain in squared error avoided per field", fontsize=10.2, loc="left", weight="bold", color=INK, pad=8)
    cb = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
    cb.ax.tick_params(labelsize=7.8)
    cb.set_label("paired gain", fontsize=8.2)

    ax2 = fig.add_axes([0.625, 0.32, 0.31, 0.51])
    ax2.set_xlim(0, 2)
    ax2.set_ylim(0, 2)
    ax2.invert_yaxis()
    ax2.set_xticks([0.5, 1.5], [f"capacity {c}" for c in pri["contexts"]], fontsize=8.8)
    ax2.set_yticks([0.5, 1.5], [f"delay {v}" for v in pri["levels"]], fontsize=8.8)
    ax2.set_xlabel(pri["nuisance"].replace("_", " "), fontsize=8.8, labelpad=4)
    ax2.set_ylabel(pri["factor"].replace("_", " "), fontsize=8.8, labelpad=4)
    for i, lvl in enumerate(pri["levels"]):
        for j, ctx in enumerate(pri["contexts"]):
            cell = next(c for c in pri["cells"] if c["value"] == lvl and c["context"] == ctx)
            ax2.add_patch(Rectangle((j + 0.03, i + 0.03), 0.94, 0.94, facecolor=WHITE, edgecolor=RULE, linewidth=0.9))
            ax2.text(j + 0.5, i + 0.38, fmt_pm(cell["gain"][0], cell["gain"][1], 3), ha="center", va="center", fontsize=9.2, color=INK, family="DejaVu Sans Mono")
            ax2.text(j + 0.5, i + 0.68, f"{cell['decisive']} decisive", ha="center", va="center", fontsize=7.8, color=MUTED)
    ax2.set_title("Study I \u00b7 paired gain in loss per queue", fontsize=10.2, loc="left", weight="bold", color=INK, pad=8)
    changed = next(c for c in pri["cells"] if c["value"] == 1 and c["context"] == 2)
    changed_counts = changed["within_context"]["changed"]
    fig.text(0.625, 0.232, (
        f"Exact finite enumeration: {changed['finite_support']['paths']} paths per cell, distinct policy probability {fmt(changed['finite_support']['distinct'], 3)}."
    ), fontsize=7.8, color=INK)
    fig.text(0.625, 0.198, (
        f"At capacity 2, delay 2\u21921 changes {changed_counts['observation']} observation records and"
    ), fontsize=7.8, color=INK)
    fig.text(0.625, 0.166, (
        f"{changed_counts['output']} outputs and {changed_counts['score']} scores, but {changed_counts['gain']} gains."
    ), fontsize=7.8, color=INK)
    fig.text(0.04, 0.115, (
        f"Study II endpoints: faint_follow {sec['levels'][0]:g}\u2192{sec['levels'][-1]:g} changes gain by {fmt(sec['interaction'][0], 4)} (SE {fmt(sec['interaction'][1], 4)}); "
        f"rapid_efficiency {sec['contexts'][0]:g} vs {sec['contexts'][1]:g} shifts both columns. Outlines mark sampled maxima."
    ), fontsize=8.4, color=INK)
    footer(fig, "Exploratory sensitivity \u00b7 exploratory/second.json, exploratory/primary.json \u00b7 no new replication")
    peaks = [f"{lvl:g}" for lvl in levels if any(cell_is_peak(sec, lvl, ctx) for ctx in contexts)]
    caption = (
        "Exploratory two-factor sensitivity grids over 512 matched labels. Left: Study II paired gain in squared prevalence error avoided across "
        f"faint-follow levels {', '.join(f'{v:g}' for v in levels)} and rapid-efficiency settings {', '.join(f'{v:g}' for v in contexts)}; cells show gain (paired SE) "
        f"with sampled peaks outlined (faint follow {', '.join(peaks)}). Right: Study I release-delay by capacity grid; all cells tie at 0 (SE 0) and exact enumeration "
        f"over {changed['finite_support']['paths']} paths gives zero probability of distinct policy records. Positive gain favors the proposal; grids are post hoc."
    )
    alt = (
        "Two-panel exploratory sensitivity figure. Study II heatmap of paired gain (paired SE): "
        + "; ".join(
            f"faint follow {lvl:g}, rapid efficiency {ctx:g}: {fmt(values[i][j], 4)} ({fmt(ses[i][j], 3)})"
            for i, lvl in enumerate(levels)
            for j, ctx in enumerate(contexts)
        )
        + f". Study I release-delay by capacity grid: all four cells 0 (SE 0), {changed['decisive']} decisive with {changed['finite_support']['paths']} exact paths and distinct probability 0."
    )
    save_rgb(fig, FIG / "sensitivity.png")
    return caption, alt


def cell_is_peak(study, level, context):
    cells = [c for c in study["cells"] if c["context"] == context]
    best = max(cells, key=lambda c: c["gain"][0])
    return best["value"] == level and best["gain"][0] > 0


def retry_figure():
    rows = DOMAIN["measures"]["rows"]
    from fractions import Fraction

    persist = [float(Fraction(r["persistence"])) for r in rows]
    values = [r["retry_minus_fallback_nats"] for r in rows]
    joint = [r["first_failed_second_clear"] for r in rows]
    marginal = rows[0]["failure_marginal"]
    minutes = DOMAIN["measures"]["exposure_minutes"]
    fig = canvas(2000, 1120)
    fig.text(0.05, 0.935, DOMAIN["question"], fontsize=15.8, weight="bold", color=INK)
    fig.text(0.05, 0.887, f"Retry minus fallback (nats) at marginal failure {marginal} and {minutes} exposure minutes; shared outages reduce the clear-after-outage chance", fontsize=9.8, color=BLUE)
    ax = fig.add_axes([0.105, 0.255, 0.81, 0.56])
    ax.plot(persist, values, color=BLUE, lw=2.2, marker="o", ms=7, zorder=3)
    for x, y, frac in zip(persist, values, joint):
        ax.annotate(
            fmt(y, 4),
            (x, y),
            textcoords="offset points",
            xytext=(-6 if x == 1 else 8, 12),
            ha="right" if x == 1 else "left",
            fontsize=9.4,
            family="DejaVu Sans Mono",
            color=INK,
        )
        ax.annotate(
            f"joint {frac}",
            (x, y),
            textcoords="offset points",
            xytext=(-6 if x == 1 else 8, -24),
            ha="right" if x == 1 else "left",
            fontsize=7.8,
            color=MUTED,
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.6),
        )
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.0045, 0.026)
    ax.set_xticks(persist, [fmt(x, 2) for x in persist])
    ax.set_xlabel("shared-outage persistence r (0 = independent visits, 1 = fully shared)", fontsize=9.8)
    ax.set_ylabel("retry minus fallback (nats)", fontsize=9.8)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9.2)
    fig.text(0.05, 0.16, f"Failure marginal {marginal} held fixed; joint labels give the probability that the first visit fails and the second is clear.", fontsize=8.8, color=INK)
    footer(fig, "Correlated outage check \u00b7 evidence/domain-check.json \u00b7 fixed branch rules, equal-cost g-band visits")
    caption = (
        "Retry-minus-fallback information advantage (nats) as a function of shared-outage persistence at fixed failure marginal "
        f"{marginal} and {minutes} exposure minutes. The contrast declines from {fmt(values[0], 4)} nats under independent visits to "
        f"{fmt(values[-1], 4)} under a fully shared outage; annotations give the joint first-failed, second-clear probability."
    )
    alt = "Line chart of retry-minus-fallback nats versus shared-outage persistence: " + "; ".join(
        f"r={fmt(x, 2)}: {fmt(y, 4)} nats, joint first-failed second-clear {frac}"
        for x, y, frac in zip(persist, values, joint)
    ) + "."
    save_rgb(fig, FIG / "retry.png")
    return caption, alt


# ------------------------------------------------------------ cover graphical abstract


def cover(record):
    public = PUBLIC["studies"]
    pri = public["primary"]
    sec = public["second"]
    p1 = DESIGN["primary"]["parameters"]
    s1 = DESIGN["primary"]["settings"]["stress"]
    p2 = DESIGN["second"]["parameters"]
    s2 = DESIGN["second"]["settings"]["stress"]
    pri_stress = pri["phases"]["stress"]
    pri_mech = pri["phases"]["mechanism"]
    sec_stress = sec["phases"]["stress"]
    sec_mech = sec["phases"]["mechanism"]
    sec_rest = sec["phases"]["restored"]
    fig = canvas(2000, 1300)
    # header
    fig.text(0.035, 0.955, "GNN  /  " + SPEC["series"].upper(), fontsize=11.5, color=BLUE, weight="bold")
    fig.text(0.965, 0.955, f"EDITION {SPEC['id']}  \u00b7  PAPER {SPEC['id']}", fontsize=11.5, color=INK, family="DejaVu Sans Mono", ha="right")
    fig.lines.append(plt.Line2D([0.035, 0.965], [0.932, 0.932], transform=fig.transFigure, color=BLUE, linewidth=3.0))
    fig.text(0.035, 0.872, "When does selective follow-up help?", fontsize=29, weight="bold", color=INK)
    fig.text(0.035, 0.826, "Two paired synthetic studies: scheduling under delayed photometry vs. prevalence under spectroscopic selection", fontsize=12.4, color=BLUE)
    for x0 in (0.03, 0.512):
        box_ax = bare_axes(fig, [x0, 0.145, 0.458, 0.64])
        box(box_ax, 0.008, 0.008, 0.984, 0.984, fill=WHITE, edge=BLUE, lw=1.6, radius=0.02)
    # left panel
    fig.text(0.055, 0.742, "STUDY I  \u00b7  SCHEDULING WITH DELAYED PHOTOMETRY", fontsize=10.4, weight="bold", color=BLUE)
    fig.text(0.055, 0.713, "Does planning for released outcomes beat rolling replanning?", fontsize=9.8, color=INK)
    ax_s = bare_axes(fig, [0.048, 0.545, 0.425, 0.145])
    ax_s.set_xlim(0, 1)
    ax_s.set_ylim(0, 1)
    ax_s.axis("off")
    for t in range(4):
        x = 0.04 + t * 0.19
        ax_s.add_patch(Rectangle((x, 0.40), 0.14, 0.34, facecolor=WHITE, edgecolor=BLUE, linewidth=1.2))
        ax_s.text(x + 0.07, 0.57, str(t), ha="center", va="center", fontsize=8.8, color=INK)
        if t < 3:
            arrow(ax_s, x + 0.14, 0.57, x + 0.19, 0.57, color=MUTED, lw=1.0)
    ax_s.plot([0.405, 0.405], [0.25, 0.80], color=ORANGE, lw=1.4, ls="--")
    ax_s.text(0.405, 0.84, "early deadline\n2 / 3", ha="center", va="bottom", fontsize=6.6, color=ORANGE, linespacing=1.25)
    ax_s.plot([0.80, 0.80], [0.25, 0.80], color=BLUE, lw=1.4, ls="--")
    ax_s.text(0.80, 0.84, "late deadline\n4", ha="center", va="bottom", fontsize=6.6, color=BLUE, linespacing=1.25)
    ax_s.text(0.04, 0.05, f"windows 0\u20133 \u00b7 release lag {p1['release_delay']}/{s1['release_delay']} \u00b7 cap {p1['capacity']} \u00b7 fee {p1['exposure_cost']:.3f}", fontsize=7.2, color=INK)
    ax = fig.add_axes([0.118, 0.33, 0.30, 0.16])
    gains = [pri_stress["gain"][0], pri_mech["gain"][0]]
    errs = [pri_stress["gain"][1], pri_mech["gain"][1]]
    ax.axvline(0, color=MUTED, lw=1)
    for y, g, e, c, m, lab in ((1, gains[0], errs[0], ORANGE, "o", "stress"), (0, gains[1], errs[1], TEAL, "s", "mechanism")):
        ax.errorbar([g], [y], xerr=[1.96 * e if e else 0], fmt=m, color=c, capsize=3, lw=1.8, ms=6.5)
        ax.text(g, y + 0.30, "0 (SE 0)" if g == 0 and e == 0 else f"{fmt_signed(g, 3)} (SE {fmt(e, 2)})", va="bottom", ha="center", fontsize=8.2, color=c, family="DejaVu Sans Mono")
    ax.set_yticks([1, 0], ["stress", "mechanism"], fontsize=8.4)
    ax.set_xlim(-0.070, 0.050)
    ax.set_ylim(-0.65, 1.85)
    ax.tick_params(axis="x", labelsize=7.2, length=2)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("paired loss difference per queue (positive favors contingent)", fontsize=7.4, labelpad=2)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    fig.text(0.055, 0.242, f"Stress 0 (SE 0), {pri_stress['ties']}/{pri_stress['n']} ties \u00b7 Mechanism {fmt_signed(pri_mech['gain'][0], 3)} (SE {fmt(pri_mech['gain'][1], 2)}), {pri_mech['wins']} W / {pri_mech['ties']} T / {pri_mech['losses']} L", fontsize=8.0, color=INK)
    # right panel
    fig.text(0.538, 0.742, "STUDY II  \u00b7  PREVALENCE UNDER SELECTION", fontsize=10.4, weight="bold", color=BLUE)
    fig.text(0.538, 0.713, "Can calibrated follow-up propensities recover prevalence?", fontsize=9.8, color=INK)
    ax_s2 = bare_axes(fig, [0.53, 0.545, 0.425, 0.145])
    ax_s2.set_xlim(0, 1)
    ax_s2.set_ylim(0, 1)
    ax_s2.axis("off")
    for i, (cls, frac, eff_text) in enumerate((
        ("rapid", p2["rapid_bright"], f"{p2['rapid_efficiency']:.2f}\u2192{s2['rapid_efficiency']:.2f}"),
        ("slow", p2["slow_bright"], "1.00"),
    )):
        y = 0.56 - i * 0.36
        ax_s2.add_patch(Rectangle((0.02, y), 0.28, 0.26, facecolor=WHITE, edgecolor=BLUE, linewidth=1.1))
        ax_s2.text(0.16, y + 0.13, f"{cls}\nbright {frac:.2f}\neff {eff_text}", ha="center", va="center", fontsize=6.5, color=INK, linespacing=1.15)
        arrow(ax_s2, 0.31, y + 0.13, 0.42, y + 0.13, color=MUTED, lw=1.0)
    ax_s2.add_patch(Rectangle((0.43, 0.20), 0.33, 0.62, facecolor=WHITE, edgecolor=BLUE, linewidth=1.1))
    ax_s2.text(0.595, 0.51, f"released spectra\nN(k,b)\nbright {p2['bright_follow']:.2f}\nfaint {p2['faint_follow']:.2f}\u2192{s2['faint_follow']:.2f}", ha="center", va="center", fontsize=6.5, color=INK, linespacing=1.15)
    ax_s2.text(0.04, 0.04, f"field n={p2['population']} objects \u00b7 generating prevalence \u03b8 = {p2['prevalence']:.2f} \u00b7 weighted vs raw fraction", fontsize=7.2, color=INK)
    ax2 = fig.add_axes([0.590, 0.33, 0.31, 0.16])
    g2 = [sec_rest["gain"][0], sec_stress["gain"][0], sec_mech["gain"][0]]
    e2 = [sec_rest["gain"][1], sec_stress["gain"][1], sec_mech["gain"][1]]
    ax2.axvline(0, color=MUTED, lw=1)
    for y, g, e, c, m in ((2, g2[0], e2[0], BLUE, "D"), (1, g2[1], e2[1], ORANGE, "o"), (0, g2[2], e2[2], TEAL, "s")):
        ax2.errorbar([g], [y], xerr=[1.96 * e], fmt=m, color=c, capsize=3, lw=1.8, ms=6.2)
        ax2.text(g, y + 0.30, f"{fmt(g, 3)} (SE {e:.5f})", va="bottom", ha="center", fontsize=7.9, color=c, family="DejaVu Sans Mono")
    ax2.set_yticks([2, 1, 0], ["restored", "stress", "mechanism"], fontsize=8.0)
    ax2.set_xlim(0, 0.019)
    ax2.set_ylim(-0.65, 2.85)
    ax2.tick_params(axis="x", labelsize=7.2, length=2)
    ax2.tick_params(axis="y", length=0)
    ax2.set_xlabel("paired squared-error gain per field (positive favors weighted)", fontsize=7.4, labelpad=2)
    ax2.grid(axis="x", color=GRID, lw=0.6)
    ax2.set_axisbelow(True)
    fig.text(0.538, 0.242, f"Stress +{fmt(sec_stress['gain'][0], 3)} (SE {fmt(sec_stress['gain'][1], 5)}) \u00b7 {sec_stress['wins']} W / {sec_stress['ties']} T / {sec_stress['losses']} L \u00b7 n={sec_stress['n']}", fontsize=8.0, color=INK)
    # footer
    fig.lines.append(plt.Line2D([0.035, 0.965], [0.122, 0.122], transform=fig.transFigure, color=RULE, linewidth=1.0))
    fig.text(0.035, 0.090, f"Synthetic paired worlds only \u00b7 n={pri_stress['n']} prospective fresh labels per study (mechanism, stress, restored) \u00b7 no empirical validation claimed", fontsize=8.0, color=INK)
    fig.text(0.035, 0.054, "Source: evidence/public-summary.json; study design records \u00b7 graphical abstract generated from committed JSON", fontsize=7.6, color=MUTED)
    save_rgb(fig, FIG / "cover.png")


# --------------------------------------------------------------------- assembly


def plate_records():
    titles = [p["title"] for p in PILOT["panels"]]
    values1, labels1, fast, slow, contrasts = plate_one()
    values2, labels2, counts2, fast_total = plate_two()
    values3, labels3, counts3, total3 = plate_three()
    values4, labels4, ranges4, cap = plate_four()
    caption1 = (
        "Class-balanced log loss averages slow- and fast-class loss with equal weight across 10 matched synthetic worlds "
        f"(fast n={fast}, slow n={slow} terminal decisions). Lower values are better; the inset shows paired ordinary log-loss "
        "contrasts against Deadline with 1.96 world standard errors; negative values favor Deadline."
    )
    alt1 = (
        f"Lollipop chart of class-balanced log loss in nats per source across 10 matched worlds (3 sources/world): "
        + ", ".join(f"{n} {fmt(v, 5)}" for n, v in zip(labels1, values1))
        + f". Paired ordinary log-loss contrasts versus Deadline: {contrasts[0][0]} {fmt(contrasts[0][1], 4)} (1.96 SE {fmt(1.96 * contrasts[0][2], 4)}) and "
        f"{contrasts[1][0]} {fmt(contrasts[1][1], 4)} (1.96 SE {fmt(1.96 * contrasts[1][2], 4)}); negative values favor Deadline."
    )
    caption2 = (
        f"Recall of the fast class counts recovered fast sources among {fast_total} fast-source terminal decisions across 10 matched synthetic worlds. "
        "Filled circles mark correct classifications and open circles mark errors; every policy is scored on the same fast sources."
    )
    alt2 = "Icon arrays of " + str(fast_total) + " fast-source evaluations across 10 matched worlds: " + ", ".join(
        f"{n} {c} of {fast_total} ({fmt(v, 5)})" for n, v, c in zip(labels2, values2, counts2)
    ) + "."
    caption3 = (
        f"Sources without an attempt counts sources whose visibility closed before any exposure was attempted, averaged over 10 matched worlds "
        f"(3 sources per world; {total3} source evaluations per policy). Filled tiles mark unattempted evaluations."
    )
    alt3 = f"Unit matrices of {total3} source evaluations per policy across 10 matched worlds: " + ", ".join(
        f"{n} {c} of {total3} unattempted (mean {fmt(v, 3)} sources per world)" for n, v, c in zip(labels3, values3, counts3)
    ) + "."
    caption4 = (
        f"Exposure time used is the mean minutes spent per world across 10 matched worlds (budget ceiling {cap} minutes; "
        "attempted exposures cost time even when results are missing). Markers are policy means; bars show observed world-level ranges."
    )
    alt4 = f"Range-and-mean chart of exposure minutes per world across 10 matched worlds (ceiling {cap} minutes): " + ", ".join(
        f"{n} mean {fmt(v, 4)} (range {fmt(lo, 3)} to {fmt(hi, 3)})" for n, v, (lo, hi) in zip(labels4, values4, ranges4)
    ) + "."
    return [
        dict(filename="panel-1.png", label="fig:panel1", title=titles[0], caption=caption1, alt=alt1, index=1),
        dict(filename="panel-2.png", label="fig:panel2", title=titles[1], caption=caption2, alt=alt2, index=2),
        dict(filename="panel-3.png", label="fig:panel3", title=titles[2], caption=caption3, alt=alt3, index=3),
        dict(filename="panel-4.png", label="fig:panel4", title=titles[3], caption=caption4, alt=alt4, index=4),
    ]


def image_line(rec, width="100%"):
    caption = rec["caption"].replace('"', "'")
    alt = rec["alt"].replace('"', "'")
    return f"![{caption}](figures/{rec['filename']}){{#{rec['label']} width={width} fig-alt=\"{alt}\"}}"


def replace_chapter_line(chapter_name, filename, line):
    path = PAPER / chapter_name
    text = path.read_text()
    target = f"(figures/{filename})"
    lines = text.splitlines()
    hits = [i for i, old in enumerate(lines) if target in old]
    if len(hits) != 1:
        raise ValueError(f"Expected one figure line for {filename} in {chapter_name}, found {len(hits)}")
    lines[hits[0]] = line
    path.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""))


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    plates = plate_records()
    for rec in plates:
        plate_path = PAPER / f"00{chr(96 + rec['index'])}_plate.md"
        plate_path.write_text(f"# {rec['title']}\n\n{image_line(rec)}\n")

    records = [
        dict(filename=rec["filename"], caption=rec["caption"], label=rec["label"],
             metadata={"alt_text": rec["alt"]}, generated_by="scripts/illustrate.py")
        for rec in plates
    ]
    # Panel 5
    _, cap5, alt5 = panel_five()
    rec5 = dict(filename="panel-5.png", caption=cap5, label="fig:panel5", alt=alt5, chapter="03_results.md", width="94%")
    records.append(dict(filename=rec5["filename"], caption=rec5["caption"], label=rec5["label"], metadata={"alt_text": rec5["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(rec5["chapter"], rec5["filename"], image_line(rec5, rec5["width"]))
    # Panel 6
    _, cap6, alt6 = panel_six()
    rec6 = dict(filename="panel-6.png", caption=cap6, label="fig:panel6", alt=alt6, chapter="03_results.md", width="94%")
    records.append(dict(filename=rec6["filename"], caption=rec6["caption"], label=rec6["label"], metadata={"alt_text": rec6["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(rec6["chapter"], rec6["filename"], image_line(rec6, rec6["width"]))
    # Panel 7
    _, cap7, alt7 = panel_seven()
    rec7 = dict(filename="panel-7.png", caption=cap7, label="fig:panel7", alt=alt7, chapter="03_results.md", width="94%")
    records.append(dict(filename=rec7["filename"], caption=rec7["caption"], label=rec7["label"], metadata={"alt_text": rec7["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(rec7["chapter"], rec7["filename"], image_line(rec7, rec7["width"]))
    # Paired
    capp, altp = paired_plot()
    recp = dict(filename="paired.png", caption=capp, label="fig:paired", alt=altp, chapter="03_results.md", width="98%")
    records.append(dict(filename=recp["filename"], caption=recp["caption"], label=recp["label"], metadata={"alt_text": recp["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(recp["chapter"], recp["filename"], image_line(recp, recp["width"]))
    # Protocol
    cappro, altpro = protocol_figure()
    recpro = dict(filename="protocol.png", caption=cappro, label="fig:protocol", alt=altpro, chapter="02_methods.md", width="96%")
    records.append(dict(filename=recpro["filename"], caption=recpro["caption"], label=recpro["label"], metadata={"alt_text": recpro["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(recpro["chapter"], recpro["filename"], image_line(recpro, recpro["width"]))
    # Sensitivity
    caps, alts = sensitivity_figure()
    recs = dict(filename="sensitivity.png", caption=caps, label="fig:sensitivity", alt=alts, chapter="03_results.md", width="98%")
    records.append(dict(filename=recs["filename"], caption=recs["caption"], label=recs["label"], metadata={"alt_text": recs["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(recs["chapter"], recs["filename"], image_line(recs, recs["width"]))
    # Retry
    capr, altr = retry_figure()
    recr = dict(filename="retry.png", caption=capr, label="fig:retry", alt=altr, chapter="03_results.md", width="94%")
    records.append(dict(filename=recr["filename"], caption=recr["caption"], label=recr["label"], metadata={"alt_text": recr["alt"]}, generated_by="scripts/illustrate.py"))
    replace_chapter_line(recr["chapter"], recr["filename"], image_line(recr, recr["width"]))
    # Cover
    record = json.loads((ROOT / "publication.json").read_bytes())
    cover(record)
    (FIG / "figure_registry.json").write_text(
        json.dumps({"schema_version": "template-infrastructure-figure-registry-v1", "figures": records}, indent=2, ensure_ascii=False) + "\n"
    )
    # config.yaml: same safe_dump convention as previous release; preserve metadata
    cfg_path = PAPER / "config.yaml"
    cfg = yaml.safe_load(cfg_path.read_text())
    cfg["publication"] = {"release_status": "published", "doi": record["doi"]}
    cfg["paper"]["cover"]["alt"] = record["alt"]
    assert cfg["paper"]["title"] == record["title"]
    cfg_path.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True, width=1000))
    # copy to output for renderer
    out = ROOT / "output/figures"
    out.mkdir(exist_ok=True, parents=True)
    for item in FIG.iterdir():
        if item.suffix in (".png", ".json"):
            shutil.copyfile(item, out / item.name)
    print("Generated cover, 4 plates, 7 evidence figures and registry")


if __name__ == "__main__":
    main()
