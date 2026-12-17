"""Illustrative casting-speed distributions for the Models for Industry page.
Synthetic data only: three strand behaviours compared with a reference shape."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from turtle_chart_style import fig, save, BLUE, CORAL, TEXT, MUTED, GRID
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 60000                                  # samples at constant time step -> histogram = share of time
ref_mu, ref_sd = 2.60, 0.035
def stable():   return rng.normal(2.60, 0.03, N)
def regimes():  k = rng.random(N) < 0.6; return np.where(k, rng.normal(2.45, 0.03, N), rng.normal(2.76, 0.03, N))
def frequent(): # many short adjustments: speed hops between nearby set points every few seconds
    steps = rng.choice([-0.16, -0.08, 0, 0.08, 0.16], size=N // 300, p=[.15, .2, .3, .2, .15])
    return np.repeat(2.60 + steps, 300)[:N] + rng.normal(0, 0.03, N)
cases = [stable(), regimes(), frequent()]
bins = np.arange(2.20, 3.00, 0.01)
x = np.linspace(2.2, 3.0, 400)
ref = np.exp(-0.5 * ((x - ref_mu) / ref_sd) ** 2) / (ref_sd * np.sqrt(2 * np.pi)) * 0.01 * 100

LABELS = {
 "en": dict(t=["Strand A · steady casting", "Strand B · two sustained speeds", "Strand C · frequent short changes"],
            x="Casting speed (m/min)", y="Share of time (%)", ref="Reference shape", within="within reference", flag="flagged"),
 "it": dict(t=["Linea A · colata stabile", "Linea B · due velocità mantenute", "Linea C · cambi brevi e frequenti"],
            x="Velocità di colata (m/min)", y="Quota di tempo (%)", ref="Forma di riferimento", within="nel riferimento", flag="segnalata"),
}
out = sys.argv[1]
for lang, L in LABELS.items():
    f, axes = fig(1240, 400, ncols=3, sharey=True)
    for i, (ax, v) in enumerate(zip(axes, cases)):
        h, _ = np.histogram(v, bins=bins); h = h / h.sum() * 100
        ax.bar(bins[:-1] + 0.005, h, width=0.0095, color=BLUE, alpha=0.9, label=None)
        ax.plot(x, ref, color=CORAL, lw=2, ls="--", label=L["ref"])
        sd = v.std()
        ok = i == 0
        ax.set_title(L["t"][i], loc="left", fontsize=12.5)
        ax.text(0.97, 0.94, (r"$\sigma$" + f" = {sd:.2f} m/min").replace(".", "," if lang == "it" else "."), transform=ax.transAxes, ha="right", va="top", color=TEXT, fontsize=11)
        ax.text(0.97, 0.84, L["within"] if ok else L["flag"], transform=ax.transAxes, ha="right", va="top",
                color=MUTED if ok else CORAL, fontsize=11, fontweight="semibold")
        ax.set_xlim(2.25, 2.95); ax.set_ylim(0, 17)
        ax.yaxis.set_major_locator(plt.MultipleLocator(5)); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda t, _: f"{t:.0f}"))
        ax.set_xlabel(L["x"])
        if lang == "it":
            ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda t, _: f"{t:.1f}".replace(".", ",")))
    axes[0].set_ylabel(L["y"])
    axes[0].legend(loc="upper left")
    f.tight_layout(w_pad=1.6)
    save(f, os.path.join(out, f"casting-speed-{lang}.png"))
    print(lang, [round(c.std(), 3) for c in cases])
