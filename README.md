# Leidenfrost effect in liquid nitrogen

[Versión en español](README.es.md)

Drop a room-temperature piece of copper into liquid nitrogen and, at first, it cools surprisingly slowly. The nitrogen touching the metal boils at once and wraps it in a thin layer of gas that insulates it, the same thing that makes a drop of water skate across a very hot pan. This is the Leidenfrost effect.

In this lab project we measured how a copper cylinder cools in liquid nitrogen, turned its temperature curve into a heat-flux curve, and identified the different ways heat leaves the metal along the way. We also tried wrapping the copper in plastic film which, against intuition, made it cool faster.

The experiment was part of *Laboratorio 4* (B.Sc. in Physics, Universidad de Buenos Aires) in September 2024, and I did it together with my lab partner Lucas Virzi; we shared every part of the work. In 2026 I came back to it: I recovered the data from the report figures, corrected two of our conclusions and added a numerical model ([see below](#revisiting-the-project-in-2026)).

![Measured boiling curves for bare and coated copper](figures/measured_boiling_curves.png)

## Setup

![Setup diagram](figures/setup_diagram_en.png)

A solid copper cylinder with surface area $A = (0.038 \pm 0.001)\ \mathrm{m^2}$ hangs from a thread and is lowered into liquid nitrogen, which boils at $T_{sat} = 77\ \mathrm{K}$. A type K thermocouple is attached to the cylinder, with its reference junction in ice water, and a digital multimeter logs its voltage for 180 s. We did eight runs with the bare surface, one with a single layer of plastic film and one with three layers.

## From temperature to heat flux

The thermocouple voltage is converted to temperature with the type K calibration polynomial, smoothed with a moving average and differentiated. Copper conducts heat so well that we can treat the cylinder as having a single, uniform temperature, and then the heat flux through its surface is

$$\frac{\dot Q}{A} = -\frac{n\ C_p(T)}{A}\frac{dT}{dt}$$

where $n$ is the number of moles of copper and $C_p(T)$ its molar heat capacity. For $C_p$ we used an Einstein model whose characteristic temperature $\Theta_E$ grows with $T$:

$$C_p \simeq 3R\left(\frac{\Theta_E}{T}\right)^2\frac{e^{\Theta_E/T}}{\left(e^{\Theta_E/T}-1\right)^2}, \qquad \Theta_E = a\ \Theta_D + b\ T + c$$

with $\Theta_D = 315\ \mathrm{K}$, $a = 0.77$, $b = 0.26$ and $c = 9.17\ \mathrm{K}$. All the analysis was done in Python on Google Colab.

## Results

![Temperature and its derivative vs time for one run](figures/temperature_vs_time_en.png)

In a single run, the cylinder cools at about $0.7\ \mathrm{K/s}$ while the gas layer surrounds it, and at about $4\ \mathrm{K/s}$ once the layer collapses. In this run the collapse happens at $\Delta T = T - T_{sat} \approx 90\ \mathrm{K}$, higher than in the average below; the runs vary quite a bit.

![Averaged boiling curve with the heat-transfer regimes shaded](figures/boiling_regimes_en.png)

Averaging the eight runs and plotting $\dot Q/A$ against $\Delta T$ gives the boiling curve. Reading it from right to left, which is the order in which things happen as the cylinder cools (the colours are the shaded regions of the figure):

- Above about 40 K the cylinder is in film boiling (green and blue). The gas layer covers it and the heat flux drops slowly.
- At $\Delta T \approx 39\ \mathrm{K}$ the heat flux reaches its minimum, about $3 \times 10^3\ \mathrm{W/m^2}$. This is the Leidenfrost point, where the layer becomes unstable, close to the border between blue and red.
- Between 39 and 21 K the layer breaks up and the liquid starts touching the copper (transition boiling, red). The heat flux climbs fast and peaks at about $1.1 \times 10^4\ \mathrm{W/m^2}$ at $\Delta T \approx 21\ \mathrm{K}$.
- Below that comes nucleate boiling, with bubbles forming on the surface (orange and yellow), and finally natural convection (violet) as the cylinder reaches the bath temperature.

### Plastic film

The figure at the top compares the three surfaces. With one layer of film the minimum disappears: between 30 and 100 K the heat flux is 5 to 6 times higher than with bare copper, and the peak moves up to about 65 K. Three layers push in the same direction, but only by a factor of about 2. Bare copper does better only below roughly 15 K.

Our explanation is that plastic is a poor conductor, so its outer face stays much colder than the copper underneath. That cold face can't hold a gas layer, the liquid wets it early, and boiling becomes efficient while the copper is still warm.

## Revisiting the project in 2026

The raw data were lost, so I digitized the curves from the report figures ([`tools/digitize.py`](tools/digitize.py), output in [`data/digitized`](data/digitized)). Every number on this page comes from those curves, with the precision the images allow, and the figures with English labels were redrawn from them ([`tools/english_figures.py`](tools/english_figures.py)).

Going over the data again, two conclusions of the original report did not hold up. We had attributed the high-temperature end of the curve to thermal radiation, but even a perfect black body at 300 K facing the bath radiates at most $\sigma (T^4 - T_{sat}^4) \approx 460\ \mathrm{W/m^2}$, about 3% of what we measured; that part is simply film boiling. We had also written that the film *reduced* the heat flux, when our own figure shows the opposite. The temperatures of each regime now come from the averaged curve instead of the original text. The revised report, in [English](report/report_en.pdf) and [Spanish](report/informe.pdf), includes these corrections; the [original 2024 report](report/original_2024/informe_original_2024.pdf) is kept for reference.

### A model to compare against

I wrote a model ([`src/cooling_model.py`](src/cooling_model.py), with [tests](tests/)) that builds the boiling curve of liquid nitrogen from standard correlations (Rohsenow for nucleate boiling, Zuber for the maximum and minimum heat flux, Bromley for film boiling), takes the nitrogen properties from CoolProp, and integrates the cooling of the cylinder. The full analysis is in [`notebooks/simulation.ipynb`](notebooks/simulation.ipynb).

![Boiling curve: correlations vs. measurement](figures/model_vs_measured_boiling_curve.png)

In film boiling, model and measurement agree within a factor of 1.5 without adjusting anything. The report doesn't give the cylinder's diameter, so the gray band covers 1 to 4 cm. At lower $\Delta T$ they stop agreeing: the measured peak is about 15 times lower than the predicted $1.6 \times 10^5\ \mathrm{W/m^2}$.

![Cooling curve: model vs. one measured run](figures/model_vs_measured_cooling.png)

The simulated cooling follows the measured run through film boiling: both reach 200 K at about 70 s and 170 K at about 100–110 s. Since the report doesn't give the cylinder's mass either, I estimated $n/A$ from the data.

![Effect of smoothing on the recovered heat flux](figures/smoothing_effect.png)

The low peak turned out to be partly our own doing. I ran our original analysis (moving average, then derivative) on the simulated curve, where the true heat flux is known. With a 10 s window, the recovered peak comes out about 4 times lower and shifts from 9 K to 35 K, because the transition lasts only a couple of seconds and a wide window smears it out. That doesn't explain the whole factor of 15. The thermocouple's response time and temperature differences inside the cylinder probably account for the rest, but I can't check that without the raw data. Next time: sample faster and smooth less.

![Coated surfaces: model with a series thermal resistance](figures/coating_model.png)

For the film, I assumed the coated surface stays wet and that the plastic adds a thermal resistance $R_c$ in series with boiling, so that $\Delta T_{Cu} = \Delta T_s + R_c\ q(\Delta T_s)$, where $\Delta T_s$ is the temperature difference at the outer surface. A single fitted value, $R_c \approx 2.1 \times 10^{-3}\ \mathrm{m^2 K/W}$, reproduces the one-layer curve between 1 and 55 K within 20%. That is far more than a thin plastic sheet alone would give, so most of it is probably the gas trapped between the film and the copper. With three layers the fit is worse (about 50%), and the model doesn't capture the jump back to film boiling above 65 K.

## Limitations

- There are no raw data; everything comes from digitized figures.
- The surface area is the 2024 value; the cylinder couldn't be measured again.
- The uniform-temperature assumption is weakest during the fastest part of the cooling.
- The model relies on values we never measured: the diameter (1 to 4 cm explored), the Rohsenow constant $C_{sf} = 0.013$ and an emissivity of 0.1.

## References

1. F. L. Curzon, *The Leidenfrost phenomenon*, Am. J. Phys. **46**, 825 (1978).
2. T. W. Listerman, T. A. Boshinski and L. F. Knese, *Cooling by immersion in liquid nitrogen*, Am. J. Phys. **54**, 554 (1986).
3. M. W. Zemansky and R. H. Dittman, *Heat and Thermodynamics*, 6th ed., McGraw-Hill (1981).
4. F. P. Incropera, D. P. DeWitt, T. L. Bergman and A. S. Lavine, *Fundamentals of Heat and Mass Transfer*, Wiley, ch. 10.
5. I. H. Bell, J. Wronski, S. Quoilin and V. Lemort, *Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp*, Ind. Eng. Chem. Res. **53**, 2498 (2014).

---

Santino Viviani · [LinkedIn](https://www.linkedin.com/in/santino-viviani-33233a379/)

Code under the MIT license; text, figures and data under CC BY 4.0.
