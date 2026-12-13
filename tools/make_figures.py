"""Draw the figures used in the no-code chapters (Grade 8), from the same numbers the chapters print.

Grade 8 chapters have no code for CI to run, so their charts are drawn here instead and saved as SVG next to each
chapter (curriculum/grade-08/unit-XX/figures/). Chapters show them with ordinary markdown images:

    ![Alt text describing what the chart shows](figures/travel-mode-bar.svg)

Most figures read the shipped synthetic tables (datasets/*/clean/*.csv), so if a table is regenerated the figures follow.
The rest use small lists of numbers that are printed in the chapter text, copied here; keep the two in step.

Usage:
    python tools/make_figures.py           # (re)draw every figure
    python tools/make_figures.py --check   # CI: every figure draws, is committed, and is used in its chapter
    python tools/make_figures.py --list    # print each figure with its alt text
"""
from __future__ import annotations

import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
G8 = ROOT / "curriculum" / "grade-08"
CLASS = ROOT / "datasets/class-survey-synthetic/clean/class_survey_synthetic.csv"

# One look for every figure: dark text, light grid, blue for the data and orange for the one thing to notice.
INK, MUTED, GRID = "#191919", "#5f6368", "#e3e6ea"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#b8bec6"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": INK,
    "figure.dpi": 100,
    "svg.fonttype": "none",  # keep text as text: smaller files, selectable and readable by screen readers
    "svg.hashsalt": "data-science-nepal",  # stable ids so re-running gives identical files
})


@dataclass
class Figure:
    unit: str
    name: str
    alt: str
    draw: Callable[[], plt.Figure]

    @property
    def path(self) -> Path:
        return G8 / self.unit / "figures" / f"{self.name}.svg"


FIGURES: list[Figure] = []


def figure(unit: str, name: str, alt: str):
    def register(fn):
        FIGURES.append(Figure(unit, name, alt, fn))
        return fn
    return register


def source(ax, text: str) -> None:
    ax.annotate(text, xy=(0, 0), xycoords="figure fraction", xytext=(6, 4), textcoords="offset points",
                fontsize=8.5, color=MUTED, ha="left", va="bottom")


def dot_plot(ax, values, color=BLUE, y0=0.0, size=46, step=1.0) -> int:
    """Stack one dot per value above the number line. Returns the tallest stack."""
    counts: dict[float, int] = {}
    for v in sorted(values):
        k = counts.get(v, 0)
        ax.scatter(v, y0 + (k + 0.5) * step, s=size, color=color, zorder=3, linewidths=0)
        counts[v] = k + 1
    return max(counts.values())


def bare_y(ax) -> None:
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])


def class_table() -> pd.DataFrame:
    return pd.read_csv(CLASS)


# --------------------------------------------------------------------------------------------- Unit 4
HOOK_TIMES = [53, 27, 40, 23, 11, 48, 21, 7, 12, 52, 10, 41, 27, 54, 32, 10, 5, 35, 42, 19]


@figure("unit-04-showing-data", "travel-dot-plot",
        "Dot plot of 20 students' travel times to school, from 5 to 54 minutes. The dots spread across the whole range "
        "with no big gaps; two values (10 and 27 minutes) appear twice.")
def u4_dot_plot():
    fig, ax = plt.subplots(figsize=(7.5, 2.0))
    dot_plot(ax, HOOK_TIMES, size=60)
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 2.3)
    ax.set_xticks(range(0, 61, 10))
    bare_y(ax)
    ax.set_xlabel("Travel time to school (minutes)")
    ax.set_title("Dot plot: one dot per student (20 students)")
    fig.tight_layout()
    return fig


@figure("unit-04-showing-data", "travel-mode-bar",
        "Bar chart of how 36 students travel to school, largest first: walk 26, bus 5, bicycle 3, motorbike 2. "
        "The walk bar is about five times longer than any other.")
