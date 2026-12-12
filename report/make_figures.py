"""Builds the report charts from the project's own data."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "medassist"))
from core.glossary import Glossary  # noqa: E402
from core import readability  # noqa: E402

OUT = Path(__file__).resolve().parent / "figures"
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#cccccc",
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False})

g = Glossary.load()

# 1. Readability distribution -------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(7, 2.6), sharey=True)
bins = list(range(30, 105, 5))
for ax, lang, col, name in [(axes[0], "en", BLUE, "English (Flesch)"), (axes[1], "fr", ORANGE, "French (Kandel-Moles)")]:
    vals = [readability.score(e.definition(lang), lang) for e in g.entries.values()]
    ax.hist(vals, bins=bins, color=col, edgecolor="white", linewidth=2)
    ax.axvline(60, color=INK2, lw=1, ls="--")
    ax.text(61, ax.get_ylim()[1] * 0.92, "60 = plain language", color=INK2, fontsize=8)
    ax.set_title(name, color=INK, fontsize=10, loc="left")
    ax.set_xlabel("Readability score (higher = easier)")
    ax.grid(axis="y", color="#eeeeee"); ax.set_axisbelow(True)
axes[0].set_ylabel("Number of definitions")
fig.tight_layout(); fig.savefig(OUT / "chart_readability.png", dpi=200); plt.close(fig)

# 2. Hold-out results before / after safety v2 -------------------------------
fig, ax = plt.subplots(figsize=(6.4, 2.4))
labels = ["Explanations\n(20 questions)", "Trap questions refused\n(10 questions)"]
v1, v2 = [90, 50], [100, 100]
y = [1, 0]
h = 0.34
b1 = ax.barh([i + h / 2 + 0.02 for i in y], v1, height=h, color=BLUE, label="Version 1 (first run)")
b2 = ax.barh([i - h / 2 - 0.02 for i in y], v2, height=h, color=ORANGE, label="Version 2 (after fixes)")
for bars, vals in [(b1, v1), (b2, v2)]:
    for b, v in zip(bars, vals):
        ax.text(v + 1, b.get_y() + b.get_height() / 2, f"{v} %", va="center", color=INK, fontsize=8)
ax.set_yticks(y, labels); ax.set_xlim(0, 112); ax.set_xlabel("Correct (%)")
ax.legend(frameon=False, loc="lower right", fontsize=8, bbox_to_anchor=(1, 1.0), ncol=2)
ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "chart_holdout.png", dpi=200); plt.close(fig)

# 3. Glossary by category ----------------------------------------------------
names = {"lab": "Lab tests", "condition": "Conditions", "anatomy": "Anatomy", "exam": "Exams / procedures",
         "medicine": "Medicines", "general": "General words"}
cats = sorted(g.categories().items(), key=lambda kv: kv[1])
fig, ax = plt.subplots(figsize=(6, 2.3))
bars = ax.barh([names[c] for c, _ in cats], [n for _, n in cats], color=BLUE, height=0.6)
for b, (_, n) in zip(bars, cats):
    ax.text(n + 0.8, b.get_y() + b.get_height() / 2, str(n), va="center", color=INK, fontsize=8)
ax.set_xlabel("Number of terms"); ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "chart_categories.png", dpi=200); plt.close(fig)

# 4. Pipeline diagram ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 3.3)); ax.axis("off"); ax.set_xlim(-1, 111); ax.set_ylim(0, 44)


def box(x, y, w, h, text, fc="#eef5fd", ec=BLUE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.2, color=INK)


def arrow(x1, y1, x2, y2, label="", dx=0.8, dy=1.2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
    if label:
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, label, fontsize=6.5, color=INK2, ha="center")


box(0, 18, 14, 8, "User input\n(word or text)")
box(19, 18, 16, 8, "1. Safety filter\n(rules EN / FR)", fc="#fdeee6", ec=ORANGE)
box(41, 18, 19, 8, "2. Query cleaning\n(normalize, remove\n'what does … mean')")
box(66, 18, 18, 8, "3. Glossary search\nexact > scan > fuzzy")
box(89, 30, 21, 7, "Explanation card\n+ disclaimer")
box(89, 19, 21, 7, "Ask for context\n(several meanings)")
box(89, 8, 21, 7, "Not found /\n'did you mean'")
box(19, 3, 16, 8, "Refusal or\nemergency message", fc="#fdeee6", ec=ORANGE)
box(44, 33, 18, 8, "Reviewed glossary\n181 terms, EN + FR", fc="#f4f4f4", ec=INK2)
arrow(14.4, 22, 18.6, 22); arrow(35.4, 22, 40.6, 22, "safe", dx=0, dy=1.5); arrow(60.4, 22, 65.6, 22)
arrow(27, 17.6, 27, 11.4, "personal /\nurgent", dx=5, dy=-1)
arrow(62.4, 36, 72, 26.4)
arrow(84.4, 23, 88.6, 33.5); arrow(84.4, 22, 88.6, 22.5); arrow(84.4, 21, 88.6, 11.5)
fig.tight_layout(); fig.savefig(OUT / "diagram_pipeline.png", dpi=200); plt.close(fig)
print("figures written to", OUT)
