"""Build notebooks/simulation.ipynb from the cells below (run once, then execute)."""
import nbformat as nbf

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
md("""# Leidenfrost cooling: model vs. measurements

This notebook was added in 2026 and is **not part of the original 2024 experiment**.
It compares the measured boiling curve of copper in liquid nitrogen with a model built
from standard boiling correlations, and uses the model to understand two features of the
data: the low measured peak heat flux and the effect of the plastic coating.

**Data.** The raw measurements were not preserved. All measured curves here were
digitized from the figures of the original report (`tools/digitize.py`), so their
precision is limited by the image resolution.

The model lives in [`src/cooling_model.py`](../src/cooling_model.py)."""),
code("""import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
from cooling_model import BoilingCurve, copper_cp, simulate_cooling, apparent_heat_flux

FIG = ROOT / "figures"
DATA = ROOT / "data" / "digitized"

# Colours: validated categorical palette (identity of each surface condition);
# the model is drawn in the text colour so it never competes with the data.
C_BARE, C_1L, C_3L, C_MODEL, C_MUTED = "#257de0", "#f47230", "#00b894", "#191919", "#666666"
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "font.size": 11,
    "axes.edgecolor": C_MUTED, "axes.labelcolor": C_MODEL, "xtick.color": C_MUTED,
    "ytick.color": C_MUTED, "axes.grid": True, "grid.color": "#e6e6e6",
    "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 2, "legend.frameon": False,
})

def load(name):
    return np.loadtxt(DATA / name, delimiter=",", skiprows=2)

bare = load("heat_flux_natural_average.csv")
one_layer = load("heat_flux_film_1_layer.csv")
three_layers = load("heat_flux_film_3_layers.csv")
run = load("temperature_vs_time_single_run.csv")"""),
md("""## 1. Measured boiling curves

The heat flux is $\\dot Q/A = -\\frac{n C_p(T)}{A}\\frac{dT}{dt}$, computed in the original
analysis. Reading the averaged curve of the bare surface:"""),
code("""def local_extremum(d, lo, hi, fn):
    m = (d[:, 0] > lo) & (d[:, 0] < hi)
    i = fn(d[m, 1])
    return d[m][i]

peak = local_extremum(bare, 15, 35, np.argmax)
leid = local_extremum(bare, 25, 80, np.argmin)
print(f"Peak heat flux     : q = {peak[1]:.3g} W/m2 at dT = {peak[0]:.0f} K")
print(f"Leidenfrost point  : q = {leid[1]:.3g} W/m2 at dT = {leid[0]:.0f} K")

for lo, hi in [(30, 60), (60, 100)]:
    med = lambda d: np.median(d[(d[:, 0] > lo) & (d[:, 0] < hi), 1])
    print(f"dT {lo}-{hi} K: coated / bare = {med(one_layer)/med(bare):.1f} (1 layer), "
          f"{med(three_layers)/med(bare):.1f} (3 layers)")"""),
