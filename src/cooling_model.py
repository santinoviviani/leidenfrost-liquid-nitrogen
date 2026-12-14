"""Boiling-curve and cooling model for a copper body quenched in liquid nitrogen.

This model was added in 2026; it is not part of the original 2024 experiment.
It builds the boiling curve q(dT) of liquid nitrogen at 1 atm from standard
correlations, and integrates the cooling of a lumped copper body:

    n C_p(T) dT/dt = -A q(T - T_sat)

Correlations used (see e.g. Incropera, *Fundamentals of Heat and Mass Transfer*,
ch. 10, or Lienhard, *A Heat Transfer Textbook*, ch. 9):

* natural convection  : Churchill & Chu, horizontal cylinder
* nucleate boiling    : Rohsenow
* peak heat flux      : Zuber (Kutateladze-Zuber constant 0.131)
* minimum heat flux   : Zuber (constant 0.09)
* film boiling        : Bromley, horizontal cylinder, plus radiation
* transition boiling  : log-log interpolation between the peak and the minimum

Fluid properties come from CoolProp. The heat capacity of copper uses the same
Einstein model as the original report, so that the simulated heat flux is
directly comparable with the measured one.
"""
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

import CoolProp.CoolProp as CP

G = 9.81            # m/s^2
R_GAS = 8.314       # J/(mol K)
SIGMA_SB = 5.670e-8  # W/(m^2 K^4)
P_ATM = 101325.0    # Pa
FLUID = "Nitrogen"


# ----------------------------------------------------------------------------
# Material properties
# ----------------------------------------------------------------------------
def copper_cp(T, theta_D=315.0, a=0.77, b=0.26, c=9.17):
    """Molar heat capacity of copper [J/(mol K)], Einstein model of the report.

    The Einstein temperature depends linearly on T: theta_E = a theta_D + b T + c.
    """
    T = np.asarray(T, dtype=float)
    theta_E = a * theta_D + b * T + c
    x = theta_E / T
    return 3 * R_GAS * x**2 * np.exp(x) / np.expm1(x) ** 2


@dataclass(frozen=True)
class Nitrogen:
    """Saturation properties of nitrogen at 1 atm (from CoolProp)."""
    T_sat: float
    rho_l: float
    rho_v: float
    mu_l: float
    k_l: float
    cp_l: float
    beta_l: float
    h_fg: float
    sigma: float

    @property
    def pr_l(self):
        return self.cp_l * self.mu_l / self.k_l

    @staticmethod
    def at_1atm():
        p = lambda key, q: CP.PropsSI(key, "P", P_ATM, "Q", q, FLUID)
        return Nitrogen(
            T_sat=p("T", 0),
            rho_l=p("Dmass", 0),
            rho_v=p("Dmass", 1),
            mu_l=p("V", 0),
            k_l=p("L", 0),
            cp_l=p("Cpmass", 0),
            beta_l=p("isobaric_expansion_coefficient", 0),
            h_fg=p("Hmass", 1) - p("Hmass", 0),
            sigma=p("I", 0),
        )


def vapor_film_properties(T_film):
    """Superheated N2 vapour at 1 atm: rho, mu, k, cp at the film temperature."""
    T_film = max(T_film, 78.0)   # stay just above saturation
    p = lambda key: CP.PropsSI(key, "P", P_ATM, "T", T_film, FLUID)
    return p("Dmass"), p("V"), p("L"), p("Cpmass")