def u4_mode_bar():
    counts = class_table()["travel_mode"].value_counts()
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    bars = ax.barh(counts.index[::-1], counts.values[::-1], color=BLUE, height=0.6)
    ax.bar_label(bars, padding=4, color=INK)
    ax.set_xlim(0, 30)
    ax.set_xlabel("Number of students")
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title("How our class travels to school (36 students)")
    source(ax, "Source: synthetic class survey (invented data)")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


@figure("unit-04-showing-data", "travel-histogram",
        "Histogram of travel times for 36 students in classes of 10 minutes, bars touching: 0-10 minutes 2 students, "
        "10-20 7, 20-30 9, 30-40 7, 40-50 7, 50-60 4. Most trips take between 10 and 50 minutes.")
def u4_histogram():
    minutes = class_table()["travel_minutes"]
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    n, _, patches = ax.hist(minutes, bins=range(0, 61, 10), color=BLUE, edgecolor="white", linewidth=1.5)
    for rect, count in zip(patches, n):
        ax.annotate(f"{int(count)}", (rect.get_x() + rect.get_width() / 2, count), xytext=(0, 3),
                    textcoords="offset points", ha="center", color=INK)
    ax.set_xticks(range(0, 61, 10))
    ax.set_ylim(0, 10)
    ax.set_xlabel("Travel time to school (minutes)")
    ax.set_ylabel("Number of students")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_title("Travel times in classes of 10 minutes (36 students)")
    source(ax, "Source: synthetic class survey (invented data)")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


CHILD_MORTALITY = {1960: 33.0, 1970: 26.8, 1980: 20.8, 1990: 13.8, 2000: 7.9, 2010: 4.8, 2020: 3.0}


@figure("unit-04-showing-data", "child-mortality-line",
        "Line graph of the share of children in Nepal who die before age five, falling steadily from 33.0% in 1960 to "
        "3.0% in 2020.")
def u4_child_mortality():
    years, pct = list(CHILD_MORTALITY), list(CHILD_MORTALITY.values())
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.plot(years, pct, color=BLUE, linewidth=2.2, marker="o", markersize=7, zorder=3)
    for x, y in ((1960, 33.0), (2020, 3.0)):
        ax.annotate(f"{y:.1f}%", (x, y), xytext=(8, 0), textcoords="offset points", va="center", color=INK)
    ax.set_xticks(years)
    ax.set_xlim(1955, 2027)
    ax.set_ylim(0, 35)
    ax.set_yticks(range(0, 36, 5))
    ax.set_ylabel("Children dying before age 5 (%)")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_title("Nepal: share of children who die before their fifth birthday")
    source(ax, "Source: Our World in Data, child mortality (UN IGME estimates), downloaded 2026-10-11")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


@figure("unit-04-showing-data", "pie-versus-bar",
        "The same travel data drawn twice. Left, a pie chart with slices of 260, 50, 30 and 20 degrees for walk, bus, "
        "bicycle and motorbike. Right, a bar chart of the same counts (26, 5, 3, 2). The small categories are much "
        "easier to compare in the bar chart.")
def u4_pie_vs_bar():
    counts = class_table()["travel_mode"].value_counts()
    colors = [BLUE, ORANGE, "#00b894", "#6a4ce2"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.5, 3.6), gridspec_kw={"width_ratios": [1, 1.2]})
    ax1.pie(counts.values, labels=[f"{k}\n{v / 36:.0%}" for k, v in counts.items()], colors=colors,
            startangle=90, counterclock=False, wedgeprops={"edgecolor": "white", "linewidth": 2},
            textprops={"color": INK, "fontsize": 10})
    ax1.set_title("Pie chart: angles")
    bars = ax2.bar(counts.index, counts.values, color=colors, width=0.6)
    ax2.bar_label(bars, padding=3, color=INK)
    ax2.set_ylim(0, 30)
    ax2.set_ylabel("Number of students")
    ax2.yaxis.grid(True, color=GRID)
    ax2.set_axisbelow(True)
    ax2.set_title("Bar chart: lengths")
    source(ax1, "Source: synthetic class survey, 36 students (invented data)")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


