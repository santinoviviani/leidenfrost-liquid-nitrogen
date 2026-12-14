"""English versions of the two original-report figures that had Spanish labels.

Built from the digitized curves in data/digitized. The regime shading uses the
same colours and boundaries as the original report figure.
Usage: python tools/english_figures.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

C_TXT, C_MUTED, C_BLUE = "#191919", "#666666", "#257de0"
plt.rcParams.update({"savefig.dpi": 150, "font.size": 11, "axes.edgecolor": C_MUTED,
                     "xtick.color": C_MUTED, "ytick.color": C_MUTED, "axes.grid": True,
                     "grid.color": "#e6e6e6", "axes.spines.top": False,
                     "axes.spines.right": False, "lines.linewidth": 2, "legend.frameon": False})
D = "data/digitized/"
load = lambda f: np.loadtxt(D + f, delimiter=",", skiprows=2)

# --- temperature and its derivative for one run (two panels, no dual axis) ---
run = load("temperature_vs_time_single_run.csv")
t, T = run[:, 0], run[:, 1]
tu = np.arange(t[0], t[-1], 0.5)
Ts = np.convolve(np.interp(tu, t, T), np.ones(5) / 5, "same")[2:-2]
tu = tu[2:-2]
dTdt = np.gradient(Ts, tu)
fig, ax = plt.subplots(2, 1, figsize=(8, 6), sharex=True, gridspec_kw=dict(height_ratios=[2, 1.2]))
ax[0].plot(t, T, color=C_BLUE)
ax[0].set_ylabel("Temperature (K)")
ax[0].set_title("Cooling of the copper cylinder (one run)", loc="left")
ax[1].plot(tu, dTdt, color=C_TXT, lw=1.5)
ax[1].set_ylabel("dT/dt (K/s)")
ax[1].set_xlabel("Time (s)")
i = np.argmin(dTdt[tu > 60]) + np.sum(tu <= 60)
ax[1].annotate("vapour layer collapses", xy=(tu[i], dTdt[i]), xytext=(55, dTdt[i] + 0.3),
               arrowprops=dict(arrowstyle="-", color=C_MUTED), color=C_TXT)
fig.tight_layout()
fig.savefig("figures/temperature_vs_time_en.png")

# --- boiling curve with the regime shading of the original report ---
avg = load("heat_flux_natural_average_full_range.csv")
regions = [("I", 1e-3, 1e-2, "#f9d9f9"), ("II", 1e-2, 1.5, "#ebebb2"), ("III", 1.5, 24, "#ffe3b2"),
           ("IV", 24, 36, "#ffb2b2"), ("V", 36, 50, "#b2b2ff"), ("VI", 50, 250, "#b2d8b2")]
fig, ax = plt.subplots(figsize=(8, 5))
for name, lo, hi, col in regions:
    ax.axvspan(lo, hi, color=col, lw=0)
    ax.text(np.sqrt(lo * hi), 5e4, name, ha="center", color=C_TXT, fontsize=10)
ax.loglog(avg[:, 0], avg[:, 1], color=C_TXT, label="Average of 8 runs, bare copper")
ax.set_xlim(1e-3, 250)
ax.set_ylim(3, 1e5)
ax.grid(False)
ax.set_xlabel("ΔT = T − T$_{sat}$ (K)")
ax.set_ylabel("Heat flux $\\dot Q/A$ (W/m²)")
ax.set_title("Boiling curve and heat-transfer regimes", loc="left")
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig("figures/boiling_regimes_en.png")
print("done")