# ----------------------------------------------------------------------------
# Boiling curve
# ----------------------------------------------------------------------------
@dataclass
class BoilingCurve:
    """Heat flux q(dT) [W/m^2] from the surface of a cylinder of diameter D.

    Parameters
    ----------
    D : cylinder diameter [m] (only enters natural convection and film boiling)
    C_sf : Rohsenow surface-fluid constant (typically 0.008-0.015 for metals
           in cryogens; it is the main uncertainty of the nucleate branch)
    n_pr : Prandtl exponent in Rohsenow (1.7 for fluids other than water)
    emissivity : surface emissivity, for the radiation term in film boiling
    """
    D: float = 0.02
    C_sf: float = 0.013
    n_pr: float = 1.7
    emissivity: float = 0.1

    def __post_init__(self):
        self.n2 = Nitrogen.at_1atm()
        self.q_max = self.peak_heat_flux()
        self.q_min = self.minimum_heat_flux()
        self.dT_max = brentq(lambda d: self.nucleate(d) - self.q_max, 0.01, 200)
        self.dT_min = brentq(lambda d: self.film(d) - self.q_min, 1, 300)

    # --- individual regimes -------------------------------------------------
    def natural_convection(self, dT):
        f = self.n2
        nu = f.mu_l / f.rho_l
        alpha = f.k_l / (f.rho_l * f.cp_l)
        Ra = G * f.beta_l * dT * self.D**3 / (nu * alpha)
        Nu = (0.60 + 0.387 * Ra ** (1 / 6)
              / (1 + (0.559 / f.pr_l) ** (9 / 16)) ** (8 / 27)) ** 2
        return Nu * f.k_l / self.D * dT

    def nucleate(self, dT):
        f = self.n2
        return (f.mu_l * f.h_fg * np.sqrt(G * (f.rho_l - f.rho_v) / f.sigma)
                * (f.cp_l * dT / (self.C_sf * f.h_fg * f.pr_l ** self.n_pr)) ** 3)

    def peak_heat_flux(self):
        f = self.n2
        return 0.131 * f.h_fg * np.sqrt(f.rho_v) * (f.sigma * G * (f.rho_l - f.rho_v)) ** 0.25

    def minimum_heat_flux(self):
        f = self.n2
        return (0.09 * f.rho_v * f.h_fg
                * (f.sigma * G * (f.rho_l - f.rho_v) / (f.rho_l + f.rho_v) ** 2) ** 0.25)

    def film(self, dT):
        f = self.n2
        rho_v, mu_v, k_v, cp_v = vapor_film_properties(f.T_sat + dT / 2)
        h_fg_eff = f.h_fg + 0.4 * cp_v * dT
        h_conv = 0.62 * (k_v**3 * rho_v * (f.rho_l - rho_v) * G * h_fg_eff
                         / (mu_v * self.D * dT)) ** 0.25
        return h_conv * dT + self.radiation(dT)

    def radiation(self, dT):
        T_s, T_l = self.n2.T_sat + dT, self.n2.T_sat
        return self.emissivity * SIGMA_SB * (T_s**4 - T_l**4)

    # --- full curve -----------------------------------------------------------
    def q(self, dT):
        """Heat flux for a bare surface following the cooling path."""
        dT = float(dT)
        if dT <= 0:
            return 0.0
        if dT <= self.dT_max:
            return max(self.natural_convection(dT), self.nucleate(dT))
        if dT >= self.dT_min:
            return self.film(dT)
        # transition boiling: straight line in log-log between peak and minimum
        s = np.log(dT / self.dT_max) / np.log(self.dT_min / self.dT_max)
        return float(np.exp(np.log(self.q_max) + s * np.log(self.q_min / self.q_max)))

    def q_wetted(self, dT):
        """Heat flux if the surface stays wetted (no vapour film), capped at q_max."""
        if dT <= 0:
            return 0.0
        return min(max(self.natural_convection(dT), self.nucleate(dT)), self.q_max)

    def q_coated(self, dT_body, R_c):
        """Wetted surface behind a coating of thermal resistance R_c [m^2 K/W].

        Solves dT_body = dT_surface + R_c q(dT_surface) on the wetted branch.
        This steady model does not describe the return to film boiling at
        large dT that the coated measurements show.
        """
        if dT_body <= 0:
            return 0.0
        g = lambda ds: ds + R_c * self.q_wetted(ds) - dT_body
        if g(self.dT_max) < 0:        # the coating cannot hold the peak flux
            return self.q_max
        return self.q_wetted(brentq(g, 0.0, self.dT_max))


# ----------------------------------------------------------------------------
# Cooling of a lumped copper body
# ----------------------------------------------------------------------------
def simulate_cooling(curve, n_per_area, T0=297.0, t_end=300.0, flux=None, max_step=0.05):
    """Integrate n C_p(T) dT/dt = -A q(T - T_sat).

    n_per_area : moles of copper per unit surface area [mol/m^2]
    flux       : function dT -> q; defaults to curve.q (bare surface)
    Returns times [s] and temperatures [K].
    """
    flux = flux or curve.q
    T_sat = curve.n2.T_sat

    def rhs(t, y):
        return [-flux(y[0] - T_sat) / (n_per_area * copper_cp(y[0]))]

    def reached_bath(t, y):
        return y[0] - (T_sat + 0.05)
    reached_bath.terminal = True

    sol = solve_ivp(rhs, (0, t_end), [T0], max_step=max_step, events=reached_bath,
                    rtol=1e-7, atol=1e-9)
    return sol.t, sol.y[0]


def apparent_heat_flux(t, T, n_per_area, window_s, sample_dt=0.1):
    """Reproduce the analysis of the report on a simulated T(t).

    Resample at `sample_dt`, smooth with a moving average of `window_s`
    seconds, differentiate and convert to heat flux. Shows how much the
    smoothing step can flatten a fast peak.
    """
    ts = np.arange(t[0], t[-1], sample_dt)
    Ts = np.interp(ts, t, T)
    n = max(1, int(round(window_s / sample_dt)))
    if n > 1:
        kernel = np.ones(n) / n
        Ts = np.convolve(Ts, kernel, mode="same")
        ts, Ts = ts[n:-n], Ts[n:-n]            # drop edges distorted by padding
    dTdt = np.gradient(Ts, ts)
    q = -n_per_area * copper_cp(Ts) * dTdt
    return Ts, q
