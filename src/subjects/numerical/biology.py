"""Ecological indices, demographic models and light in a canopy."""
from math import exp, expm1, fsum, log

from ._registry import ln, worksheet


@worksheet(("H", "nat", "−Σ pᵢ ln(pᵢ)"))
def shannon_diversity(group1, group2, group3):
    """Shannon diversity of three census groups in nats, omitting empty groups"""
    counts = group1, group2, group3
    total = sum(counts)
    return -fsum(float(n/total) * ln(n/total) for n in counts if n),


@worksheet(("S′", "", "S(B/A)ᶻ"))
def species_area(species, areaKm2, newAreaKm2, exponent):
    """Expected species richness from a power-law species–area relation"""
    return float(species) * exp(float(exponent) * ln(newAreaKm2 / areaKm2)),


@worksheet(("N", "", "N₀ exp(rt)"))
def population_projection(population, annualRate, years):
    """Expected census under a constant continuous annual per-capita rate"""
    return float(population) * exp(annualRate * years),


@worksheet(("t₂", "yr", "ln(2)/ln(λ)"))
def population_doubling(annualMultiplier):
    """Doubling time of a population with constant annual multiplication factor above one"""
    return log(2) / ln(annualMultiplier),


@worksheet(("N", "", "K/(1+(K/N₀−1) exp(−rt))"))
def population_logistic(population, capacity, annualRate, years):
    """Expected population in the continuous logistic model with fixed carrying capacity"""
    # Positive terms even when the initial population exceeds carrying capacity.
    t = -annualRate * years
    weight = exp(t)
    return float(capacity) / (-expm1(t) + float(capacity/population) * weight),


@worksheet(("T", "", "exp(−kL)"))
def canopy_light(extinction, leafAreaIndex):
    """Fraction of incident light transmitted through a uniform leaf canopy"""
    return exp(-extinction * leafAreaIndex),
