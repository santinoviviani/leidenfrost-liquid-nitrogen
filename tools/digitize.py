"""Digitize curves from the original report figures.

The raw measurements of this experiment were not preserved. To be able to
compare the new cooling simulation against the experiment, the curves were
extracted from the report figures by colour masking.

Method
------
1. Axis calibration from the pixel positions of the major grid lines
   (detected automatically, values hard-coded below).
2. For every pixel column inside the plot area, take the median row of the
   pixels whose colour matches the curve.
3. Convert pixel coordinates to data coordinates (linear or log axes).

Limitations
-----------
* Resolution is limited by the image: ~0.2 s and ~0.4 K for T(t), and about
  0.5 % of a decade on the log-log heat-flux plot.
* Where a curve is multivalued (the noisy region at large dT in the heat-flux
  plot) the column median keeps only one value per column, so fast spikes are
  smoothed out.
* Where two curves overlap, the hidden one has gaps.

Usage
-----
    python tools/digitize.py <folder with the original figures> <output folder>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(int)


def mask_color(img, color):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    if color == "blue":
        return (b > 180) & (r < 80) & (g < 80)
    if color == "red":
        return (r > 180) & (g < 80) & (b < 80)
    if color == "black":
        return img.sum(axis=2) < 120
    raise ValueError(color)


def trace(mask, x_range, y_range, exclude=()):
    """Median row of the masked pixels for each column inside the plot box."""
    m = mask.copy()
    for (r0, r1, c0, c1) in exclude:
        m[r0:r1, c0:c1] = False
    cols, rows = [], []
    for c in range(x_range[0], x_range[1]):
        r = np.nonzero(m[y_range[0]:y_range[1], c])[0]
        if r.size:
            cols.append(c)
            rows.append(np.median(r) + y_range[0])
    return np.array(cols, float), np.array(rows, float)


def lin(p, p0, p1, v0, v1):
    return v0 + (p - p0) * (v1 - v0) / (p1 - p0)


def log(p, p0, p1, v0, v1):
    return 10 ** lin(p, p0, p1, np.log10(v0), np.log10(v1))


def digitize_temperature(src):
    """temperature_and_derivative.png: one run, T(t) in blue (left axis)."""
    img = load(src)
    # Plot box (frame) and grid lines: t = 0 s -> col 104, t = 140 s -> col 1030
    # T = 300 K -> row 25, T = 125 K -> row 497
    cols, rows = trace(mask_color(img, "blue"), (86, 1102), (11, 511),
                       exclude=[(15, 75, 460, 730)])          # legend box
    t = lin(cols, 104, 1030, 0, 140)
    T = lin(rows, 25, 497, 300, 125)
    return np.column_stack([t, T])


def digitize_heat_flux(src):
    """surface_film_comparison.png: log-log heat flux vs dT for 3 surfaces."""
    img = load(src)
    # dT = 1, 10, 100 K -> cols 310.5, 722.5, 1134.5
    # q = 1e5, 1e2 W/m2 -> rows 21, 821
    legend = [(30, 150, 120, 605)]
    out = {}
    for name, color in [("film_1_layer", "blue"), ("film_3_layers", "red"),
                        ("natural_average", "black")]:
        cols, rows = trace(mask_color(img, color), (116, 1298), (23, 820),
                           exclude=legend)
        dT = log(cols, 310.5, 1134.5, 1, 100)
        q = log(rows, 21, 821, 1e5, 1e2)
        out[name] = np.column_stack([dT, q])
    return out


def digitize_average_full_range(src):
    """heat_flux_stages.png, right panel: averaged curve down to dT = 1e-3 K.

    Black curve drawn over the coloured regime shading.
    dT = 1e-3, 1e2 K -> cols 717, 1287 ; q = 1e5, 1e0 W/m2 -> rows 20, 464
    """
    img = load(src)
    cols, rows = trace(mask_color(img, "black"), (719, 1330), (22, 462))
    dT = log(cols, 717, 1287, 1e-3, 1e2)
    q = log(rows, 20, 464, 1e5, 1e0)
    return np.column_stack([dT, q])


def main(src_dir, out_dir):
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    note = "# Digitized from a figure of the original report (raw data not available).\n"

    T = digitize_temperature(src_dir / "temperature_and_derivative.png")
    np.savetxt(out_dir / "temperature_vs_time_single_run.csv", T, delimiter=",",
               fmt="%.3f", header=note + "time_s,temperature_K", comments="")

    for name, arr in digitize_heat_flux(src_dir / "surface_film_comparison.png").items():
        np.savetxt(out_dir / f"heat_flux_{name}.csv", arr, delimiter=",",
                   fmt="%.5g", header=note + "deltaT_K,heat_flux_W_per_m2", comments="")
    arr = digitize_average_full_range(src_dir / "heat_flux_stages.png")
    np.savetxt(out_dir / "heat_flux_natural_average_full_range.csv", arr, delimiter=",",
               fmt="%.5g", header=note + "deltaT_K,heat_flux_W_per_m2", comments="")
    print("written to", out_dir)


if __name__ == "__main__":
    main(*sys.argv[1:3])