@figure("unit-04-showing-data", "truncated-axis",
        "Two bar charts of the same numbers: Ward A 52 and Ward B 50 households with taps. Left, the y-axis starts at "
        "48 and Ward A's bar looks twice as tall as Ward B's. Right, the axis starts at 0 and the bars look almost "
        "the same, which is honest.")
def u4_truncated():
    wards, taps = ["Ward A", "Ward B"], [52, 50]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.5, 3.4))
    for ax, bottom, title in ((ax1, 48, "Misleading: axis starts at 48"), (ax2, 0, "Honest: axis starts at 0")):
        bars = ax.bar(wards, taps, color=[ORANGE, GREY] if bottom else [BLUE, GREY], width=0.55)
        ax.bar_label(bars, padding=3, color=INK)
        ax.set_ylim(bottom, 54 if bottom else 60)
        ax.set_ylabel("Households with taps")
        ax.yaxis.grid(True, color=GRID)
        ax.set_axisbelow(True)
        ax.set_title(title)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------------------------- Unit 5
@figure("unit-05-summarising-data", "travel-mean-median",
        "Dot plot of all 36 travel times, from 5 to 54 minutes, with the mean (29.7 minutes) and median (29.5 "
        "minutes) marked as two vertical lines almost on top of each other, because the dots are spread "
        "roughly evenly on both sides.")
def u5_mean_median():
    minutes = class_table()["travel_minutes"]
    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    top = dot_plot(ax, minutes, size=42)
    mean, median = minutes.mean(), minutes.median()
    ax.axvline(mean, color=ORANGE, linewidth=2, zorder=2)
    ax.axvline(median, color=INK, linewidth=1.5, linestyle="--", zorder=2)
    ax.annotate(f"mean {mean:.1f}", (mean, top + 0.9), xytext=(6, 0), textcoords="offset points", color=INK)
    ax.annotate(f"median {median:.1f}", (median, top + 0.9), xytext=(-6, 0), textcoords="offset points",
                ha="right", color=INK)
    ax.set_xlim(0, 60)
    ax.set_ylim(0, top + 1.6)
    bare_y(ax)
    ax.set_xlabel("Travel time to school (minutes)")
    ax.set_title("Travel times for 36 students: mean and median")
    source(ax, "Source: synthetic class survey (invented data)")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


INCOMES = [15_000] * 9 + [300_000]


@figure("unit-05-summarising-data", "income-outlier",
        "Dot plot of ten family incomes: nine dots stacked at 15,000 rupees and one far to the right at 300,000. "
        "The median line sits on the stack at 15,000; the mean line is at 43,500, to the right of every family but one.")
def u5_income():
    fig, ax = plt.subplots(figsize=(7.5, 3.0))
    x = [v / 1000 for v in INCOMES]
    dot_plot(ax, x, size=70)
    ax.axvline(15, color=INK, linewidth=1.5, linestyle="--")
    ax.axvline(43.5, color=ORANGE, linewidth=2)
    ax.annotate("mean 43,500", (43.5, 9.6), xytext=(6, 0), textcoords="offset points", color=INK)
    ax.annotate("median 15,000", (15, 6.5), xytext=(75, 6.5), color=INK, va="center",
                arrowprops={"arrowstyle": "->", "color": MUTED, "linewidth": 1})
    ax.set_xlim(0, 320)
    ax.set_ylim(0, 10.5)
    bare_y(ax)
    ax.set_xlabel("Monthly family income (thousand rupees)")
    ax.set_title("One very high income pulls the mean, not the median")
    fig.tight_layout()
    return fig


@figure("unit-05-summarising-data", "skew-shapes",
        "Three example histograms side by side. Left-skewed: most values high with a tail to the left, mean below "
        "median. Symmetric: a hump in the middle, mean and median together. Right-skewed: most values low with a "
        "long tail to the right, mean above median. The data are invented to show the shapes.")
