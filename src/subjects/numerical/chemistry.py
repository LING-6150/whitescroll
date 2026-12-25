"""Dimensionless activities, optical absorption and textbook thermodynamics."""
from math import exp, log

from ._registry import ln, worksheet


@worksheet(("pH", "", "−log₁₀(aH)"))
def ph_from_activity(hydrogenActivity):
    """pH from dimensionless hydrogen ion activity"""
    return -ln(hydrogenActivity) / log(10),


@worksheet(("pH", "", "pKa+log₁₀(B/A)"))
def buffer_ph(pKa, baseActivity, acidActivity):
    """Henderson–Hasselbalch pH for a conjugate pair with given activities"""
    return float(pKa) + ln(baseActivity / acidActivity) / log(10),


@worksheet(("A", "", "−log₁₀(T)"))
def beer_lambert(transmittance):
    """Decadic absorbance from transmitted light fraction in (0,1]"""
    return -ln(transmittance) / log(10),


@worksheet(("n", "mol", "n₀ exp(−kt)"))
def first_order_remaining(initialMol, ratePerS, seconds):
    """Amount remaining under first-order decay with a constant rate coefficient"""
    return float(initialMol) * exp(-ratePerS * seconds),


@worksheet(("k", "1/s", "A exp(−Eₐ/(RT))"))
def arrhenius_rate(prefactorPerS, activationJPerMol, gasConstantJPerMolK, temperatureK):
    """First-order Arrhenius rate coefficient at a given absolute temperature"""
    return float(prefactorPerS) * exp(-activationJPerMol / (gasConstantJPerMolK * temperatureK)),


@worksheet(("ΔG°", "J/mol", "−RT ln(K)"))
def equilibrium_gibbs(equilibriumK, gasConstantJPerMolK, temperatureK):
    """Standard molar Gibbs energy change from a dimensionless equilibrium constant"""
    return -float(gasConstantJPerMolK * temperatureK) * ln(equilibriumK),
