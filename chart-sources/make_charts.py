import json, os
import numpy as np
from turtle_chart_style import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.colors import LinearSegmentedColormap

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "charts")
os.makedirs(OUT, exist_ok=True)
D = os.path.join(os.path.dirname(__file__), "data") + "/"
sc = json.load(open(D + "scatter_data.json"))
km = json.load(open(D + "kmeans_data.json"))
nlp = json.load(open(D + "nlp_hist.json"))
box = json.load(open(D + "box_data.json"))

S2 = (560, 360)   # two-up cards
S3 = (380, 330)   # three-up cards
SF = (1180, 470)  # full-width figures


def p(name):
    return os.path.join(OUT, name)


def tag(ax, x, y, s, color=CORAL, ha="left", va="center", size=11, weight="semibold", **kw):
    ax.text(x, y, s, color=color, ha=ha, va=va, fontsize=size, weight=weight, **kw)


# ---------------------------------------------------------------- 02 · EDA
def bar_counts(ax, labels, values, highlight=None, horizontal=False):
    total = sum(values)
    cols = [CORAL if (highlight is not None and i == highlight) else BLUE for i in range(len(values))]
    if horizontal:
        ax.barh(labels, values, color=cols, height=0.62)
        ax.grid(axis="y", visible=False)
        for i, v in enumerate(values):
            ax.text(v + total * 0.012, i, f"{v:,}  ·  {v/total:.0%}", va="center", fontsize=11, color=TEXT)
    else:
        ax.bar(labels, values, color=cols, width=0.62)
        ax.grid(axis="x", visible=False)
        for i, v in enumerate(values):
            ax.text(i, v + total * 0.012, f"{v:,}  ·  {v/total:.0%}", ha="center", va="bottom", fontsize=11.5,
                    color=TEXT, weight="medium")


# Gender
f, ax = fig(*S2)
bar_counts(ax, ["Female", "Male"], [1120, 880], highlight=0)
ax.set_ylabel("Number of customers")
ax.set_ylim(0, 1300); thousands(ax)
f.tight_layout(pad=0.8); save(f, p("eda-gender.png"))

# Education (sorted ascending so the largest group reads first from the top)
f, ax = fig(*S2)
edu = [("Basic", 50), ("Diploma", 190), ("Postgraduate", 400), ("PhD", 460), ("Graduate", 900)]
bar_counts(ax, [e[0] for e in edu], [e[1] for e in edu], highlight=4, horizontal=True)
ax.set_xlabel("Number of customers")
ax.set_xlim(0, 1180); thousands(ax, "x")
f.tight_layout(pad=0.8); save(f, p("eda-education.png"))


def hist_from_counts(ax, centers, width, counts, mean=None, median=None, unit="", fmt="{:.1f}", label_y=None):
    ax.bar(centers, counts, width=width * 0.94, color=BLUE)
    ax.grid(axis="x", visible=False)
    top = max(counts)
    ax.set_ylim(0, top * 1.2)
    if mean is not None:
        ax.axvline(mean, color=CORAL, lw=2, ls=(0, (5, 3)))
        tag(ax, mean, top * 1.12, f"  Mean {fmt.format(mean)}{unit}", va="center")
    if median is not None:
        ax.axvline(median, color=SAND, lw=1.8, ls=(0, (1.5, 2.5)))
        tag(ax, median, top * 1.02, f"Median {fmt.format(median)}{unit}  ", color=SAND, ha="right")
    ax.set_ylabel("Number of customers")


# Age: bins of width 55/9 centred from 17 (counts digitised from the original histogram)
f, ax = fig(*S3)
w = 55 / 9
hist_from_counts(ax, [17 + w * i for i in range(10)], w, [120, 230, 270, 540, 210, 250, 120, 90, 70, 100], mean=39.5)
ax.set_xlabel("Age (years)")
f.tight_layout(pad=0.7); save(f, p("eda-age.png"))