def u5_skew():
    rng = np.random.default_rng(8)
    shapes = {
        "Left-skewed": 20 - rng.gamma(2.0, 2.0, 400),
        "Symmetric": rng.normal(10, 2.5, 400),
        "Right-skewed": rng.gamma(2.0, 2.0, 400),
    }
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.9), sharey=True)
    for ax, (name, data) in zip(axes, shapes.items()):
        ax.hist(data, bins=16, color=BLUE, edgecolor="white", linewidth=1)
        ax.axvline(np.mean(data), color=ORANGE, linewidth=2, label="mean")
        ax.axvline(np.median(data), color=INK, linewidth=1.5, linestyle="--", label="median")
        ax.set_title(name)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
    axes[0].legend(frameon=False, fontsize=9, loc="upper left")
    source(axes[0], "Invented data, drawn to show the three shapes")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig


@figure("unit-05-summarising-data", "same-mean-different-spread",
        "Two dot plots on one number line of hours of sleep. Class A (7, 8, 8, 9) is bunched close to 8. Class B "
        "(5, 6, 10, 11) is split into two groups far from 8. Both classes have a mean of 8 hours, marked by a line.")
def u5_spread():
    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    dot_plot(ax, [7, 8, 8, 9], y0=2.2, size=80, step=0.55)
    dot_plot(ax, [5, 6, 10, 11], y0=0.2, color=ORANGE, size=80, step=0.55)
    ax.axvline(8, color=INK, linewidth=1.2, linestyle="--")
    ax.annotate("mean 8 h", (8, 3.65), xytext=(6, 0), textcoords="offset points", color=INK)
    ax.set_yticks([0.5, 2.6])
    ax.set_yticklabels(["Class B\nrange 6 h", "Class A\nrange 2 h"])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(4, 12)
    ax.set_ylim(0, 4)
    ax.set_xlabel("Hours of sleep")
    ax.set_title("Same mean, different spread")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------------------------- Unit 6
ABSENTEES = {  # district: (population, absentee population), from the worked example table in the chapter
    "Terai-09": (1_607_726, 111_228), "Terai-15": (1_116_962, 56_035), "Hill-05": (524_892, 31_515),
    "Hill-03": (204_455, 20_930), "Mountain-08": (84_505, 6_830), "Hill-13": (51_855, 5_680),
}


@figure("unit-06-comparing-groups", "counts-versus-rates",
        "Two bar charts of six synthetic districts in the same order. Left, absentee population counts: Terai-09 is "
        "far the largest (111,228) and Hill-13 the smallest (5,680). Right, absentee rates: Hill-13 is the highest "
        "(11.0%) and Terai-15 the lowest (5.0%). The ranking almost reverses.")
def u6_counts_rates():
    names = list(ABSENTEES)
    counts = [a for _, a in ABSENTEES.values()]
    rates = [100 * a / p for p, a in ABSENTEES.values()]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    y = np.arange(len(names))[::-1]
    for ax, vals, title, fmt, hi in ((ax1, counts, "Count: people abroad", "{:,.0f}", 0),
                                     (ax2, rates, "Rate: % of population abroad", "{:.1f}%", 5)):
        colors = [ORANGE if i == 5 else BLUE for i in range(len(names))]
        bars = ax.barh(y, vals, color=colors, height=0.6)
        ax.bar_label(bars, labels=[fmt.format(v) for v in vals], padding=4, color=INK, fontsize=9.5)
        ax.set_xlim(0, max(vals) * 1.3)
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.set_title(title)
    ax1.set_yticks(y)
    ax1.set_yticklabels(names)
    source(ax1, "Source: synthetic district table (invented data). Hill-13 highlighted.")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


LITERACY = {"Mountain": [62.6, 66.2, 66.7], "Hill": [73.1, 76.9, 78.8, 78.9, 82.2], "Terai": [69.9, 78.1]}


