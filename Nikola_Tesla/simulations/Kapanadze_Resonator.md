# Kapanadze Coupled Resonator & Auto-Tune Simulation (`kapanadze_resonator_sim_02.py`)

### *Compact Magnifying Transformer Dynamics, Soil Detuning & Regenerative Tracking*

> *"To understand the true nature of the universe, one must think in terms of energy, frequency, and vibration."*  
> — **Attributed to Nikola Tesla**

---

## 1. Architectural Overview

The **Kapanadze topology** is modeled here as a compact, lumped-element derivative of Nikola Tesla's **Magnifying Transmitter** (*US Patent 1,119,732*). Rather than relying on tight magnetic flux linkage like a conventional iron-core transformer, it transfers energy through **loosely coupled resonance** ($k < 0.3$) referenced against a single-wire **Earth-ground counterpoise**.

* **Primary Exciter ($L_1, C_1, R_1$):** High-voltage pulsed driver (spark gap or solid-state *Kacher* stage) delivering sharp impulses at frequency $f_1$.
* **High-Q Collector ($L_2, C_2, R_2$):** Thick-copper, low-resistance secondary resonator ("sausage" coil) tuned to match $f_1$ while minimizing reflected load impedance back onto the driver.
* **Earth-Ground Counterpoise ($R_{\text{gnd}}, L_{\text{gnd}}, C_{\text{gnd}}$):** Single-wire terrestrial return path through which displacement and conduction currents close across the resistive load ($R_{\text{load}}$).

---

## 2. Epistemic Framing & Simulation Modes

In alignment with **AetherWorld** standards, `kapanadze_resonator_sim.py` strictly separates classical electrodynamics from speculative hypotheses:

* **Grounded Baseline (`aether_mode=False`):**
  * Solves coupled primary-secondary RLC differential equations alongside soil contact impedance ($R_{\text{gnd}}$).
  * Enforces strict classical energy conservation ($\eta = P_{\text{load}} / P_{\text{in}} < 1.0$).
* **Speculative Probe (`aether_mode=True`):**
  * Parameterizes time-varying ground capacitance ($\alpha_{\text{param}}$) and golden-ratio ($\varphi$) ELF telluric coupling ($7.83\text{ Hz}$).
  * Explores parametric pump artifacts and environmental sideband injection as open theoretical test cases.

---

## 3. Why Location Changes Detune the System

In a ground-referenced resonator, the Earth acts as one plate of the secondary capacitor ($C_{2,\text{eff}}$), setting the collector's natural resonant frequency:

$$f_2 = \frac{1}{2\pi \sqrt{(L_2 + L_{\text{gnd}}) \cdot C_{2,\text{eff}}}}, \quad \text{where } C_{2,\text{eff}} = \left(\frac{1}{C_2} + \frac{1}{C_{\text{gnd}}}\right)^{-1}$$

* **Terrain Permittivity & Moisture Shifts:** Moving the apparatus from wet loam to dry sand alters soil conductivity, water-table depth, and stray capacitance, shifting $C_{\text{gnd}}$ and $R_{\text{gnd}}$.
* **High-Q Bandwidth Sensitivity:** Because a heavy-copper collector has a narrow resonant bandwidth ($\Delta f = f_2 / Q$), even a small shift in $C_{\text{gnd}}$ pushes $f_2$ away from a fixed driver frequency $f_1$, collapsing load voltage.

---

## 4. Auto-Tune Solutions & Historical Context

To sustain resonance across changing terrain without manual retuning, the driver must lock onto the instantaneous eigenfrequency of the soil-coupled collector:

* **Closed-Loop Zero-Crossing / PLL Tracker (`auto_tune=True`):**
  * Monitors rising zero-crossings of the ground return current $I_2(t)$ via a sense coil or current transformer (CT).
  * Dynamically updates the driver switching frequency $f_1$ to track $f_2$ in real time as soil impedance shifts.
* **Vacuum-Tube Regenerative Paradigm vs. Solid-State ZVS:**
  * *Engineering Reality:* Early triode vacuum-tube circuits (such as Armstrong regenerative or Hartley oscillators) naturally self-tuned because the external antenna and ground impedance formed the frequency-determining tank itself. Modern self-oscillating **Royer / Mazzilli ZVS** and **PLL Class-E** solid-state drivers replicate this exact behavior with higher efficiency.
  * *Historical Note on the 1931 Pierce-Arrow:* While popular folklore claims Tesla powered a Pierce-Arrow sedan using a 12-tube receiver box and antenna, no primary patents, schematics, or lab notebooks substantiate the story; it remains unverified lore rather than documented engineering.

### Historical Note: Transition from Spark Gaps to Regenerative Vacuum Tubes
- **From Mechanical Breaks to Tube Oscillators:** Tesla's classic Magnifying Transmitters relied on rotary spark gaps and mercury-jet circuit controllers to pulse the primary (`L₁, C₁`). By 1919, Tesla explicitly recognized Lee de Forest's **Audion** triode in *The Electrical Experimenter* as a sensitive wave detector and continuous-wave oscillator.
- **Why This Matters for Ground-Coupled Resonators:** Modern solid-state Kapanadze-style drivers (and `kapanadze_resonator_sim_02.py`'s zero-crossing PLL auto-tuner) solve soil-detuning (`C_gnd` drift) electronically—fulfilling the exact self-oscillating feedback role that grid-controlled vacuum tubes first introduced into high-frequency resonant circuits.

---

## 5. Quick Start

* **Install Dependencies:** `pip install numpy scipy`
* **Run Simulation:** `python kapanadze_resonator_sim_02.py`
* **What It Outputs:** Compares post-shift RMS load voltage, dissipated ground power, and frequency lock between a **Fixed-Frequency Driver** and the **Closed-Loop Auto-Tuner** during a simulated transition from wet soil to dry sand.

---

## 6. Roadmap for Future Additions

- **Soil Profile Sweeps (Auto-Tune Stress Testing):** Automate batch runs across wet clay, loam, dry sand, and bedrock counterpoise presets—not to manually retune `f₁`, which `auto_tune=True` already handles, but to benchmark PLL lock-in speed, capture bandwidth limits, and `I² · R_gnd` soil dissipation under extreme impedance transitions.
- **2D Coupling & Q-Factor Heatmaps:** Visualize power transfer efficiency across magnetic coupling `k` and soil resistance `R_gnd`.
- **Web Telemetry Export:** Output time-series voltage, current, and frequency-lock traces as JSON for interactive browser visualization in AetherWorld.
  
