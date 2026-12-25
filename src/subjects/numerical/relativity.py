"""Special relativity and the leading weak-field light deflection."""
from math import atan2, degrees, sqrt, tanh

from ._registry import cos_deg, ln, sin_deg, worksheet


def _rapidity(x):
    # Keep both gaps to the speed of light exact. Converting x first can
    # turn a valid near-light relative speed into exactly 1 or -1.
    speed = abs(x)
    magnitude = ln((1+speed) / (1-speed)) / 2
    return -magnitude if x < 0 else magnitude


@worksheet(("η", "", "atanh(β)"))
def rapidity(beta):
    """Signed collinear rapidity from speed in units of c"""
    return _rapidity(beta),


@worksheet(("v", "c", "tanh(η)"))
def speed_from_rapidity(rapidity):
    """Signed velocity in units of c from rapidity"""
    return tanh(rapidity),


@worksheet(("Δη", "", "atanh(u)−atanh(v)"))
def relative_rapidity(objectBeta, frameBeta):
    """Rapidity of an object as seen in a collinear moving frame"""
    u, v = objectBeta, frameBeta
    return _rapidity((u-v) / (1-u*v)),


@worksheet(("θ′", "°", "acos((cos θ−β)/(1−β cos θ))"))
def aberration(beta, angleDeg):
    """Photon propagation angle from the positive boost axis in the moving frame"""
    # Use half angles to keep the direction accurate near either pole.
    return degrees(2 * atan2(sqrt(1+beta)*sin_deg(angleDeg/2),
                             sqrt(1-beta)*cos_deg(angleDeg/2))),


@worksheet(("K", "MeV", "E₀(1/√(1−β²)−1)"))
def relativistic_kinetic(restEnergyMeV, beta):
    """Relativistic kinetic energy of a massive particle from rest energy and beta"""
    s = sqrt(1 - beta**2)
    return float(restEnergyMeV * beta**2) / (s * (1+s)),


@worksheet(("α", "rad", "2rₛ/b"))
def light_deflection(schwarzschildKm, impactKm):
    """Leading weak-field light deflection for impact parameter at least 100 Schwarzschild radii"""
    return float(2 * schwarzschildKm / impactKm),