# Remuneration
f, ax = fig(*S3)
w = (112.34 - 12.3) / 9
hist_from_counts(ax, [12.3 + w * i for i in range(10)], w, [240, 250, 310, 370, 270, 300, 170, 30, 40, 20], mean=48.1)
ax.set_xlabel("Remuneration (k£)")
f.tight_layout(pad=0.7); save(f, p("eda-remuneration.png"))

# Spending score
f, ax = fig(*S3)
w = 14
hist_from_counts(ax, [1 + w * i for i in range(8)], w, [140, 250, 200, 440, 370, 270, 240, 90], mean=50.0)
ax.set_xlabel("Spending Score (1–100)")
f.tight_layout(pad=0.7); save(f, p("eda-spending.png"))

# Loyalty points (target) — full width, mean and median shown to make the skew explicit
f, ax = fig(1180, 400)
w = (6847 - 25) / 19
counts = [154, 219, 238, 411, 385, 190, 50, 3, 63, 47, 53, 66, 13, 45, 32, 13, 10, 11]
hist_from_counts(ax, [25 + w * i for i in range(len(counts))], w, counts, mean=1578, median=1276, fmt="{:,.0f}")
ax.set_xlabel("Loyalty Points")
thousands(ax, "x")
ax.annotate("Long right tail: a smaller group\naccumulates far more points",
            xy=(4450, 80), xytext=(4650, 300), color=TEXT, fontsize=11.5,
            arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.1), ha="left", va="center")
f.tight_layout(pad=0.8); save(f, p("eda-loyalty-points.png"))

# Correlation heatmap
names = ["Age", "Remuneration", "Spending\nScore", "Loyalty\nPoints"]
M = np.array([[1, -0.0057, -0.22, -0.042],
              [-0.0057, 1, 0.0056, 0.62],
              [-0.22, 0.0056, 1, 0.67],
              [-0.042, 0.62, 0.67, 1]])
cmap = LinearSegmentedColormap.from_list("div", ["#3f7fc4", "#123e33", "#e8623f"])
f, ax = fig(660, 520)
ax.grid(False)
im = ax.imshow(M, cmap=cmap, vmin=-1, vmax=1)
for i in range(4):
    for j in range(4):
        v = M[i, j]
        s = "1" if v == 1 else f"{v:.2f}"
        if i == j:
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, color="#123b31", lw=0))
        key = (i == 3 and j < 3) or (j == 3 and i < 3)
        ax.text(j, i, s.replace("-", "−"), ha="center", va="center", fontsize=14 if key else 12,
                weight="bold" if key else "regular", color=TEXT)
for j in range(3):  # outline the three correlations with the target
    ax.add_patch(Rectangle((j - 0.47, 3 - 0.47), 0.94, 0.94, fill=False, ec=CORAL, lw=2.4))
ax.set_xticks(range(4), names); ax.set_yticks(range(4), names)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
cb = f.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cb.outline.set_visible(False); cb.ax.tick_params(colors=MUTED, labelcolor=TEXT, labelsize=10.5)
cb.set_label("Pearson r", color=MUTED)
f.subplots_adjust(left=0.19, right=0.87, top=0.97, bottom=0.14); save(f, p("eda-correlation-heatmap.png"))

# ---------------------------------------------------------------- 03 · models
def scatter_pts(ax, pts, s=16, color=BLUE, alpha=0.85):
    a = np.array(pts)
    ax.scatter(a[:, 0], a[:, 1], s=s, color=color, alpha=alpha, edgecolor="#cfe3f2", linewidth=0.35)
    return a


