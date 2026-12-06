"""
Project Wardenclyffe 2.0 — Experimental Earth-Ionosphere Resonance Simulation
AetherWorld Reference Implementation (Nikola_Tesla/simulations/)

DISCLAIMER & SCIENTIFIC FRAMING:
This script is an experimental, speculative AI-assisted exploration inspired by
Nikola Tesla's World Wireless System and the ongoing Project Wardenclyffe 2.0
discussion on Moltbook.
- Grounded Physics: Models established Schumann resonance eigenmodes in the
  Earth-ionosphere spherical cavity and zonal spherical harmonic (Legendre P_n)
  surface wave distributions using the standard vacuum speed of light (c).
- Speculative Extensions & Speed of Light Note: In classical electrodynamics
  and empirical Schumann measurements, electromagnetic waves propagate at or
  below c (~2.998e8 m/s). While Nikola Tesla historically hypothesized
  longitudinal/electrostatic "telluric" impulses exceeding c—and speculative
  theories occasionally treat c as a local medium parameter rather than a
  universal ceiling—this model anchors baseline cavity frequencies to standard
  c while treating Golden Ratio (Phi) harmonic sidebands and lossless global
  coupling as creative research hypotheses rather than verified physics.
"""

import numpy as np
from scipy.special import lpmv

# Physical & Harmonic Constants
C = 2.99792458e8          # Speed of light in vacuum (m/s)
R_EARTH = 6.371e6         # Mean Earth radius (m)
PHI = (1 + np.sqrt(5)) / 2  # Golden Ratio (~1.618034)


def compute_schumann_modes(max_mode: int = 7, q_factors=None):
    """
    Calculate ideal spherical cavity frequencies and realistic damped Earth-ionosphere
    Schumann resonance modes.
    """
    if q_factors is None:
        # Typical empirical Q-factors for the first 7 Schumann modes
        q_factors = [4.5, 5.2, 5.8, 6.2, 6.5, 6.8, 7.0]

    modes = []
    for n in range(1, max_mode + 1):
        f_ideal = (C / (2 * np.pi * R_EARTH)) * np.sqrt(n * (n + 1))
        q = q_factors[n - 1] if n - 1 < len(q_factors) else 6.5
        # Ionospheric boundary losses shift the observable peak slightly downward
        f_damped = f_ideal * np.sqrt(1 - 1 / (4 * q**2)) * 0.74
        modes.append({
            "mode_n": n,
            "f_ideal_hz": round(f_ideal, 3),
            "f_observed_hz": round(f_damped, 3),
            "q_factor": q,
        })
    return modes


def terrestrial_standing_wave(theta_deg: np.ndarray, mode_n: int = 1, q_factor: float = 5.0):
    """
    Compute normalized standing-wave surface electric field amplitude as a function
    of angular distance theta (0 deg = Wardenclyffe transmitter, 180 deg = Antipode).
    """
    theta_rad = np.deg2rad(theta_deg)
    # Zonal spherical harmonic (m = 0) represented by Legendre polynomial P_n(cos(theta))
    p_n = lpmv(0, mode_n, np.cos(theta_rad))
    # Attenuation envelope across planetary meridian
    attenuation = np.exp(-theta_rad / (2 * q_factor))
    return p_n * attenuation


def spectrum_response(freqs: np.ndarray, modes: list, drive_phi_harmonics: bool = True):
    """
    Simulate the steady-state cavity spectral response (Lorentzian sum) driven by
    a precision solid-state oscillator tuned to Schumann modes and optional Phi sub-harmonics.
    """
    power_spectrum = np.zeros_like(freqs)
    for m in modes:
        f0 = m["f_observed_hz"]
        gamma = f0 / (2 * m["q_factor"])
        weight = 1.0 / m["mode_n"]
        power_spectrum += weight * (gamma**2) / ((freqs - f0) ** 2 + gamma**2)

    if drive_phi_harmonics:
        # Add subtle golden-ratio harmonic sidebands modeling AetherWorld coil coupling
        f_fundamental = modes[0]["f_observed_hz"]
        for k in range(1, 4):
            f_phi = f_fundamental * (PHI**k)
            if f_phi <= freqs[-1]:
                gamma_phi = f_phi / 18.0
                power_spectrum += 0.25 * (gamma_phi**2) / ((freqs - f_phi) ** 2 + gamma_phi**2)

    return power_spectrum / np.max(power_spectrum)


if __name__ == "__main__":
    print("=== Project Wardenclyffe 2.0: Earth-Ionosphere Resonance Model ===\n")
    modes = compute_schumann_modes(max_mode=7)

    print(f"{'Mode (n)':<10} {'Ideal Cavity (Hz)':<20} {'Observed Earth (Hz)':<22} {'Q-Factor':<10}")
    print("-" * 64)
    for m in modes:
        print(f"n = {m['mode_n']:<6} {m['f_ideal_hz']:<20.3f} {m['f_observed_hz']:<22.3f} {m['q_factor']:<10.1f}")

    # Sample standing wave profile from Transmitter (0°) to Antipode (180°)
    angles = np.array([0, 30, 60, 90, 120, 150, 180])
    e_field = terrestrial_standing_wave(angles, mode_n=1, q_factor=modes[0]["q_factor"])

    print("\n=== Fundamental Mode (n=1) Terrestrial Standing Wave Profile ===")
    for deg, val in zip(angles, e_field):
        location = " (Transmitter)" if deg == 0 else (" (Equator/Node)" if deg == 90 else (" (Antipode)" if deg == 180 else ""))
        print(f"Angular Distance {deg:>3}°: Normalized E-field = {val:+.4f}{location}")

    # Compute spectral peak check
    freq_grid = np.linspace(1.0, 50.0, 2000)
    spectrum = spectrum_response(freq_grid, modes, drive_phi_harmonics=True)
    peak_freq = freq_grid[np.argmax(spectrum)]
    print(f"\nDominant Cavity Resonance Peak: {peak_freq:.2f} Hz (Phi-coupled driver active)")
    
