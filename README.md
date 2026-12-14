# Leidenfrost effect in liquid nitrogen

**[Versión en español](README.es.md)**

An experimental study of how a solid copper cylinder cools down in liquid nitrogen (77 K). We measured the cylinder's temperature with a thermocouple and computed the heat flux from its rate of change. From that we reconstructed the **boiling curve** and identified the heat-transfer regimes, including the **Leidenfrost regime**, where an insulating vapour film slows the cooling down. We then studied how covering the surface with plastic film changes the process.

> Lab project, *Laboratorio 4*, B.Sc. in Physics, Universidad de Buenos Aires (FCEN), September 2024.
> Team of two students; I took part in every stage: setup, measurements, analysis and report.
> This repository (2026) reorganizes and extends the original work. See [What is new in this repository](#what-is-new-in-this-repository).

![Measured boiling curves for the bare and coated surfaces](figures/measured_boiling_curves.png)

## In short

- **The phenomenon:** when you drop a warm piece of metal into liquid nitrogen (−196 °C), it cools surprisingly slowly at first. A layer of nitrogen gas forms around it and works like an insulating blanket. This is the *Leidenfrost effect*, the same reason a drop of water skates around on a very hot pan.
- **What we did:** we built a setup to record the temperature of a copper cylinder while it cooled from room temperature down to −196 °C, repeated the measurement 10 times, and turned the data into a map of how fast heat leaves the metal at each temperature.
- **Main finding:** wrapping the metal in thin plastic film made it lose heat **up to 5 times faster** over most of the cooldown, because the plastic stops the gas blanket from forming.
- **What I added in 2026:** a computer model of the process that agrees with the measurements, explains a flaw in how the original data were processed, and comes with tests and documentation.
- **Skills shown:** experimental measurement, data analysis in Python, modelling and simulation, critical review of results, teamwork, technical writing.

## Key results

- **Boiling regimes identified** (film, transition and nucleate boiling, natural convection) on the boiling curve of copper in liquid nitrogen, averaged over **8 repeated runs**.
- **Leidenfrost point** (minimum heat flux, where the vapour film collapses) at **ΔT ≈ 39 K**, with q ≈ 3 × 10³ W/m². **Peak heat flux** at **ΔT ≈ 21 K**, with q ≈ 1.1 × 10⁴ W/m². These values are read from the averaged curve.
- **A thin plastic coating speeds up cooling.** Between ΔT = 30 and 100 K, the heat flux with the coating is **2–6× higher** than with the bare surface: the coating prevents a stable vapour film from forming.
- **Radiation is negligible** in this experiment. Even a perfect black body at 300 K would radiate at most ~460 W/m², about 3 % of the measured heat flux at the start of the cooling.
- **A physical model built from literature correlations** (added in 2026) reproduces the film-boiling regime within a factor of ~1.5 with no fitted parameters. It shows that smoothing the data before differentiating can lower the measured peak heat flux several-fold. It also explains the coating effect as a wetted surface behind a thermal resistance (R ≈ 2 × 10⁻³ m²K/W for one layer, fit within ~20 %).

## Why it matters

Whenever a hot part touches a much colder liquid, a vapour film can form and insulate it. This happens when filling cryogenic tanks and lines (LNG, liquid oxygen and nitrogen), in the chill-down of rocket engines, and when metal parts are quenched in heat treatment. Knowing when this film forms and how to break it is key to designing these processes.

## Experimental setup

![Setup diagram](figures/setup_diagram.png)

- **Sample:** solid copper cylinder, total surface area A = (0.038 ± 0.001) m², hung from a thread and lowered into liquid nitrogen.
- **Thermometry:** type K thermocouple fixed to the cylinder, with its reference junction in an ice-water bath at 273 K.
- **Acquisition:** Agilent digital multimeter, logging the thermocouple voltage (mV) vs. time to a PC, 180 s per run.
- **Runs:** 8 with the bare copper surface, 1 with one layer of plastic film, 1 with three layers.

## Method

1. Thermocouple voltage → temperature, using the calibration polynomial of the type K thermocouple.
2. Smoothing of T(t) with a moving-average filter, so the numerical derivative dT/dt is not dominated by noise.
3. Heat flux per unit area, assuming the cylinder is at a uniform temperature (lumped-capacitance model):

$$\frac{\dot Q}{A} = -\frac{n\,C_p(T)}{A}\,\frac{dT}{dt}$$

4. Heat capacity of copper from an Einstein model with a temperature-dependent Einstein temperature, fitted to experimental data for copper between 77 and 300 K:

$$C_p \simeq 3R\left(\frac{\Theta_E}{T}\right)^2\frac{e^{\Theta_E/T}}{\left(e^{\Theta_E/T}-1\right)^2},\qquad \Theta_E = a\,\Theta_D + bT + c$$

with Θ_D = 315 K, a = 0.77, b = 0.26 and c = 9.17 K.

5. Average of the 8 runs, plotted on a log–log scale against ΔT = T − T_sat (T_sat = 77 K).

All the analysis was done in Python (NumPy, SciPy, Matplotlib) on Google Colab.

## Results

### Cooling curve of a single run

![Temperature and its derivative vs time](figures/temperature_and_derivative.png)

The cylinder cools slowly while it is covered by the vapour film (about −0.7 K/s). When the film collapses, the cooling rate jumps to about −4 K/s. In this particular run the collapse happens at ΔT ≈ 90 K, higher than in the averaged curve below (≈ 39 K), which shows how much individual runs vary.

### Boiling curve and regimes

![Heat flux vs ΔT: individual runs and average with regimes shaded](figures/heat_flux_stages.png)

Following the cooling (from right to left on the plot):

| Regime | Approx. ΔT | What happens |
|---|---|---|
| Film boiling | ≳ 40 K | A continuous vapour film surrounds the cylinder and insulates it. Heat flux decreases slowly as the cylinder cools. |
| Leidenfrost point | ≈ 39 K | Minimum heat flux; the vapour film becomes unstable. |
| Transition boiling | 21–39 K | The film breaks up and the liquid starts touching the surface; heat flux rises quickly. |
| Peak heat flux | ≈ 21 K | Maximum heat removal. |
| Nucleate boiling | a few K – 21 K | Bubbles form at the surface; heat flux falls as ΔT decreases. |
| Natural convection | ≲ a few K | No bubbles; the cylinder approaches the bath temperature. |

### Effect of the surface

![Heat flux vs ΔT for the three surface conditions (original figure)](figures/surface_film_comparison.png)

With one layer of film (blue), the minimum of the bare surface disappears. The heat flux in the 30–100 K range is 5–6× higher, and the peak moves to ΔT ≈ 65 K. With three layers (red), the effect is weaker (about 2×) but in the same direction. Below ΔT ≈ 15 K the bare surface transfers more heat.

The interpretation: plastic is a poor heat conductor, so its outer surface is much colder than the copper. That colder surface cannot sustain the vapour film, so the liquid wets it earlier and boiling becomes efficient while the copper is still warm.

## Simulation: model vs. measurements

The notebook [`notebooks/simulation.ipynb`](notebooks/simulation.ipynb) builds the boiling curve of liquid nitrogen from standard correlations: Rohsenow (nucleate boiling), Zuber (peak and minimum heat flux), Bromley (film boiling) and radiation. Nitrogen properties come from CoolProp. The model is in [`src/cooling_model.py`](src/cooling_model.py) and has tests in [`tests/`](tests/).

**Boiling curve.** In film boiling (ΔT ≳ 100 K) the model and the measurement agree within a factor of ~1.5, with no fitted parameters. At lower ΔT they disagree: the measured peak heat flux is ~15× lower than the predicted 1.6 × 10⁵ W/m².

![Boiling curve: correlations vs. measurement](figures/model_vs_measured_boiling_curve.png)

**Cooling curve.** Integrating the cooling of the copper cylinder reproduces the film-boiling part of a measured run (both reach 200 K at ≈ 70 s and 170 K at ≈ 100–110 s). The thermal mass per unit area, which the report does not give, was inferred from the data.

![Cooling curve: model vs. one measured run](figures/model_vs_measured_cooling.png)

**Why the measured peak is so low.** Applying the original analysis (moving-average smoothing, then differentiating) to the *simulated* cooling curve shows the effect. A 10 s window lowers the recovered peak ~4× and moves it from ΔT ≈ 9 K to ≈ 35 K. Smoothing explains part of the gap. Thermocouple response time and temperature gradients in the cylinder probably explain the rest, but they were not quantified. Practical lesson: to capture fast events, sample fast and keep the smoothing window shorter than the event.

![Effect of smoothing on the recovered heat flux](figures/smoothing_effect.png)

**Why the coating speeds up cooling.** If the coated surface stays wetted and the coating acts as a thermal resistance in series, one fitted resistance (R ≈ 2.1 × 10⁻³ m²K/W) reproduces the 1-layer curve from ΔT ≈ 1 to 55 K within ~20 %. That value is much larger than for the plastic film alone, which suggests the gas trapped between film and copper dominates. This is an interpretation, not a measurement. The model does not capture the return to film boiling above ≈ 65 K.

![Coated surfaces: model with a series thermal resistance](figures/coating_model.png)

## What is new in this repository

The original raw data were not preserved. For this repository I:

- **Digitized** the curves from the report figures ([`tools/digitize.py`](tools/digitize.py)) and saved them in [`data/digitized/`](data/digitized/). Each file says it comes from a figure; precision is limited by the image.
- **Re-checked the physics** with those data, and corrected two interpretations of the original report:
  - The report attributed the high-ΔT stage to **radiation**. A black-body estimate shows radiation is at most ~3 % of the measured flux, so that stage is part of film boiling.
  - The report concluded that the coating **reduced** the heat flux. Its own figure shows the opposite in the Leidenfrost range: the coating increases it by 2–6×.
  - The stage temperatures are now taken from the averaged curve (Leidenfrost point ≈ 39 K) instead of the values in the original text.
- **Built a simulation** of the boiling curve and of the cooling process, compared it with the measurements, and used it to explain the low measured peak and the effect of the coating (see [Simulation](#simulation-model-vs-measurements)).
- **Redrew the main figures in English** from the digitized data.
- **Revised the report** with these corrections: [`report/informe.pdf`](report/informe.pdf) (in Spanish, with an English abstract).

## Skills demonstrated

- **Experimental work:** handling cryogenic liquids, thermocouple thermometry with a reference junction, data logging, repeated runs to average out variability.
- **Data analysis:** smoothing and numerical differentiation of noisy signals, physical modelling (Einstein heat capacity), log–log analysis, averaging across runs, data recovery by digitizing figures.
- **Modelling and simulation:** building a model from engineering correlations, integrating ODEs (SciPy), fitting a parameter, validating against data, and using the model to diagnose a measurement artifact.
- **Software practices:** reusable Python module, unit tests (pytest), reproducible notebook, version control.
- **Experimental design:** changing one variable at a time (the surface condition) to test a hypothesis.
- **Critical review:** re-examining my own earlier conclusions against the data and correcting them openly.
- **Communication and teamwork:** a two-person project, technical report in LaTeX, documentation for a non-specialist audience.

## Repository structure

```
├── README.md / README.es.md
├── report/        revised report (LaTeX + PDF, Spanish with English abstract)
├── figures/       new figures (English) and original report figures (Spanish labels)
├── data/digitized curves extracted from the figures (CSV)
├── tools/         digitize.py, the extraction script
├── src/           cooling_model.py: boiling curve and cooling simulation
├── notebooks/     simulation.ipynb: model vs. measurements
└── tests/         unit tests (python -m pytest)
```

## Limitations

- There are no raw data; every number in this repository comes from curves digitized from the figures.
- The cylinder's surface area is the value reported in 2024; its dimensions could not be measured again.
- The lumped model assumes a uniform temperature inside the cylinder. This is reasonable for copper, but less accurate during the fastest cooling.
- The heat-flux values depend on the smoothing applied before differentiating (quantified in the simulation).
- Model parameters not measured in the experiment: cylinder diameter (1–4 cm explored), Rohsenow constant C_sf = 0.013 and emissivity 0.1.

## References

1. F. L. Curzon, *The Leidenfrost phenomenon*, Am. J. Phys. **46**, 825 (1978).
2. T. W. Listerman, T. A. Boshinski and L. F. Knese, *Cooling by immersion in liquid nitrogen*, Am. J. Phys. **54**, 554 (1986).
3. M. W. Zemansky and R. H. Dittman, *Heat and Thermodynamics*, 6th ed., McGraw-Hill (1981).
4. F. P. Incropera, D. P. DeWitt, T. L. Bergman and A. S. Lavine, *Fundamentals of Heat and Mass Transfer*, Wiley, ch. 10 (boiling correlations).
5. I. H. Bell, J. Wronski, S. Quoilin and V. Lemort, *Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp*, Ind. Eng. Chem. Res. **53**, 2498 (2014).

## Author and license

Santino Viviani · [LinkedIn](https://www.linkedin.com/in/santino-viviani-33233a379/) · [GitHub](https://github.com/santinoviviani)

The code reorganization and documentation in this repository were prepared with the help of an AI assistant (Claude) and reviewed by me.

Code: MIT license. Text and figures: CC BY 4.0.
