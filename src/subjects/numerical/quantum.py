"""Spin, interference, and ideal two-state and confinement models."""
from math import sin, sqrt

from ._registry import cos_deg, sin_deg, worksheet


@worksheet(("P(+)", "", "cos²(θ/2)"))
def spin_projection(angleDeg):
    """Spin-half probability of up along an axis at angle θ to the prepared up axis"""
    return cos_deg(angleDeg/2)**2,


@worksheet(("I", "a.u.", "I₁+I₂+2√(I₁I₂) cos δ"))
def phase_interference(intensity1, intensity2, phaseDeg):
    """Coherent intensity of two contributions with a relative phase"""
    # Rationalize the amplitude difference at destructive interference.
    u, v = sqrt(intensity1), sqrt(intensity2)
    difference = float(intensity1 - intensity2) / (u+v) if u+v else 0.0
    return difference**2 + 4*u*v*cos_deg(phaseDeg/2)**2,


@worksheet(("P", "", "sin²(Ωt/2)"))
def rabi_transition(rabiRadPerS, seconds):
    """Transition probability from a definite initial state under a resonant two-level drive"""
    return sin(rabiRadPerS * seconds / 2)**2,


@worksheet(("ρ", "1/nm", "(2/L) sin²(nπx/L)"))
def box_density(level, widthNm, positionNm):
    """Probability density in eigenstate n of an infinite well on [0,L]"""
    return float(2 / widthNm) * sin_deg(180 * level * positionNm / widthNm)**2,


@worksheet(("X", "", "sin θ cos φ"), ("Y", "", "sin θ sin φ"), ("Z", "", "cos θ"))
def bloch_vector(polarDeg, azimuthDeg):
    """Cartesian components of the Bloch vector of a pure qubit"""
    s = sin_deg(polarDeg)
    return s*cos_deg(azimuthDeg), s*sin_deg(azimuthDeg), cos_deg(polarDeg)


@worksheet(("V", "", "2√(I₁I₂)/(I₁+I₂)"))
def fringe_visibility(intensity1, intensity2):
    """Two-beam fringe visibility for perfectly coherent sources"""
    return sqrt(4 * intensity1 * intensity2 / (intensity1 + intensity2)**2),