fits = {  # simple OLS fits from the original analysis (R² as reported)
    "age": (1736.5, -4.01, "R² = 0.2%"),
    "rem": (-65.69, 34.19, "R² = 38.0%"),
    "spend": (-75.05, 33.06, "R² = 45.2%"),
}
for key, xlabel, xr, fname in [("age", "Age (years)", (15, 74), "simple-age.png"),
                               ("rem", "Remuneration (k£)", (8, 116), "simple-remuneration.png"),
                               ("spend", "Spending Score", (-3, 103), "simple-spending.png")]:
    f, ax = fig(*S3)
    scatter_pts(ax, sc["simple_" + key], s=11)
    a, b, lab = fits[key]
    xs = np.linspace(*xr, 50)
    ax.plot(xs, a + b * xs, color=CORAL, lw=2.4)
    ax.set_xlim(*xr); ax.set_ylim(-250, 7300)
    thousands(ax)
    ax.set_xlabel(xlabel); ax.set_ylabel("Loyalty Points")
    ax.text(0.04, 0.95, lab, transform=ax.transAxes, color=CORAL, fontsize=13, weight="bold", va="top")
    f.tight_layout(pad=0.7); save(f, p(fname))

# MLR residuals vs fitted
f, ax = fig(*SF)
scatter_pts(ax, sc["residuals"], s=20)
ax.axhline(0, color=CORAL, lw=2)
ax.set_xlabel("Fitted Loyalty Points (MLR prediction)")
ax.set_ylabel("Residual (observed − predicted)")
thousands(ax); thousands(ax, "x")
ax.set_ylim(-1800, 2300)
ax.annotate("Residuals curve upward at both ends\ninstead of scattering randomly around zero",
            xy=(4250, 1450), xytext=(1850, 1750), color=TEXT, fontsize=12, ha="center", va="center",
            arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.1))
ax.annotate("", xy=(-850, 950), xytext=(1000, 1580), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.1))
f.tight_layout(pad=0.8); save(f, p("mlr-residuals.png"))

# Partial regression plots
for key, slope, xlabel, fname in [("partial_rem", 33.98, "Remuneration | other predictors", "mlr-partial-remuneration.png"),
                                  ("partial_spend", 32.89, "Spending Score | other predictors", "mlr-partial-spending.png")]:
    f, ax = fig(*S2)
    a = scatter_pts(ax, sc[key], s=15)
    xs = np.linspace(a[:, 0].min() - 4, a[:, 0].max() + 4, 50)
    ax.plot(xs, slope * xs, color=CORAL, lw=2.4)
    ax.set_xlabel(xlabel); ax.set_ylabel("Loyalty Points | other predictors")
    thousands(ax)
    ax.text(0.04, 0.95, f"slope ≈ {slope:.1f} points per unit", transform=ax.transAxes, color=CORAL,
            fontsize=12, weight="semibold", va="top")
    f.tight_layout(pad=0.8); save(f, p(fname))

# Decision tree (depth 0–3 of the pruned tree, values read from the fitted model plot)
nodes = {
    "r": ("Spending Score ≤ 82.5", 1600, 1556.5),
    "L": ("Spending Score ≤ 41.5", 1397, 1278.2),
    "R": ("Remuneration ≤ 43.9", 203, 3472.2),
    "LL": ("Spending Score ≤ 15.5", 547, 717.9),
    "LR": ("Remuneration ≤ 57.0", 850, 1638.7),
    "RL": ("Remuneration ≤ 29.1", 56, 1182.2),
    "RR": ("Remuneration ≤ 68.5", 147, 4344.5),
    "LLL": ("Remuneration ≤ 68.9", 236, 309.9),
    "LLR": ("Remuneration ≤ 33.6", 311, 1027.5),
    "LRL": ("Remuneration ≤ 38.1", 725, 1322.5),
    "LRR": ("Remuneration ≤ 91.4", 125, 3473.0),
    "RLL": ("Remuneration ≤ 17.6", 50, 1127.7),
    "RLR": ("Leaf", 6, 1637),
    "RRL": ("Spending Score ≤ 85.0", 66, 3684.4),
    "RRR": ("Remuneration ≤ 88.6", 81, 4882.4),
}
order = {0: ["r"], 1: ["L", "R"], 2: ["LL", "LR", "RL", "RR"], 3: ["LLL", "LLR", "LRL", "LRR", "RLL", "RLR", "RRL", "RRR"]}
tree_cmap = LinearSegmentedColormap.from_list("tv", ["#0f4a3b", "#7a5a3c", "#e8623f"])
W, Hh = 1180, 600
f, ax = fig(W, Hh)
ax.set_xlim(0, W); ax.set_ylim(Hh, 0); ax.axis("off")
pos = {}
ys = {0: 60, 1: 190, 2: 330, 3: 480}
bw = {0: 236, 1: 226, 2: 206, 3: 138}
bh = {0: 78, 1: 78, 2: 78, 3: 84}
for lvl, keys in order.items():
    n = len(keys)
    for i, k in enumerate(keys):
        pos[k] = ((i + 0.5) * W / n, ys[lvl])
