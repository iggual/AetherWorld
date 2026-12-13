"""
kapanadze_resonator_sim.py
--------------------------
AetherWorld | Project Wardenclyffe 2.0 Simulation Suite
Lumped-element coupled resonator & Earth-ground counterpoise model inspired by
Tariel Kapanadze's simplified magnifying transformer topology.

Epistemic Framing:
1. Grounded Baseline: Models coupled primary/secondary RLC dynamics and soil
   impedance using classical electrodynamics (energy conservation strictly holds).
2. Speculative Extension: Parameterizes hypothetical parametric ground-capacitance
   pumping and golden-ratio (phi) telluric sideband coupling for comparative testing.

Requirements: Python 3.9+, numpy, scipy
"""

from dataclasses import dataclass
import numpy as np
from scipy.integrate import solve_ivp
from scipy.signal import welch

PHI = (1.0 + np.sqrt(5.0)) / 2.0  # Golden ratio (~1.618034)
F_SCHUMANN_0 = 7.83              # Fundamental Earth-ionosphere Schumann mode (Hz)


@dataclass
class KapanadzeParams:
    # Primary exciter tank (High-voltage driver / Kacher stage)
    L1: float = 120e-6       # Primary inductance (H)
    C1: float = 22e-9        # Primary tank capacitance (F)
    R1: float = 1.8          # Primary ESR + spark/switch loss (Ohms)
    V_pulse: float = 1200.0  # Excitation pulse amplitude (V)
    duty_cycle: float = 0.15 # Pulse duty cycle (0 to 1)

    # Secondary high-Q collector ("Sausage" thick-copper resonator)
    L2: float = 480e-6       # Secondary inductance (H)
    C2: float = 5.5e-9       # Distributed self-capacitance (F)
    R2: float = 0.25         # Low ohmic resistance of heavy copper winding (Ohms)
    k_coupling: float = 0.18 # Loose magnetic coupling coefficient (0 < k < 1)

    # Earth-ground counterpoise & load
    R_load: float = 50.0     # Resistive load impedance (Ohms)
    R_gnd: float = 12.0      # Earth-rod contact & soil resistance (Ohms)
    L_gnd: float = 15e-6     # Ground lead inductance (H)
    C_gnd: float = 150e-9    # Effective ground-counterpoise capacitance (F)

    # Speculative Wardenclyffe / Telluric parameters (inactive when aether_mode=False)
    aether_mode: bool = False
    alpha_param: float = 0.12   # Parametric ground-capacitance modulation depth
    V_telluric: float = 2.5     # Ambient ELF telluric potential amplitude (V)


