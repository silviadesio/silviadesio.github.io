"""Shared chart style for the Turtle Games case study.

Modelled on the Elbow / Silhouette panels: deep-green canvas, light frame,
subtle grid, steel-blue data marks. Coral is reserved for the element that
carries the conclusion (mean line, selected K, fitted line, key cells).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import glob, os

for f in glob.glob(os.path.join(os.path.dirname(__file__), "fonts", "*.ttf")):
    fm.fontManager.addfont(f)

BG = "#082c23"        # chart canvas = card background
GRID = "#2c5143"
FRAME = "#9fb5a8"
TEXT = "#eef1ea"
MUTED = "#b9c8be"
BLUE = "#2f86c9"      # primary series (reference: matplotlib tab:blue, slightly lifted)
BLUE_LIGHT = "#8fc3ea"
CORAL = "#ff6d4a"
CORAL_SOFT = "#ffb39f"
SAND = "#f2d04b"

SEGMENTS = {  # name: colour (hue kept from the original viridis legend, lifted for a dark canvas)
    "Premium": "#b98cf5",
    "Core": "#f2d04b",
    "Under-Engaged": "#2ec4b6",
    "Budget-Conscious": "#5b8def",
    "Emerging High-Value": "#7bd389",
}

DPI = 220  # export resolution (≈2.2× for sharp rendering on 1920px screens)

plt.rcParams.update({
    "font.family": "DMSansStatic",
    "font.size": 11.5,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "axes.edgecolor": FRAME,
    "axes.linewidth": 0.9,
    "axes.labelcolor": TEXT,
    "axes.labelsize": 12,
    "axes.labelpad": 7,
    "axes.titlesize": 13,
    "axes.titleweight": "semibold",
    "axes.titlecolor": TEXT,
    "axes.titlepad": 10,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelcolor": TEXT,
    "ytick.labelcolor": TEXT,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "xtick.major.size": 4,
    "ytick.major.size": 4,
    "legend.frameon": False,
    "legend.fontsize": 11,
    "legend.labelcolor": TEXT,
    "text.color": TEXT,
})


def fig(w_px, h_px, **kw):
    """Figure sized in CSS pixels (100 px = 1 in)."""
    return plt.subplots(figsize=(w_px / 100, h_px / 100), dpi=100, **kw)


def save(f, path):
    f.savefig(path, dpi=DPI, facecolor=BG)
    plt.close(f)


def thousands(ax, axis="y"):
    from matplotlib.ticker import FuncFormatter
    fmt = FuncFormatter(lambda v, _: f"{v:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)