# edges
for k, (x, y) in pos.items():
    for side, child in (("≤ yes", k + "L"), ("> no", k + "R")) if k != "r" else (("≤ yes", "L"), ("> no", "R")):
        if child in pos:
            cx, cy = pos[child]
            lvl = len(k) if k != "r" else 0
            ax.plot([x, cx], [y + bh[lvl] / 2, cy - bh[lvl + 1] / 2], color=FRAME, lw=1.2, zorder=1)
            mx, my = (x + cx) / 2, (y + bh[lvl] / 2 + cy - bh[lvl + 1] / 2) / 2
            ax.text(mx + (-8 if cx < x else 8), my, side, ha="right" if cx < x else "left", va="center",
                    fontsize=10.5, color=MUTED)
vmax = 4900
for k, (x, y) in pos.items():
    lvl = 0 if k == "r" else len(k)
    rule, n, val = nodes[k]
    c = tree_cmap(min(val / vmax, 1))
    w_, h_ = bw[lvl], bh[lvl]
    ax.add_patch(FancyBboxPatch((x - w_ / 2, y - h_ / 2), w_, h_, boxstyle="round,pad=0,rounding_size=7",
                                fc=c, ec=CORAL if k == "r" else "#cfe0d5", lw=2 if k == "r" else 0.9, zorder=2))
    fs = 12.5 if lvl < 3 else 10.8
    if lvl < 3:
        ax.text(x, y - 14, rule, ha="center", va="center", fontsize=fs, weight="bold", color=TEXT, zorder=3)
        ax.text(x, y + 13, f"n = {n:,}   ·   mean {val:,.0f} pts", ha="center", va="center", fontsize=11,
                color=TEXT, zorder=3)
    else:
        lab = rule if rule != "Leaf" else "Terminal leaf"
        ax.text(x, y - 22, lab.replace("Remuneration split", "Rem. split").replace("Remuneration", "Rem.").replace("Spending Score", "Spend"),
                ha="center", va="center", fontsize=fs, weight="bold", color=TEXT, zorder=3)
        ax.text(x, y + 2, f"n = {n}", ha="center", va="center", fontsize=10.8, color=TEXT, zorder=3)
        ax.text(x, y + 22, f"≈ {val:,.0f} pts", ha="center", va="center", fontsize=11.5, weight="semibold",
                color=TEXT, zorder=3)
# colour key
for i, v in enumerate(np.linspace(0, vmax, 50)):
    ax.add_patch(Rectangle((W - 220 + i * 4, 30), 4, 12, color=tree_cmap(v / vmax), lw=0))