code("""fig, ax = plt.subplots(figsize=(8, 5))
ax.loglog(bare[:, 0], bare[:, 1], color=C_BARE, label="Bare copper (average of 8 runs)")
ax.loglog(one_layer[:, 0], one_layer[:, 1], color=C_1L, label="1 layer of plastic film")
ax.loglog(three_layers[:, 0], three_layers[:, 1], color=C_3L, label="3 layers of plastic film")
ax.annotate("Leidenfrost point", xy=leid, xytext=(leid[0] * 0.25, leid[1] * 0.45),
            arrowprops=dict(arrowstyle="-", color=C_MUTED), color=C_MODEL)
ax.annotate("peak heat flux", xy=peak, xytext=(peak[0] * 0.15, peak[1] * 1.9),
            arrowprops=dict(arrowstyle="-", color=C_MUTED), color=C_MODEL)
ax.set_xlabel("ΔT = T − T$_{sat}$ (K)")
ax.set_ylabel("Heat flux $\\\\dot Q/A$ (W/m²)")
ax.set_title("Measured boiling curves (digitized from the report)", loc="left")
ax.set_xlim(0.3, 250); ax.set_ylim(80, 6e4)
ax.legend(loc="lower right")
fig.tight_layout(); fig.savefig(FIG / "measured_boiling_curves.png")"""),
md("""## 2. Boiling-curve model

The model (Rohsenow for nucleate boiling, Zuber for the peak and minimum heat flux,
Bromley for film boiling, plus radiation) needs the cylinder diameter $D$, which the
report does not give. Film boiling depends on it only as $D^{-1/4}$, so we show a band
for $D$ = 1–4 cm."""),
code("""curves = {D: BoilingCurve(D=D) for D in (0.01, 0.02, 0.04)}
ref = curves[0.02]
print(f"Peak heat flux (Zuber)    : {ref.q_max:.3g} W/m2 at dT = {ref.dT_max:.1f} K")
print(f"Minimum heat flux (Zuber) : {ref.q_min:.3g} W/m2 at dT = "
      + ", ".join(f"{c.dT_min:.0f} K (D={D*100:.0f} cm)" for D, c in curves.items()))
print(f"Radiation at dT = 220 K   : {ref.radiation(220):.0f} W/m2 (emissivity 0.1); "
      f"black body: {ref.radiation(220)/ref.emissivity:.0f} W/m2")

dT = np.logspace(np.log10(0.3), np.log10(225), 400)
fig, ax = plt.subplots(figsize=(8, 5))
qs = np.array([[c.q(x) for x in dT] for c in curves.values()])
ax.fill_between(dT, qs.min(0), qs.max(0), color=C_MODEL, alpha=0.12, lw=0,
                label="Model, D = 1–4 cm")
ax.loglog(dT, qs[1], color=C_MODEL, ls="--", lw=1.5, label="Model, D = 2 cm")
ax.loglog(bare[:, 0], bare[:, 1], color=C_BARE, label="Measured, bare copper")
ax.set_xlabel("ΔT = T − T$_{sat}$ (K)")
ax.set_ylabel("Heat flux $\\\\dot Q/A$ (W/m²)")
ax.set_title("Boiling curve: correlations vs. measurement", loc="left")
ax.set_xlim(0.3, 250); ax.set_ylim(80, 3e5)
ax.legend(loc="lower right")
fig.tight_layout(); fig.savefig(FIG / "model_vs_measured_boiling_curve.png")

m = (bare[:, 0] > 100) & (bare[:, 0] < 200)
ratio = np.median(bare[m, 1] / np.array([ref.film(x) for x in bare[m, 0]]))
print(f"Film boiling, dT 100-200 K: measured / model (D = 2 cm) = {ratio:.2f}")"""),
md("""**Reading.** In the film-boiling range (ΔT ≳ 100 K) the measurement and the
correlations agree within a factor of ~1.5, with no free parameters. Radiation is
negligible. The disagreements are at lower ΔT: the measured minimum sits at a lower ΔT
and heat flux than Zuber's hydrodynamic estimate (a known limitation of that
correlation on real surfaces), and the measured peak is about **15 times lower** than the
predicted peak heat flux. Section 4 looks at how much of that gap the analysis itself
can create."""),
md("""## 3. Cooling curve of a single run

To integrate $n C_p(T)\\,dT/dt = -A\\,q(\\Delta T)$ we need the thermal mass per unit area
$n/A$, which is not in the report. We infer it from the data: in the film-boiling part of
the single run (60–100 s) the cooling rate is −0.65 K/s, while the averaged curve gives
$q$ at the same ΔT. Since these come from different runs, the value is approximate."""),
code("""m_t = (run[:, 0] > 60) & (run[:, 0] < 100)
slope, _ = np.polyfit(run[m_t, 0], run[m_t, 1], 1)
T_mid = run[m_t, 1].mean()
m_q = (bare[:, 0] > run[m_t, 1].min() - 77.36) & (bare[:, 0] < run[m_t, 1].max() - 77.36)
q_mid = np.median(bare[m_q, 1])
n_per_area = q_mid / (copper_cp(T_mid) * -slope)
print(f"dT/dt = {slope:.2f} K/s at T ~ {T_mid:.0f} K, q = {q_mid:.3g} W/m2")
print(f"=> n/A ~ {n_per_area:.0f} mol/m2  (copper mass per area ~ {n_per_area*0.06355:.0f} kg/m2)")

t_sim, T_sim = simulate_cooling(ref, n_per_area, T0=run[0, 1], t_end=400)
t_sim = t_sim + run[0, 0]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(run[:, 0], run[:, 1], color=C_BARE, label="Measured (one run, digitized)")
ax.plot(t_sim, T_sim, color=C_MODEL, ls="--", lw=1.5, label="Model, D = 2 cm")
ax.axhline(ref.n2.T_sat, color=C_MUTED, lw=1, ls=":")
ax.text(2, ref.n2.T_sat + 3, "liquid nitrogen, 77 K", color=C_MUTED, fontsize=9)
ax.set_xlabel("Time (s)"); ax.set_ylabel("Temperature (K)")
ax.set_title("Cooling of the copper cylinder", loc="left")
ax.legend(loc="upper right")
fig.tight_layout(); fig.savefig(FIG / "model_vs_measured_cooling.png")

for T_ in (250, 200, 170):
    print(f"T = {T_} K reached at t = {np.interp(-T_, -run[:,1], run[:,0]):.0f} s (measured), "
          f"{np.interp(-T_, -T_sim, t_sim):.0f} s (model)")"""),
