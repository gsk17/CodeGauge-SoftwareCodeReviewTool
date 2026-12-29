"""Render the report's diagrams as PNGs.

    python docs/measurement/scripts/diagrams.py

Writes four figures beside the burndown charts:

    pert-network.png        activity-on-node network, critical path highlighted
    architecture.png        the one-directional data flow through the packages
    symbolic-tree.png       rule_complexity's tree, with the infeasible leaf
    velocity-cpi.png        velocity per sprint against CPI

`matplotlib` is a development dependency only. Nothing in `core/`, `cli/` or
`model/` imports it, and this script lives outside those packages so that the
runtime stays standard library only.

Every number here is copied from the document that computed it — the PERT table
in `pert.md`, the velocity table in `burndown-and-velocity.md`, the CPI figures
in `time-log.md` — rather than recomputed, so a figure and its table cannot
disagree.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, ".."))

INK = "#1b2a3a"
GREY = "#8a97a4"
RED = "#b4342a"
BLUE = "#2e6fb7"
PALE = "#eef2f6"


def _save(figure, name):
    path = os.path.join(OUT, name)
    figure.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print("Wrote %s" % os.path.relpath(path, os.path.dirname(OUT)))


# --------------------------------------------------------------------------
# 1. The PERT network. Positions are laid out by hand so the critical path
#    reads left to right along one line; every other activity hangs off it.
# --------------------------------------------------------------------------

#: act -> (label, te, slack, x, y). Figures from pert.md section 3.
PERT_NODES = {
    "A": ("Requirements\nand backlog", 3.17, 0.00, 0, 0),
    "B": ("Repository\nand skeleton", 1.33, 0.00, 1, 0),
    "C": ("Data model", 2.00, 0.00, 2, 0),
    "E": ("M2 complexity\nmetrics", 5.17, 0.00, 3, 0),
    "D": ("M1 scanner and\nline metrics", 6.33, 0.00, 4, 0),
    "F": ("M3 rules and\nseverity", 4.33, 7.17, 3.5, 1.15),
    "G": ("M4 scoring and\npersistence", 5.50, 6.00, 3.5, -1.15),
    "H": ("CLI, formatter,\nsamples", 3.33, 0.00, 5, 0),
    "I": ("Test packages\nand coverage", 6.50, 0.00, 6, 0),
    "J": ("Symbolic and\nconcolic", 8.50, 0.00, 7, 0),
    "K": ("Measurement\nartifacts", 4.17, 10.83, 6.5, -1.15),
    "L": ("CMMI audit\npack", 3.17, 28.67, 4.5, 1.15),
    "M": ("Report", 5.33, 0.00, 8, 0),
    "N": ("Video", 2.17, 0.00, 9, 0),
    "O": ("Packaging and\nlab check", 2.17, 0.00, 10, 0),
}

PERT_EDGES = [
    ("A", "B"), ("B", "C"), ("C", "E"), ("E", "D"), ("D", "H"),
    ("C", "F"), ("F", "H"), ("C", "G"), ("G", "H"),
    ("H", "I"), ("I", "J"), ("J", "M"), ("M", "N"), ("N", "O"),
    ("H", "K"), ("K", "M"), ("B", "L"), ("L", "M"),
]


def pert_network():
    figure, axes = plt.subplots(figsize=(17, 5.4))
    for start, end in PERT_EDGES:
        critical = PERT_NODES[start][2] == 0.0 and PERT_NODES[end][2] == 0.0
        x1, y1 = PERT_NODES[start][3], PERT_NODES[start][4]
        x2, y2 = PERT_NODES[end][3], PERT_NODES[end][4]
        axes.add_patch(FancyArrowPatch(
            (x1 + 0.30, y1), (x2 - 0.30, y2),
            arrowstyle="-|>", mutation_scale=13,
            linewidth=2.1 if critical else 1.0,
            color=RED if critical else GREY,
            connectionstyle="arc3,rad=0.0" if abs(y1 - y2) < 0.1 else
            "arc3,rad=0.12", zorder=1))

    for act, (label, te, slack, x, y) in PERT_NODES.items():
        critical = slack == 0.0
        axes.add_patch(FancyBboxPatch(
            (x - 0.30, y - 0.26), 0.60, 0.52,
            boxstyle="round,pad=0.03", linewidth=1.8,
            edgecolor=RED if critical else GREY,
            facecolor="white" if critical else PALE, zorder=2))
        axes.text(x, y + 0.11, act, ha="center", va="center", zorder=3,
                  fontsize=12, fontweight="bold",
                  color=RED if critical else INK)
        axes.text(x, y - 0.09, "%.2f d" % te, ha="center", va="center",
                  zorder=3, fontsize=8, color=INK)
        axes.text(x, y - 0.40, label, ha="center", va="top", fontsize=7,
                  color=INK if critical else GREY, zorder=3)
        if not critical:
            axes.text(x, y + 0.34, "slack %.2f" % slack, ha="center",
                      va="bottom", fontsize=7, color=GREY, zorder=3)

    axes.set_xlim(-0.8, 10.8)
    axes.set_ylim(-2.2, 2.0)
    axes.axis("off")
    axes.set_title("PERT activity-on-node network — critical path "
                   "A to O in red, 46.00 working days, sigma 2.78",
                   fontsize=12, color=INK, pad=14)
    _save(figure, "pert-network.png")


# --------------------------------------------------------------------------
# 2. The architecture. One direction, left to right.
# --------------------------------------------------------------------------

STAGES = [
    ("source\nfile", "input", GREY),
    ("core/scanner.py\nscan_file", "the only module\nthat reads characters", BLUE),
    ("model/\nFunctionRecord", "11 integers\nper function", INK),
    ("core/complexity.py\ncore/line_metrics.py", "metrics and\nratings", BLUE),
    ("core/rules.py\ncore/severity.py", "Issue or None,\nbanded", BLUE),
    ("core/scoring.py", "score and\ngrade", BLUE),
    ("model/\nReviewReport", "the result", INK),
]

SINKS = [
    ("cli/formatter.py", "text for\na terminal"),
    ("core/storage.py", "reviews.dat"),
]


def architecture():
    figure, axes = plt.subplots(figsize=(18, 4.8))
    for index, (title, note, colour) in enumerate(STAGES):
        x = index * 1.85
        axes.add_patch(FancyBboxPatch(
            (x - 0.80, -0.34), 1.60, 0.68,
            boxstyle="round,pad=0.04", linewidth=1.8,
            edgecolor=colour, facecolor="white", zorder=2))
        axes.text(x, 0.10, title, ha="center", va="center", fontsize=8.0,
                  fontweight="bold", color=colour, zorder=3)
        axes.text(x, -0.17, note, ha="center", va="center", fontsize=7,
                  color=GREY, zorder=3)
        if index:
            axes.add_patch(FancyArrowPatch(
                (x - 1.85 + 0.82, 0), (x - 0.82, 0), arrowstyle="-|>",
                mutation_scale=14, linewidth=1.6, color=INK, zorder=1))

    last = (len(STAGES) - 1) * 1.85
    for offset, (title, note) in enumerate(SINKS):
        y = 1.05 if offset == 0 else -1.05
        axes.add_patch(FancyBboxPatch(
            (last + 1.05, y - 0.30), 1.40, 0.60,
            boxstyle="round,pad=0.04", linewidth=1.8,
            edgecolor=BLUE, facecolor="white", zorder=2))
        axes.text(last + 1.75, y + 0.08, title, ha="center", va="center",
                  fontsize=8.0, fontweight="bold", color=BLUE, zorder=3)
        axes.text(last + 1.75, y - 0.15, note, ha="center", va="center",
                  fontsize=7, color=GREY, zorder=3)
        axes.add_patch(FancyArrowPatch(
            (last + 0.82, 0.12 if offset == 0 else -0.12),
            (last + 1.03, y - (0.28 if offset == 0 else -0.28)),
            arrowstyle="-|>", mutation_scale=14, linewidth=1.6,
            color=INK, zorder=1))

    axes.text(last / 2, -1.5,
              "Everything to the right of the scanner consumes integers — "
              "which is what makes every function partitionable and "
              "symbolically tractable.",
              ha="center", va="center", fontsize=9, color=INK, style="italic")
    axes.set_xlim(-1.2, last + 2.6)
    axes.set_ylim(-1.9, 1.7)
    axes.axis("off")
    axes.set_title("CodeGauge data flow", fontsize=12, color=INK, pad=10)
    _save(figure, "architecture.png")


# --------------------------------------------------------------------------
# 3. rule_complexity's symbolic execution tree, with the infeasible leaf.
# --------------------------------------------------------------------------


def symbolic_tree():
    figure, axes = plt.subplots(figsize=(12, 6.4))

    def node(x, y, text, colour=INK, fill="white", width=1.5, height=0.42):
        axes.add_patch(FancyBboxPatch(
            (x - width / 2, y - height / 2), width, height,
            boxstyle="round,pad=0.03", linewidth=1.6,
            edgecolor=colour, facecolor=fill, zorder=2))
        axes.text(x, y, text, ha="center", va="center", fontsize=8.2,
                  color=colour, zorder=3)

    def edge(x1, y1, x2, y2, label, colour=GREY):
        axes.add_patch(FancyArrowPatch(
            (x1, y1 - 0.22), (x2, y2 + 0.22), arrowstyle="-|>",
            mutation_scale=11, linewidth=1.3, color=colour, zorder=1))
        axes.text((x1 + x2) / 2 + 0.10, (y1 + y2) / 2, label, fontsize=7.4,
                  color=colour, ha="left", va="center", zorder=3)

    node(5.0, 5.4, "cc < 0 ?")
    node(2.2, 4.5, "ValueError", RED, "#fbeeec")
    node(6.4, 4.5, "limit < 1 ?")
    node(4.0, 3.6, "ValueError", RED, "#fbeeec")
    node(8.0, 3.6, "cc <= limit ?")
    node(6.0, 2.7, "return None", BLUE, "#eef3fa")
    node(9.6, 2.7, "classify_severity\n(cc, limit)", INK, PALE, 1.9, 0.55)

    node(7.1, 1.6, "actual <= limit ?\nINFO", RED, "#fbeeec", 1.9, 0.55)
    node(9.9, 1.6, "actual <= limit\n+ limit // 2 ?")
    node(8.4, 0.6, "MINOR", BLUE, "#eef3fa", 1.1)
    node(11.2, 0.6, "actual < 2 x limit ?")
    node(10.0, -0.4, "MAJOR", BLUE, "#eef3fa", 1.1)
    node(12.3, -0.4, "CRITICAL", BLUE, "#eef3fa", 1.1)

    edge(5.0, 5.4, 2.2, 4.5, "true", RED)
    edge(5.0, 5.4, 6.4, 4.5, "false")
    edge(6.4, 4.5, 4.0, 3.6, "true", RED)
    edge(6.4, 4.5, 8.0, 3.6, "false")
    edge(8.0, 3.6, 6.0, 2.7, "true")
    edge(8.0, 3.6, 9.6, 2.7, "false")
    edge(9.6, 2.7, 7.1, 1.6, "true", RED)
    edge(9.6, 2.7, 9.9, 1.6, "false")
    edge(9.9, 1.6, 8.4, 0.6, "true")
    edge(9.9, 1.6, 11.2, 0.6, "false")
    edge(11.2, 0.6, 10.0, -0.4, "true")
    edge(11.2, 0.6, 12.3, -0.4, "false")

    axes.annotate(
        "INFEASIBLE\npath condition  cc > limit  AND  cc <= limit\n"
        "unsatisfiable, so no rule can emit INFO",
        xy=(7.1, 1.33), xytext=(3.4, 0.5), fontsize=8.6, color=RED,
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#fbeeec",
                  edgecolor=RED, linewidth=1.4),
        arrowprops=dict(arrowstyle="-|>", color=RED, linewidth=1.5))

    axes.text(5.0, 6.15,
              "rule_complexity(cc, limit, line), with classify_severity "
              "inlined",
              ha="center", fontsize=11, color=INK)
    axes.text(5.0, 5.92, "7 leaves, 6 feasible", ha="center", fontsize=8.6,
              color=GREY)
    axes.set_xlim(1.0, 13.4)
    axes.set_ylim(-1.1, 6.5)
    axes.axis("off")
    _save(figure, "symbolic-tree.png")


# --------------------------------------------------------------------------
# 4. Velocity against CPI. Figures from burndown-and-velocity.md and time-log.md.
# --------------------------------------------------------------------------

SPRINTS = ("Sprint 1", "Sprint 2", "Sprint 3")
COMMITTED = (56, 63, 55)
DELIVERED = (56, 63, 55)
CPI = (1.70, 1.61, 1.36)
HOURS = (66.0, 78.5, 81.0)


def velocity_cpi():
    figure, axes = plt.subplots(figsize=(9, 5))
    positions = range(len(SPRINTS))
    axes.bar([p - 0.19 for p in positions], COMMITTED, width=0.38,
             label="committed", color=PALE, edgecolor=GREY, linewidth=1.3)
    axes.bar([p + 0.19 for p in positions], DELIVERED, width=0.38,
             label="delivered", color=BLUE, edgecolor=BLUE)
    for p, points in enumerate(DELIVERED):
        axes.text(p + 0.19, points + 1.2, "%d" % points, ha="center",
                  fontsize=10, color=BLUE, fontweight="bold")
    axes.set_xticks(list(positions))
    axes.set_xticklabels(["%s\n%.1f h actual" % pair
                          for pair in zip(SPRINTS, HOURS)])
    axes.set_ylabel("story points", color=INK)
    axes.set_ylim(0, 78)
    axes.spines["top"].set_visible(False)
    axes.spines["right"].set_visible(False)

    twin = axes.twinx()
    twin.plot(list(positions), CPI, marker="o", linewidth=2.2, color=RED,
              label="CPI")
    for p, value in enumerate(CPI):
        twin.annotate("%.2f" % value, (p, value), textcoords="offset points",
                      xytext=(0, 10), ha="center", fontsize=9.6, color=RED,
                      fontweight="bold")
    twin.set_ylabel("CPI", color=RED)
    twin.set_ylim(1.0, 2.0)
    twin.spines["top"].set_visible(False)

    axes.set_title("Three sprints delivered in full, and a CPI that falls\n"
                   "the cause is the mix of novel work, not the pace",
                   fontsize=11, color=INK)
    handles, labels = axes.get_legend_handles_labels()
    extra, extra_labels = twin.get_legend_handles_labels()
    axes.legend(handles + extra, labels + extra_labels, loc="upper right",
                frameon=False, fontsize=9)
    _save(figure, "velocity-cpi.png")


if __name__ == "__main__":
    pert_network()
    architecture()
    symbolic_tree()
    velocity_cpi()