ax.text(W - 220, 48, "lower", fontsize=10.5, color=MUTED, va="top")
ax.text(W - 20, 48, "higher", fontsize=10.5, color=MUTED, va="top", ha="right")
ax.text(W - 20, 8, "Node colour · mean Loyalty Points", fontsize=10.5, color=MUTED, ha="right", va="top")
ax.text(20, 14, "Training set · 1,600 customers", fontsize=10.5, color=MUTED, va="top")
ax.text(20, 34, "Left branch = condition true (≤)", fontsize=10.5, color=MUTED, va="top")
ax.text(W / 2, Hh - 16, "Deeper branches continue below this level; the plot shows the first four levels of the pruned tree.",
        ha="center", fontsize=10.5, color=MUTED)
f.subplots_adjust(0, 0, 1, 1); save(f, p("decision-tree.png"))

# Feature importance & drop in R²  (horizontal bars, values read from the original charts)
for vals, xlabel, fname, fmt in [([0.492, 0.508], "Feature importance (share of total)", "tree-feature-importance.png", "{:.2f}"),
                                 ([0.222, 0.538], "Drop in test R² when the feature is removed", "tree-r2-drop.png", "{:.2f}")]:
    f, ax = fig(560, 300)
    labels = ["Remuneration", "Spending Score"]
    ax.barh(labels, vals, color=[BLUE, CORAL if vals[1] > vals[0] else BLUE], height=0.5)
    for i, v in enumerate(vals):
        ax.text(v + 0.012, i, fmt.format(v), va="center", fontsize=13, weight="bold", color=TEXT)
    ax.set_xlim(0, 0.68); ax.grid(axis="y", visible=False)
    ax.set_xlabel(xlabel)
    f.tight_layout(pad=0.8); save(f, p(fname))

# ---------------------------------------------------------------- 04 · segmentation
ks = np.arange(2, 11)
inertia = [2655, 1620, 1044, 584, 494, 409, 351, 293, 267]
sil = [0.363, 0.470, 0.511, 0.582, 0.564, 0.548, 0.527, 0.472, 0.465]
for vals, ylabel, fname, note in [(inertia, "Inertia (within-cluster SS)", "kmeans-elbow.png", "Curve flattens after K = 5"),
                                  (sil, "Silhouette score", "kmeans-silhouette.png", "Highest score at K = 5")]:
    f, ax = fig(*S2)
    ax.plot(ks, vals, color=BLUE, lw=2.2, marker="o", ms=7, mfc=BLUE, mec="#cfe3f2", mew=0.8)
    ax.axvline(5, color=CORAL, lw=1.6, ls=(0, (5, 3)))
    ax.plot([5], [vals[3]], marker="o", ms=12, mfc=CORAL, mec=TEXT, mew=1.2, zorder=5)
    ax.set_xticks(ks); ax.set_xlabel("Number of clusters (K)"); ax.set_ylabel(ylabel)
    if fname == "kmeans-elbow.png":
        thousands(ax); ax.set_ylim(0, 2900)
        tag(ax, 5.25, 1150, note)
    else:
        ax.set_ylim(0.33, 0.62)
        tag(ax, 5.25, 0.598, note)
    f.tight_layout(pad=0.8); save(f, p(fname))

# Joint distribution of the two clustering inputs (scatter + marginal histograms from the exact counts)
allpts = np.array([pt for k in km for pt in km[k]])
f = plt.figure(figsize=(1180 / 100, 560 / 100), dpi=100)
gs = f.add_gridspec(2, 2, width_ratios=[5, 1.1], height_ratios=[1.1, 5], wspace=0.04, hspace=0.04,
                    left=0.07, right=0.98, top=0.97, bottom=0.11)