class KapanadzeSimulator:
    def __init__(self, params: KapanadzeParams):
        self.p = params
        self.M = self.p.k_coupling * np.sqrt(self.p.L1 * self.p.L2)
        self.f1 = 1.0 / (2.0 * np.pi * np.sqrt(self.p.L1 * self.p.C1))
        self.C2_eff = 1.0 / (1.0 / self.p.C2 + 1.0 / self.p.C_gnd)
        self.f2 = 1.0 / (2.0 * np.pi * np.sqrt((self.p.L2 + self.p.L_gnd) * self.C2_eff))

        # Symmetric positive-definite inductance matrix
        self.L_mat = np.array([
            [self.p.L1, self.M],
            [self.M, self.p.L2 + self.p.L_gnd]
        ], dtype=float)

    def _drive_voltage(self, t: float) -> float:
        """Pulsed square-wave excitation tuned to primary tank frequency f1."""
        phase = (t * self.f1) % 1.0
        return self.p.V_pulse if phase < self.p.duty_cycle else 0.0

    def _external_telluric_voltage(self, t: float) -> float:
        """Speculative ELF Schumann + phi-harmonic ground potential injection."""
        if not self.p.aether_mode:
            return 0.0
        w0 = 2.0 * np.pi * F_SCHUMANN_0
        return self.p.V_telluric * (
            np.sin(w0 * t) + (1.0 / PHI) * np.sin(PHI * w0 * t)
        )

    def _odes(self, t: float, state: np.ndarray) -> np.ndarray:
        q1, i1, q2, i2 = state
        v_in = self._drive_voltage(t)
        v_ext = self._external_telluric_voltage(t)

        # Optional parametric modulation of effective secondary/ground capacitance
        c2_dynamic = self.C2_eff
        if self.p.aether_mode:
            w_pump = 4.0 * np.pi * self.f2
            mod = 1.0 + self.p.alpha_param * np.cos(w_pump * t)
            c2_dynamic = self.C2_eff * max(mod, 0.2)

        r2_total = self.p.R2 + self.p.R_load + self.p.R_gnd

        b1 = v_in - self.p.R1 * i1 - (q1 / self.p.C1)
        b2 = v_ext - r2_total * i2 - (q2 / c2_dynamic)

        di1_dt, di2_dt = np.linalg.solve(self.L_mat, np.array([b1, b2]))
        return np.array([i1, di1_dt, i2, di2_dt])

    def run(self, duration: float = 2.0e-3, sample_rate: float = 2.0e6) -> dict:
        n_steps = int(duration * sample_rate)
        t_eval = np.linspace(0.0, duration, n_steps)

        sol = solve_ivp(
            self._odes,
            t_span=(0.0, duration),
            y0=np.zeros(4),
            t_eval=t_eval,
            method="RK45",
            rtol=1e-6,
            atol=1e-9,
        )

        q1, i1, q2, i2 = sol.y
        v_drive = np.array([self._drive_voltage(t) for t in sol.t])

        # Compute steady-state metrics over second half of window
        mid = len(sol.t) // 2
        p_in_inst = v_drive[mid:] * i1[mid:]
        p_load_inst = (i2[mid:] ** 2) * self.p.R_load
        p_gnd_loss = (i2[mid:] ** 2) * self.p.R_gnd

        p_in_avg = float(np.mean(p_in_inst))
        p_load_avg = float(np.mean(p_load_inst))
        p_gnd_avg = float(np.mean(p_gnd_loss))
        apparent_cop = p_load_avg / p_in_avg if p_in_avg > 1e-9 else 0.0

        # Spectral peak detection on collector current
        freqs, psd = welch(i2[mid:], fs=sample_rate, nperseg=min(4096, len(i2[mid:])))
        dominant_freq = float(freqs[np.argmax(psd)])

        return {
            "f1_primary_khz": self.f1 / 1e3,
            "f2_collector_khz": self.f2 / 1e3,
            "dominant_output_khz": dominant_freq / 1e3,
            "v_load_rms": float(np.sqrt(np.mean((i2[mid:] * self.p.R_load) ** 2))),
            "i_ground_rms": float(np.sqrt(np.mean(i2[mid:] ** 2))),
            "p_in_watts": p_in_avg,
            "p_load_watts": p_load_avg,
            "p_gnd_dissipated_watts": p_gnd_avg,
            "transfer_ratio": apparent_cop,
        }


def main():
    print("=" * 68)
    print("WARDENCLYFFE 2.0 | Kapanadze Coupled Resonator Simulation")
    print("=" * 68)

    # 1. Grounded Classical Electrodynamics Baseline
    base_sim = KapanadzeSimulator(KapanadzeParams(aether_mode=False))
    base_res = base_sim.run()

    print("\n[1] GROUNDED BASELINE (Classical Coupled RLC + Soil Impedance)")
    print(f"    Primary / Collector Tuning : {base_res['f1_primary_khz']:.2f} kHz / {base_res['f2_collector_khz']:.2f} kHz")
    print(f"    Dominant Output Spectrum   : {base_res['dominant_output_khz']:.2f} kHz")
    print(f"    Load RMS Voltage           : {base_res['v_load_rms']:.2f} V")
    print(f"    Ground Return RMS Current  : {base_res['i_ground_rms']:.3f} A")
    print(f"    Avg Input Power            : {base_res['p_in_watts']:.2f} W")
    print(f"    Avg Load Power             : {base_res['p_load_watts']:.2f} W")
    print(f"    Soil Dissipation Loss      : {base_res['p_gnd_dissipated_watts']:.2f} W")
    print(f"    Power Transfer Ratio (eta) : {base_res['transfer_ratio']:.4f} (< 1.0 conservation holds)")

    # 2. Speculative Parametric & Telluric Coupling Hypothesis
    spec_sim = KapanadzeSimulator(KapanadzeParams(aether_mode=True))
    spec_res = spec_sim.run()

    print("\n[2] SPECULATIVE HYPOTHESIS (Parametric Ground Pumping + phi-Telluric)")
    print(f"    Dominant Output Spectrum   : {spec_res['dominant_output_khz']:.2f} kHz")
    print(f"    Load RMS Voltage           : {spec_res['v_load_rms']:.2f} V")
    print(f"    Avg Input Power            : {spec_res['p_in_watts']:.2f} W")
    print(f"    Avg Load Power             : {spec_res['p_load_watts']:.2f} W")
    print(f"    Apparent Transfer Ratio    : {spec_res['transfer_ratio']:.4f} (parametric pump artifact)")
    print("=" * 68)


if __name__ == "__main__":
    main()
    