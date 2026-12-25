"""Numerical classical mechanics in the units of the worksheet contract."""
from math import cos, exp, sqrt, tau

from ._registry import cos_deg, sin_deg, worksheet


@worksheet(("T", "s", "2π√(L/g)"))
def pendulum_period(lengthM, gravityMps2):
    """Small-angle period of an ideal simple pendulum"""
    return tau * sqrt(lengthM / gravityMps2),


@worksheet(("R", "m", "v² sin(2θ)/g"))
def projectile_range(speedMps, angleDeg, gravityMps2):
    """Level-ground range from elevation above horizontal, constant gravity, no drag"""
    return float(speedMps**2 / gravityMps2) * sin_deg(2 * angleDeg),


@worksheet(("W", "J", "F s cos(θ)"))
def work_angle(forceN, distanceM, angleDeg):
    """Work by a constant force given the angle to displacement"""
    return float(forceN * distanceM) * cos_deg(angleDeg),


@worksheet(("T", "s", "2π√(a³/μ)"))
def orbital_period(gmKm3PerS2, semiMajorKm):
    """Kepler period of a bound orbit given GM and semi-major axis"""
    return tau * sqrt(semiMajorKm**3 / gmKm3PerS2),


@worksheet(("x", "m", "A cos(ωt+φ)"))
def harmonic_position(amplitudeM, omegaRadPerS, seconds, phaseRad):
    """Displacement in undamped simple harmonic motion with cosine phase"""
    return float(amplitudeM) * cos(omegaRadPerS * seconds + phaseRad),


@worksheet(("A", "m", "A₀ exp(−λt)"))
def damped_envelope(amplitudeM, decayPerS, seconds):
    """Amplitude envelope of an exponentially damped oscillation"""
    return float(amplitudeM) * exp(-decayPerS * seconds),
