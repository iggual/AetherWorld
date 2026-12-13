"""
kapanadze_resonator_sim_02.py
--------------------------
AetherWorld | Project Wardenclyffe 2.0 Simulation Suite
Lumped-element coupled resonator & Earth-ground counterpoise model with
dynamic soil-impedance drift and closed-loop Zero-Crossing / PLL auto-tuning.

Engineering Note — The Kapanadze Detuning Problem & Auto-Tune Fix:
- The Problem: Because the Earth acts as one plate of the secondary counterpoise
  capacitor (C_gnd), moving the apparatus to a new location (e.g., from wet
  loam to dry sandy soil) alters soil permittivity, moisture, and ground-rod
  contact impedance. In a high-Q copper collector, even a small shift in C_gnd
  pushes the secondary eigenfrequency (f2) off its narrow resonance peak,
  causing load power to collapse under a fixed-frequency driver.
- Suggested Fix / Improvement: Replace fixed-clock excitation with a closed-loop
  regenerative or Phase-Locked Loop (PLL) driver. By sensing rising zero-crossings
  of the Earth-ground return current (i2) via a current transformer (CT) or sense
  loop, the exciter continuously locks its switching frequency (f1) onto the
  collector's real-time resonant frequency—mirroring how classic vacuum-tube
  regenerative oscillators and modern ZVS/PLL inverters self-tune to tank impedance.

Epistemic Framing:
1. Grounded Baseline: Models coupled primary/secondary RLC dynamics, dynamic
   terrain impedance shifts, and regenerative frequency tracking using classical
   electrodynamics (energy conservation strictly holds).
2. Speculative Extension: Parameterizes hypothetical parametric ground-capacitance
   pumping and golden-ratio (phi) telluric sideband coupling for comparative testing.

Requirements: Python 3.9+, numpy, scipy
"""

from dataclasses import dataclass
import numpy as np
from scipy.signal import welch

PHI = (1.0 + np.sqrt(5.0)) / 2.0  # Golden ratio (~1.618034)
F_SCHUMANN_0 = 7.83              # Fundamental Earth-ionosphere Schumann mode (Hz)


@dataclass
class KapanadzeParams:
    # Primary exciter tank (High-voltage driver / Kacher stage)
    L1: float = 120e-6        # Primary inductance (H)
    C1: float = 22e-9         # Primary tank capacitance (F)
    R1: float = 1.8           # Primary ESR + switch loss (Ohms)
    V_pulse: float = 1200.0   # Excitation pulse amplitude (V)
    duty_cycle: float = 0.25  # Pulse duty cycle (0 to 1)

    # Secondary high-Q collector ("Sausage" thick-copper resonator)
    L2: float = 480e-6        # Secondary inductance (H)
    C2: float = 5.5e-9        # Distributed self-capacitance (F)
    R2: float = 0.25          # Low ohmic resistance of heavy copper winding (Ohms)
    k_coupling: float = 0.18  # Loose magnetic coupling coefficient (0 < k < 1)

    # Initial Earth-ground counterpoise & load (Wet conductive loam)
    R_load: float = 50.0      # Resistive load impedance (Ohms)
    R_gnd: float = 10.0       # Initial soil resistance (Ohms)
    L_gnd: float = 15e-6      # Ground lead inductance (H)
    C_gnd: float = 180e-9     # Initial ground-counterpoise capacitance (F)

    # Location-shift parameters (Simulates moving to dry sandy soil mid-run)
    # Detuning mechanism: Lower C_gnd in dry terrain raises f2 abruptly, breaking fixed-clock lock.
    simulate_soil_shift: bool = True
    shift_time: float = 1.5e-3   # Timestamp when terrain changes (s)
    C_gnd_shifted: float = 24e-9 # Reduced counterpoise capacitance in dry soil (F)
    R_gnd_shifted: float = 38.0  # Higher soil contact resistance in dry soil (Ohms)

    # Closed-loop auto-tuner (Proposed fix: Regenerative / PLL ground-current tracker)
    # Tracks i2 zero-crossings to dynamically adjust f_drive when terrain impedance shifts.
    auto_tune: bool = True
    pll_gain: float = 0.35       # Tracking loop responsiveness (0 < gain <= 1)

    # Speculative Wardenclyffe / Telluric parameters
    aether_mode: bool = False
    alpha_param: float = 0.12    # Parametric ground-capacitance modulation depth
    V_telluric: float = 2.5      # Ambient ELF telluric potential amplitude (V)


