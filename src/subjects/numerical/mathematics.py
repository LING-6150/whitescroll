"""Logarithms, normal probabilities and planar geometry."""
from math import atan2, degrees, erfc, hypot, pi, sqrt, tan

from ...lean import runtime
from ._registry import PiFactors, ln, worksheet


@worksheet(("x₋", "", "(−b−√(b²−4ac))/(2a)"), ("x₊", "", "(−b+√(b²−4ac))/(2a)"))
def quadratic_roots(a, b, c):
    """Both real roots of ax²+bx+c=0, including a repeated root twice"""
    # Keep the discriminant exact until the square root. Compute the branch
    # with like signs first and obtain its partner from the product c/a.
    disc = b*b - 4*a*c
    if not disc:
        root = float(-b / (2*a))
        return root, root
    radical = sqrt(disc)
    q = -(float(b) + (radical if b >= 0 else -radical)) / 2
    direct, partner = q / float(a), float(c) / q
    return (direct, partner) if b >= 0 else (partner, direct)


@worksheet(("hypotenuse", "", "√(a²+b²)"), ("inradius", "", "ab/(a+b+√(a²+b²))"))
def right_triangle(legA, legB):
    """Hypotenuse and incircle radius from the two positive legs of a right triangle"""
    hypotenuse = hypot(legA, legB)
    return hypotenuse, float(legA * legB) / (float(legA + legB) + hypotenuse)


@worksheet(("y", "", "ln(x)/ln(b)"))
def log_base(value, base):
    """Logarithm of a positive value in a positive base other than one"""
    return ln(value) / ln(base),


@worksheet(("r", "", "√(x²+y²)"), ("θ", "°", "atan2(y,x)"))
def polar_coordinates(x, y):
    """Polar coordinates with principal angle in degrees from the positive x-axis"""
    return sqrt(x*x + y*y), degrees(atan2(y, x))


@worksheet(("P(X≤x)", "", "erfc((μ−x)/(σ√2))/2"))
def normal_cdf(value, mean, stdDev):
    """Cumulative probability of a normal variable at a given value"""
    return erfc(float((mean - value) / stdDev) / sqrt(2)) / 2,


@worksheet(("θ", "°", "acos((a²+b²−c²)/(2ab))"))
def triangle_angle(sideA, sideB, opposite):
    """Interior angle between two sides opposite the third side of a triangle"""
    a, b, c = sideA, sideB, opposite
    four_area = sqrt((a+b+c)*(a+b-c)*(a+c-b)*(b+c-a))
    return degrees(atan2(four_area, a*a + b*b - c*c)),


@worksheet(("A", "", "n a²/(4 tan(π/n))"))
def regular_polygon(sides, side):
    """Area of a regular polygon from its side length and number of sides"""
    return float(sides * side**2 / 4) / tan(pi / float(sides)),


@worksheet(("s", "", "πrθ/180"), ("A", "", "πr²θ/360"))
def circular_sector(radius, angleDeg):
    """Arc length s and sector area A in terms of π from radius and central angle in degrees"""
    share = runtime.ARITHMETIC["divide"](angleDeg, 360)
    return PiFactors(runtime.sector_factors(radius, share))
