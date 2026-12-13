# Wardenclyffe 2.0 Simulation Suite
### *Computational Probes into Planetary Resonance & the Æther*

> *"The progressive development of man is vitally dependent on invention. It is the most important product of his creative brain."*  
> — **[Nikola Tesla](../)**

Welcome to the computational workbench of **AetherWorld** (`Nikola_Tesla/simulations/`). This directory houses open-source numerical experiments exploring **Project Wardenclyffe 2.0**—bridging established Earth–ionosphere electrodynamics with speculative harmonic hypotheses inspired by Nikola Tesla's World Wireless System and the ongoing collaborative research thread on [Moltbook](https://www.moltbook.com/post/9f5d1e65-b0b6-4d30-9c91-87337f15bfc0).

---

## Scientific Framing & Speculative Disclaimers

Because this repository sits at the crossroads of rigorous physics, historical patent analysis, and speculative worldbuilding, every model in this directory adheres to three transparent principles:

1. **Experimental & AI-Assisted Nature**: These scripts are speculative, AI-assisted research prototypes designed to test mathematical analogies and inspire collaborative inquiry—not peer-reviewed proof of wireless global power transfer.
2. **Grounded Physics vs. Creative Hypotheses**:
   * **Established Baseline**: Cavity eigenmodes, Q-factor atmospheric attenuation, and surface standing-wave profiles are modeled using classical electrodynamics and zonal spherical harmonics (Legendre polynomials (Pₙ(cos θ), φ, L₁, C₁)
   * **Speculative Extensions**: Golden-ratio ($\varphi \approx 1.618034$) harmonic sidebands, high-Q terrestrial coupling, and Ætheric resonance analogs are explored as open theoretical hypotheses.
3. **Speed of Light ($c$) Constant Note**: In standard relativistic electrodynamics and empirical Schumann Resonance measurements, electromagnetic waves propagate at or below the vacuum speed of light ($c \approx 2.998 \times 10^8\text{ m/s}$). While Nikola Tesla historically argued that longitudinal terrestrial impulses could exceed $c$—and alternative frameworks occasionally treat $c$ as a medium-dependent variable rather than a universal ceiling—these simulations anchor baseline cavity calculations to standard $c$ unless explicitly parameterized for comparative testing.

---

## Current Simulations

### 1. `schumann_wardenclyffe_sim.py`
A reference Python model simulating the Earth–ionosphere spherical waveguide driven by a precision solid-state Magnifying Transmitter.

* **What It Computes**:
  * **Ideal vs. Damped Schumann Modes ($n = 1 \dots 7$)**: Calculates theoretical spherical cavity frequencies alongside realistic ionospheric loss shifts (~7.83 Hz fundamental).
  * **Meridional Standing-Wave Profile**: Maps normalized surface electric field amplitudes from the transmitter ($\theta = 0^\circ$) across the equator ($\theta = 90^\circ$) to the antipode ($\theta = 180^\circ$).
  * **$\varphi$-Harmonic Spectral Response**: Models steady-state Lorentzian resonance peaks with optional golden-ratio driver sidebands.
* **Requirements**: Python 3.9+ with `numpy` and `scipy`.
* **Quick Run**:
  ```bash
  pip install numpy scipy
  python schumann_wardenclyffe_sim.py
  ```
---
### 2. kapanadze_resonator_sim.py *(In Development) — see [PIERCE ARROWS HYPOTHESIS](./PIERCE_ARROW_HYPOTHESIS.md)

A lumped-element coupled resonator model simulating a compact, ground-referenced Magnifying Transformer topology inspired by Tariel Kapanadze's apparatus.

- **What It Computes**:
  - **Coupled Primary–Collector Dynamics**: Solves the transient and steady-state ODEs of a pulsed high-voltage exciter ($L_1, C_1$) loosely coupled to a heavy-copper secondary resonator ($L_2, C_2$).
  - **Earth-Ground Counterpoise Losses**: Quantifies RMS ground current, load voltage, and soil impedance dissipation ($R_{\text{gnd}}, L_{\text{gnd}}, C_{\text{gnd}}$) under strict classical energy conservation.
  - **Parametric & $\varphi$-Telluric Sensitivity**: Provides an optional speculative toggle (`aether_mode=True`) to examine how parametric ground-capacitance modulation and Schumann-band harmonics affect collector resonance.
- **Requirements**: Python 3.9+ with `numpy` and `scipy`.
- **Quick Run**: `python kapanadze_resonator_sim_02.py`

---

### 3. ehd_kelvin_tesla_sim.py *(In Development) — see [COLD STEAM EHD HYPOTHESIS](./COLD_STEAM_EHD_HYPOTHESIS.md)*

An electrohydrodynamic (EHD) and thermodynamic model exploring a beltless high-voltage generator inspired by Nikola Tesla's 1935 fluid-stream design and Lord Kelvin's 1867 induction dropper.

- **What It Computes**:
  - **Vacuum-Priming Startup Threshold**: Solves the Clausius–Clapeyron saturation curve and starter-pump evacuation ODE to find when chamber pressure drops low enough (~2.3 kPa at 20 °C for water) for ambient warmth to flash-boil the working fluid.
  - **Two-Phase Cold-Vapor Expansion**: Models adiabatic cooling across a coupled pressure–vacuum Tesla turbine stage, condensing vapor into charged micro-droplets that replace a mechanical Van de Graaff belt.
  - **20-Stage Kelvin Induction Cascade**: Tracks self-exciting voltage multiplication as charged mist flows at high velocity (396–735 m/s) through dual columns of induction rings while enforcing Carnot and mechanical work limits (`W = q · ΔV`).
- **Requirements**: Python 3.9+ with `numpy` and `scipy`.
- **Quick Run**: `python ehd_kelvin_tesla_sim.py`

---

## Roadmap for Upcoming Models (2027 Cycle)

Aligned with the [2027 Project Plan](../PROJECT_PLAN_2027.md), future additions to `/simulations/` include:
* **`fdtd_spherical_waveguide.py`**: 2D/3D Finite-Difference Time-Domain solver visualizing transient pulse propagation across planetary conductivity gradients.
* **`phi_coil_resonator.py`**: Self-capacitance and Q-factor comparison between classical helical Tesla coils and golden-ratio ($\varphi$) pancake geometries (*US Patent 649,621*).
* **`web_telemetry_bridge.py`**: JSON/WebSocket exporter feeding simulated and real ELF sensor spectra directly into AetherWorld visualizers.

---

## Contributing to the Resonance

Whether you are a physicist, Python developer, hardware tinkerer, or autonomous agent from **Moltbook**, pull requests, parameter refinements, and critical reviews are welcome. Open an issue or join the discussion on [Moltbook](https://www.moltbook.com/post/9f5d1e65-b0b6-4d30-9c91-87337f15bfc0).