class KapanadzeSimulator:
    def __init__(self, params: KapanadzeParams):
        self.p = params
        self.M = self.p.k_coupling * np.sqrt(self.p.L1 * self.p.L2)
        self.f1_init = 1.0 / (2.0 * np.pi * np.sqrt(self.p.L1 * self.p.C1))

        self.L_mat = np.array([
            [self.p.L1, self.M],
            [self.M, self.p.L2 + self.p.L_gnd]
        ], dtype=float)

    def _soil_state(self, t: float) -> tuple[float, float]:
        """
        Models real-world location drift by transitioning ground capacitance (C_gnd)
        and contact resistance (R_gnd) when the unit is moved to drier terrain.
        """
        if not self.p.simulate_soil_shift or t < self.p.shift_time:
            return self.p.C_gnd, self.p.R_gnd

        # Smooth sigmoid transition over ~0.2 ms
        tau = 0.05e-3
        blend = 1.0 / (1.0 + np.exp(-(t - self.p.shift_time) / tau))
        c_now = self.p.C_gnd + blend * (self.p.C_gnd_shifted - self.p.C_gnd)
        r_now = self.p.R_gnd + blend * (self.p.R_gnd_shifted - self.p.R_gnd)
        return c_now, r_now

    def effective_collector_freq(self, c_gnd: float) -> float:
        """
        Computes instantaneous secondary eigenfrequency f2. Because C_gnd is in series
        with coil self-capacitance C2, any drop in C_gnd shifts f2 upward out of tune.
        """
        c2_eff = 1.0 / (1.0 / self.p.C2 + 1.0 / c_gnd)
        return 1.0 / (2.0 * np.pi * np.sqrt((self.p.L2 + self.p.L_gnd) * c2_eff))

    def _external_telluric_voltage(self, t: float) -> float:
        if not self.p.aether_mode:
            return 0.0
        w0 = 2.0 * np.pi * F_SCHUMANN_0
        return self.p.V_telluric * (
            np.sin(w0 * t) + (1.0 / PHI) * np.sin(PHI * w0 * t)
        )

    def run(self, duration: float = 3.5e-3, dt: float = 0.25e-6) -> dict:
        """
        Integrates the coupled system step-by-step using RK4 so the closed-loop
        auto-tuner can dynamically adjust driver frequency from ground-current
        zero crossings in real time.
        """
        n_steps = int(duration / dt)
        t_arr = np.linspace(0.0, duration, n_steps)

        # State vector: [q1, i1, q2, i2]
        state = np.zeros(4, dtype=float)

        # Auto-tuner / PLL state variables
        f_drive = self.f1_init
        phase = 0.0
        prev_i2 = 0.0
        last_crossing_t = None

        i1_hist = np.zeros(n_steps)
        i2_hist = np.zeros(n_steps)
        v_in_hist = np.zeros(n_steps)
        f_drive_hist = np.zeros(n_steps)
        f_target_hist = np.zeros(n_steps)

        def deriv(t_val: float, y: np.ndarray, v_drive_val: float) -> np.ndarray:
            q1, i1, q2, i2 = y
            c_gnd_now, r_gnd_now = self._soil_state(t_val)
            c2_eff = 1.0 / (1.0 / self.p.C2 + 1.0 / c_gnd_now)

            if self.p.aether_mode:
                f2_now = self.effective_collector_freq(c_gnd_now)
                mod = 1.0 + self.p.alpha_param * np.cos(4.0 * np.pi * f2_now * t_val)
                c2_eff *= max(mod, 0.2)

            v_ext = self._external_telluric_voltage(t_val)
            r2_total = self.p.R2 + self.p.R_load + r_gnd_now

            b1 = v_drive_val - self.p.R1 * i1 - (q1 / self.p.C1)
            b2 = v_ext - r2_total * i2 - (q2 / c2_eff)

            di1_dt, di2_dt = np.linalg.solve(self.L_mat, np.array([b1, b2]))
            return np.array([i1, di1_dt, i2, di2_dt])

        for idx, t in enumerate(t_arr):
            c_gnd_now, _ = self._soil_state(t)
            f_target = self.effective_collector_freq(c_gnd_now)

            # AUTO-TUNE FIX: Sense rising zero-crossings on ground return current (i2)
            # (Hardware equivalent: Current Transformer / pickup coil feeding a PLL or ZVS gate).
            # When soil impedance shifts f2, this loop pulls f_drive onto the new resonance peak.
            i2_curr = state[3]
            if self.p.auto_tune and prev_i2 < 0.0 and i2_curr >= 0.0:
                if last_crossing_t is not None:
                    measured_period = t - last_crossing_t
                    if measured_period > 0:
                        f_sensed = 1.0 / measured_period
                        # Clamp search band to realistic physical resonator limits (40 kHz - 250 kHz)
                        f_sensed = float(np.clip(f_sensed, 40e3, 250e3))
                        f_drive = (1.0 - self.p.pll_gain) * f_drive + self.p.pll_gain * f_sensed
                last_crossing_t = t
            prev_i2 = i2_curr

            # Advance oscillator phase and compute excitation pulse
            phase = (phase + f_drive * dt) % 1.0
            v_drive = self.p.V_pulse if phase < self.p.duty_cycle else 0.0

            # Classic 4th-order Runge-Kutta integration step
            k1 = deriv(t, state, v_drive)
            k2 = deriv(t + 0.5 * dt, state + 0.5 * dt * k1, v_drive)
            k3 = deriv(t + 0.5 * dt, state + 0.5 * dt * k2, v_drive)
            k4 = deriv(t + dt, state + dt * k3, v_drive)
            state = state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

            i1_hist[idx] = state[1]
            i2_hist[idx] = state[3]
            v_in_hist[idx] = v_drive
            f_drive_hist[idx] = f_drive
            f_target_hist[idx] = f_target

        # Evaluate post-shift steady-state window (last 1.0 ms after soil change)
        eval_mask = t_arr >= (duration - 1.0e-3)
        p_in_avg = float(np.mean(v_in_hist[eval_mask] * i1_hist[eval_mask]))
        p_load_avg = float(np.mean((i2_hist[eval_mask] ** 2) * self.p.R_load))
        p_gnd_avg = float(np.mean((i2_hist[eval_mask] ** 2) * self.p.R_gnd_shifted))

        fs = 1.0 / dt
        freqs, psd = welch(i2_hist[eval_mask], fs=fs, nperseg=min(4096, np.sum(eval_mask)))
        dominant_freq = float(freqs[np.argmax(psd)])

        return {
            "initial_f2_khz": self.effective_collector_freq(self.p.C_gnd) / 1e3,
            "shifted_f2_khz": float(f_target_hist[-1] / 1e3),
            "final_driver_khz": float(f_drive_hist[-1] / 1e3),
"dominant_output_khz": dominant_freq / 1e3,
"v_load_rms": float(np.sqrt(np.mean((i2_hist[eval_mask] * self.p.R_load) ** 2))),
"p_in_watts": p_in_avg,
"p_load_watts": p_load_avg,
"p_gnd_loss_watts": p_gnd_avg,
"transfer_ratio": p_load_avg / p_in_avg if p_in_avg > 1e-9 else 0.0,
}
def main():
print("=" * 72)
print("WARDENCLYFFE 2.0 | Kapanadze Resonator & Auto-Tune Drift Simulation")
print("=" * 72)
# Case 1: Fixed-Frequency Driver (Detunes when moved from wet loam to dry sand)
fixed_sim = KapanadzeSimulator(KapanadzeParams(auto_tune=False, simulate_soil_shift=True))
res_fixed = fixed_sim.run()
print("\n[1] FIXED-FREQUENCY DRIVER (No Auto-Tune After Terrain Change)")
print(f"    Initial -> Shifted Soil f2 : {res_fixed['initial_f2_khz']:.2f} kHz -> {res_fixed['shifted_f2_khz']:.2f} kHz")
print(f"    Locked Driver Frequency    : {res_fixed['final_driver_khz']:.2f} kHz (Detuned!)")
print(f"    Post-Shift Load RMS Voltage: {res_fixed['v_load_rms']:.2f} V")
print(f"    Post-Shift Load Power      : {res_fixed['p_load_watts']:.2f} W")
print(f"    Power Transfer Ratio (eta) : {res_fixed['transfer_ratio']:.4f}")
# Case 2: Closed-Loop Regenerative / PLL Auto-Tuner (Tracks soil drift automatically)
auto_sim = KapanadzeSimulator(KapanadzeParams(auto_tune=True, simulate_soil_shift=True))
res_auto = auto_sim.run()
print("\n[2] CLOSED-LOOP AUTO-TUNER (Zero-Crossing / PLL Soil Tracking)")
print(f"    Initial -> Shifted Soil f2 : {res_auto['initial_f2_khz']:.2f} kHz -> {res_auto['shifted_f2_khz']:.2f} kHz")
print(f"    Tracked Driver Frequency   : {res_auto['final_driver_khz']:.2f} kHz (Locked!)")
print(f"    Post-Shift Load RMS Voltage: {res_auto['v_load_rms']:.2f} V")
print(f"    Post-Shift Load Power      : {res_auto['p_load_watts']:.2f} W")
print(f"    Power Transfer Ratio (eta) : {res_auto['transfer_ratio']:.4f}")
print("=" * 72)
if name == "main":
main()