md("""**Reading.** Apart from the first ~15 s, where this run cools much faster than
either the model or the averaged boiling curve would predict (an initial transient after
immersion), the model follows the film-boiling part of the run within ~10 s: both reach
200 K at ≈ 70 s and 170 K at ≈ 100–110 s. The two diverge after the vapour film
collapses: the model drops to 77 K within a few seconds, while this run keeps cooling
slowly. With the raw data lost we cannot tell whether that is real or a problem with this
particular measurement (for example, the thermocouple losing contact)."""),
md("""## 4. How the analysis flattens the peak

The original analysis smoothed T(t) before differentiating. We apply the same steps to
the *simulated* T(t), where the true heat flux is known, for several smoothing windows.
The sampling rate and smoothing window of the experiment were not recorded, so this
shows the size of the effect rather than reproducing the exact numbers."""),
code("""fig, ax = plt.subplots(figsize=(8, 5))
ax.loglog(dT, qs[1], color=C_MODEL, lw=1.5, ls="--", label="True model heat flux")
shades = ["#b3b3b3", "#7a7a7a", "#3d3d3d"]   # grey ramp: processing steps, not data
for w, col in zip((1, 3, 10), shades):
    Ts, qa = apparent_heat_flux(t_sim, T_sim, n_per_area, window_s=w, sample_dt=0.1)
    keep = Ts - ref.n2.T_sat > 0.3
    ax.loglog(Ts[keep] - ref.n2.T_sat, qa[keep], color=col, lw=1.5,
              label=f"Recovered after {w} s smoothing")
    k = (Ts - ref.n2.T_sat) < 60
    print(f"window {w:>2} s: apparent peak {qa[k].max():.3g} W/m2 "
          f"at dT = {Ts[k][np.argmax(qa[k])] - ref.n2.T_sat:.0f} K")
ax.loglog(bare[:, 0], bare[:, 1], color=C_BARE, label="Measured, bare copper")
ax.set_xlabel("ΔT = T − T$_{sat}$ (K)"); ax.set_ylabel("Heat flux $\\\\dot Q/A$ (W/m²)")
ax.set_title("Smoothing before differentiating lowers and shifts the peak", loc="left")
ax.set_xlim(0.3, 250); ax.set_ylim(80, 3e5)
ax.legend(loc="lower right", fontsize=9)
fig.tight_layout(); fig.savefig(FIG / "smoothing_effect.png")"""),
md("""**Reading.** The transition from film to nucleate boiling takes only a couple of
seconds. A 10 s moving average spreads that event out: the recovered peak falls by a
factor of ~4 and moves from ΔT ≈ 9 K to ≈ 35 K. Smoothing alone does not explain the
full factor of ~15, but it goes in the right direction. Other likely contributions,
not quantified here: the response time of the thermocouple, averaging runs whose
transitions happen at different times, and temperature gradients inside the cylinder
during the fastest cooling, when the lumped model is least accurate.

**Lesson for the measurement:** to capture the peak, sample fast and use a smoothing
window much shorter than the duration of the transition (or fit T(t) locally instead
of using a moving average)."""),
md("""## 5. Why the plastic film speeds up cooling

A simple picture: the coated surface stays wetted (no stable vapour film), and the
coating adds a thermal resistance $R_c$ in series with nucleate boiling:
$\\Delta T_\\text{copper} = \\Delta T_\\text{surface} + R_c\\, q(\\Delta T_\\text{surface})$.
We fit $R_c$ to each coated curve below the point where it falls back to film boiling."""),
code("""from scipy.optimize import minimize_scalar

fits = {}
for name, d, (lo, hi) in [("1 layer", one_layer, (1, 55)), ("3 layers", three_layers, (5, 90))]:
    m = (d[:, 0] > lo) & (d[:, 0] < hi)
    x, y = d[m, 0], d[m, 1]
    cost = lambda lr: np.mean((np.log10([ref.q_coated(xi, 10**lr) for xi in x]) - np.log10(y))**2)
    res = minimize_scalar(cost, bounds=(-5, -1), method="bounded")
    fits[name] = (10**res.x, (lo, hi))
    print(f"{name}: R_c = {10**res.x:.1e} m2K/W, rms error {np.sqrt(res.fun):.2f} decades")

fig, ax = plt.subplots(figsize=(8, 5))
for (name, (R, (lo, hi))), d, col in zip(fits.items(), (one_layer, three_layers), (C_1L, C_3L)):
    ax.loglog(d[:, 0], d[:, 1], color=col,
              label=f"Measured, {name} (fit: R$_c$ = {R*1e3:.1f}×10$^{{-3}}$ m²K/W)")
    xx = np.logspace(np.log10(lo), np.log10(hi), 100)
    ax.loglog(xx, [ref.q_coated(v, R) for v in xx], color=C_MODEL, ls="--", lw=1.5)
ax.loglog(bare[:, 0], bare[:, 1], color=C_BARE, alpha=0.5, label="Measured, bare copper")
ax.plot([], [], color=C_MODEL, ls="--", lw=1.5, label="Model: wetted surface + coating resistance")
ax.set_xlabel("ΔT = T − T$_{sat}$ (K)"); ax.set_ylabel("Heat flux $\\\\dot Q/A$ (W/m²)")
ax.set_title("Coated surfaces: a series thermal resistance explains the rise", loc="left")
ax.set_xlim(0.3, 250); ax.set_ylim(80, 6e4)
ax.legend(loc="lower right", fontsize=9)
fig.tight_layout(); fig.savefig(FIG / "coating_model.png")"""),
md("""**Reading.** For one layer, a single fitted resistance reproduces the measured curve
from ΔT ≈ 1 K up to 55 K within ~20 %. The fitted $R_c ≈ 2\\times10^{-3}$ m²K/W is much
larger than that of a thin polyethylene film alone (~10 µm at k ≈ 0.3 W/m·K gives
~3×10⁻⁵ m²K/W), which suggests that the gas trapped between the film and the copper
dominates the resistance. That is an interpretation, not a measurement. Three layers give
a larger resistance, as expected, but the fit is poorer (~50 %).

The mechanism: the coating keeps the outer surface close to the liquid temperature, so
a vapour film cannot stay stable and the liquid keeps wetting it, even though the copper
underneath is still warm. The steady model does **not** capture the return to film
boiling above ΔT ≈ 65 K (1 layer); that likely depends on the transient contact
temperature when the liquid first touches the coating."""),
md("""## Summary

| Quantity | Measured (digitized) | Model |
|---|---|---|
| Film boiling, ΔT 100–200 K | measured / model ≈ 0.6 | Bromley, D = 2 cm |
| Leidenfrost point | ΔT ≈ 39 K, q ≈ 3×10³ W/m² | ΔT ≈ 73–108 K, q ≈ 8×10³ W/m² (Zuber) |
| Peak heat flux | ≈ 1.1×10⁴ W/m² at ΔT ≈ 21 K | ≈ 1.6×10⁵ W/m² at ΔT ≈ 9 K (Zuber/Rohsenow) |
| Time to cool 297 → 170 K | ≈ 108 s (one run) | ≈ 99 s |
| Coating resistance | — | 2×10⁻³ (1 layer), 4×10⁻³ (3 layers) m²K/W |

Model parameters not measured in the experiment: cylinder diameter (1–4 cm),
Rohsenow constant C_sf = 0.013, emissivity 0.1, and n/A inferred from the data."""),
]

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "notebooks/simulation.ipynb")
print("notebook written")