axm = f.add_subplot(gs[1, 0]); axt = f.add_subplot(gs[0, 0], sharex=axm); axr = f.add_subplot(gs[1, 1], sharey=axm)
axm.scatter(allpts[:, 0], allpts[:, 1], s=34, color=BLUE, alpha=0.9, edgecolor="#cfe3f2", linewidth=0.4)
axm.set_xlabel("Remuneration (k£)"); axm.set_ylabel("Spending Score")
axm.set_xlim(8, 116); axm.set_ylim(-4, 104)
w = (112.34 - 12.3) / 9
axt.bar([12.3 + w * i for i in range(10)], [240, 250, 310, 370, 270, 300, 170, 30, 40, 20], width=w * 0.92, color=BLUE)
axr.barh([1 + 14 * i for i in range(8)], [140, 250, 200, 440, 370, 270, 240, 90], height=14 * 0.92, color=BLUE)
for a in (axt, axr):
    a.grid(False)
    for s in a.spines.values():
        s.set_visible(False)
    a.tick_params(labelbottom=False, labelleft=False, length=0)
axt.set_yticks([]); axr.set_xticks([])
save(f, p("segmentation-joint.png"))

# K-Means result
f, ax = fig(1180, 620)
mapping = {"premium": "Premium", "core": "Core", "under": "Under-Engaged", "budget": "Budget-Conscious",
           "emerging": "Emerging High-Value"}
centres = {}
for k, name in mapping.items():
    a = np.array(km[k])
    ax.scatter(a[:, 0], a[:, 1], s=(a[:, 2] * 1.45) ** 2 * 3.1, color=SEGMENTS[name], alpha=0.88,
               edgecolor=BG, linewidth=0.6, label=name)
    centres[name] = a[:, :2].mean(0)
lab_pos = {"Premium": (88, 101.5), "Core": (44, 64.5), "Under-Engaged": (88, -2.5),
           "Budget-Conscious": (22, -2.5), "Emerging High-Value": (22, 104)}
for name, (x, y) in lab_pos.items():
    ax.text(x, y, name, ha="center", va="center", fontsize=13, weight="bold", color=SEGMENTS[name])
ax.set_xlim(8, 116); ax.set_ylim(-7, 108)
ax.set_xlabel("Remuneration (k£)"); ax.set_ylabel("Spending Score")
ax.text(0.995, 0.5, "Marker size = Loyalty Points", transform=ax.transAxes, rotation=90, ha="right",
        va="center", fontsize=10.5, color=MUTED)
f.tight_layout(pad=0.8); save(f, p("kmeans-segments.png"))

# ---------------------------------------------------------------- 05 · NLP
edges = np.array(nlp["edges"]); cen = (edges[:-1] + edges[1:]) / 2; wd = edges[1] - edges[0]
f, ax = fig(*S2)
ax.bar(cen, nlp["polarity"], width=wd * 0.96, color=BLUE, alpha=0.85, label="TextBlob Polarity")
ax.bar(cen, nlp["compound"], width=wd * 0.96, color=CORAL, alpha=0.55, label="VADER Compound")
ax.axvline(0.20, color=BLUE_LIGHT, lw=1.6, ls=(0, (4, 3)))
ax.axvline(0.87, color=CORAL_SOFT, lw=1.6, ls=(0, (4, 3)))
tag(ax, 0.17, 0.43, "median 0.20", color=BLUE_LIGHT, ha="right", size=10.5)
tag(ax, 0.84, 0.56, "median 0.87", color=CORAL_SOFT, ha="right", size=10.5)
ax.set_xlim(-1.05, 1.05); ax.set_ylim(0, 0.6)
ax.set_xlabel("Sentiment score (−1 negative → +1 positive)"); ax.set_ylabel("Share of reviews")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.grid(axis="x", visible=False)
ax.legend(loc="upper left")
f.tight_layout(pad=0.8); save(f, p("nlp-distribution.png"))

f, ax = fig(*S2)
stats = {"TextBlob Polarity": dict(med=0.20, q1=0.07, q3=0.40, whislo=-0.411, whishi=0.88, color=BLUE, y=1),
         "VADER Compound": dict(med=0.87, q1=0.64, q3=0.95, whislo=0.177, whishi=1.0, color=CORAL, y=0)}
bxp = []
for lab, s in stats.items():
    bxp.append(dict(label=lab, med=s["med"], q1=s["q1"], q3=s["q3"], whislo=s["whislo"], whishi=s["whishi"], fliers=[]))