@figure("unit-06-comparing-groups", "literacy-by-belt",
        "Three dot plots of literacy on one shared number line, one row per belt. Mountain (3 districts) sits between "
        "62 and 67%. Hill (5 districts) sits between 73 and 82%, every one above every Mountain district. Terai "
        "(2 districts) has one dot near 70% and one near 78%. A short line marks each group's median.")
def u6_literacy():
    fig, ax = plt.subplots(figsize=(7.5, 3.0))
    for row, (belt, vals) in enumerate(reversed(list(LITERACY.items()))):
        ax.scatter(vals, [row] * len(vals), s=70, color=BLUE, zorder=3, linewidths=0)
        med = float(np.median(vals))
        ax.plot([med, med], [row - 0.28, row + 0.28], color=ORANGE, linewidth=2.5, zorder=2)
        ax.annotate(f"median {med:.1f}", (med, row + 0.3), ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_yticks(range(3))
    ax.set_yticklabels(list(reversed(list(LITERACY))))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(60, 85)
    ax.set_ylim(-0.6, 2.8)
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_xlabel("Literacy (%)")
    ax.set_title("Literacy in ten districts, by belt")
    source(ax, "Source: synthetic district table (invented data)")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


# --------------------------------------------------------------------------------------------- Unit 7
@figure("unit-07-telling-the-story", "highlight-one-bar",
        "The travel-mode bar chart drawn twice. Left, every bar a different bright colour, with no title that "
        "makes a claim. Right, the walk bar in a strong blue and the others grey, under the headline 'Most of our "
        "class walks to school': the message is clear at a glance.")
def u7_highlight():
    counts = class_table()["travel_mode"].value_counts()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.4))
    loud = ["#ec4647", "#f2a600", "#00b894", "#ee7fac"]
    for ax, colors, title in ((ax1, loud, "Travel mode"),
                              (ax2, [BLUE, GREY, GREY, GREY], "Most of our class walks to school")):
        ax.bar(counts.index, counts.values, color=colors, width=0.6)
        ax.set_ylim(0, 30)
        ax.set_title(title)
        ax.set_ylabel("Students")
    ax2.bar_label(ax2.containers[0], labels=["26 of 36", "", "", ""], padding=3, color=INK)
    ax1.annotate("Before", (0.5, -0.3), xycoords="axes fraction", ha="center", color=MUTED)
    ax2.annotate("After", (0.5, -0.3), xycoords="axes fraction", ha="center", color=MUTED)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------------------------- driver
def render(fig_spec: Figure, path: Path) -> None:
    fig = fig_spec.draw()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, format="svg", metadata={"Date": None, "Title": fig_spec.alt})
    plt.close(fig)


def main() -> int:
    if "--list" in sys.argv:
        for f in FIGURES:
            print(f"{f.path.relative_to(ROOT)}\n    {f.alt}")
        return 0
    if "--check" in sys.argv:
        # Byte-for-byte comparison would fail on every Matplotlib upgrade, so check what matters instead: every figure
        # still draws, its SVG is committed, and its chapter shows it.
        problems = []
        with tempfile.TemporaryDirectory() as tmp:
            for f in FIGURES:
                try:
                    render(f, Path(tmp) / f.path.name)
                except Exception as exc:  # noqa: BLE001
                    problems.append(f"does not draw: {f.name} ({exc})")
                if not f.path.exists():
                    problems.append(f"missing: {f.path.relative_to(ROOT)}")
                chapter = (f.path.parent.parent / "chapter.md").read_text(encoding="utf-8")
                if f"![{f.alt}](figures/{f.path.name})" not in chapter:
                    problems.append(f"not in its chapter with the alt text above (--list shows it): "
                                    f"{f.path.relative_to(ROOT)}")
        if problems:
            print("Figure problems (run `python tools/make_figures.py` and commit the result):")
            print("\n".join("  - " + p for p in problems))
            return 1
        print(f"OK: {len(FIGURES)} figures draw and are used")
        return 0
    for f in FIGURES:
        render(f, f.path)
        print(f"wrote {f.path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