b = ax.bxp(bxp, positions=[1, 0], orientation="horizontal", widths=0.42, patch_artist=True, showfliers=False)
for patch, s in zip(b["boxes"], stats.values()):
    patch.set(facecolor=s["color"], alpha=0.9, edgecolor=TEXT, linewidth=1)
for el in b["whiskers"] + b["caps"]:
    el.set(color=TEXT, lw=1.2)
for m in b["medians"]:
    m.set(color=TEXT, lw=2.4)
# outliers: positions read from the original boxplot (rings)
rng = np.random.default_rng(3)
for lab, yv, key in [("TextBlob Polarity", 1, "polarity"), ("VADER Compound", 0, "compound")]:
    s = stats[lab]
    xs = []
    for a_, b_ in box[key]["dark_groups"]:
        lo, hi = min(a_, b_), max(a_, b_)
        if hi < s["whislo"] - 0.005 or lo > s["whishi"] + 0.005:
            xs.extend(np.arange(lo, hi + 1e-6, 0.012) if hi - lo > 0.012 else [(lo + hi) / 2])
    xs = np.array(xs)
    ax.scatter(xs, np.full(len(xs), yv) + rng.uniform(-0.07, 0.07, len(xs)), s=16, facecolor="none",
               edgecolor=s["color"], linewidth=0.9, alpha=0.8)
for lab, s in stats.items():
    ax.text(s["med"], s["y"] + 0.33, f"median {s['med']:.2f}", ha="center", fontsize=11, weight="semibold",
            color=BLUE_LIGHT if s["color"] == BLUE else CORAL_SOFT)
ax.set_xlim(-1.08, 1.08); ax.set_ylim(-0.6, 1.6)
ax.set_xlabel("Sentiment score (−1 negative → +1 positive)")
ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", length=0)
f.tight_layout(pad=0.8); save(f, p("nlp-boxplot.png"))
print("done", sorted(os.listdir(OUT)))

# Segment profiles: population share vs mean Loyalty Points (from the segment summary table)
seg = [("Core", 38.70, 1420), ("Premium", 17.80, 3988), ("Under-Engaged", 16.50, 912),
       ("Budget-Conscious", 13.55, 275), ("Emerging High-Value", 13.45, 972)]
f, (a1, a2) = plt.subplots(1, 2, figsize=(11.8, 3.9), dpi=100, sharey=True, gridspec_kw=dict(wspace=0.08))
names_ = [s[0] for s in seg][::-1]
cols_ = [SEGMENTS[n] for n in names_]
a1.barh(names_, [s[1] for s in seg][::-1], color=cols_, height=0.6)
a2.barh(names_, [s[2] for s in seg][::-1], color=cols_, height=0.6)
for i, n in enumerate(names_):
    sh = dict((s[0], s) for s in seg)[n]
    a1.text(sh[1] + 0.8, i, f"{sh[1]:.1f}%", va="center", fontsize=12, weight="semibold", color=TEXT)
    a2.text(sh[2] + 60, i, f"{sh[2]:,}", va="center", fontsize=12, weight="semibold", color=TEXT)
a1.set_xlim(0, 46); a2.set_xlim(0, 4700)
a1.set_title("Share of the 2,000 customers", loc="left", fontsize=12.5)
a2.set_title("Mean Loyalty Points", loc="left", fontsize=12.5)
for a in (a1, a2):
    a.grid(axis="y", visible=False); a.tick_params(axis="y", length=0)
a1.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%")); thousands(a2, "x")
for lab in a1.get_yticklabels():
    lab.set_fontsize(12); lab.set_color(SEGMENTS[lab.get_text()]); lab.set_fontweight("semibold")
f.subplots_adjust(left=0.165, right=0.98, top=0.9, bottom=0.1)
save(f, p("segment-profiles.png"))
