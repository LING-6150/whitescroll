"""Save every figure the demo's first screen can show, computed by the real engine."""
import re

from .drawing.vectors import RAMP, ramp_diagram
from .engine import intent_verification
from .lean import guards
from .mcp_tools import TOOLS
from .subjects import optics, science

# The page never fills a gap. A reason the engine gives for not drawing a case
# must be listed here, so a new one stops the build instead of going unexplained.
REFUSALS = {
    "The full shadow ends before reaching the receiver.":
        "At this distance the Moon looks smaller than the Sun, so no full shadow reaches Earth. "
        "That is an annular eclipse. Drawing a total one would be wrong.",
    "Both shadow boundaries must intersect the receiving sphere.":
        "The partial shadow would spill past the edge of Earth, which this kind of diagram does not cover yet.",
    "The shadow footprint is too small to show at this scale.":
        "A sliver of total eclipse still reaches Earth, but it is too thin to see at this size.",
    "The supplied scale cannot be shown clearly on this board.":
        "The Moon and Earth would nearly touch at this size.",
}
SUN, EARTH, TOTAL = 60, 110, 640
DISTANCES, MOONS = range(165, 331), range(14, 47, 2)
VOLTS, OHMS = range(3, 25, 3), range(1, 21)
MASSES = [half / 2 for half in range(1, 21)]
FRICTIONS = [round(step / 20, 2) for step in range(21)]
MISMATCH = "The independent readings disagreed on the requested outputs."


def rounded(points):
    return [round(value, 1) for value in points]


def shadow_args(moon, distance):
    return dict(source="Sun", blocker="Moon", receiver="Earth", surface="sphere",
                umbra="Total eclipse", penumbra="Partial eclipse",
                geometry=dict(sourceRadius=SUN, blockerRadius=moon, receiverRadius=EARTH,
                              sourceDistance=TOTAL - distance, receiverDistance=distance))


def eclipse():
    reasons, rows = list(REFUSALS), []
    for distance in DISTANCES:
        row = []
        for moon in MOONS:
            try:
                marks = {item["id"]: item["points"] for item in optics.shadow(shadow_args(moon, distance))
                         if "id" in item}
            except ValueError as error:
                if str(error) not in REFUSALS:
                    raise
                row.append(reasons.index(str(error)))
                continue
            # The page draws the three bodies itself. Stop if the engine moves them.
            if (marks["source"], marks["blocker"], marks["receiver"]) != (
                    [130, 180, SUN], [770 - distance, 180, moon], [770, 180, EARTH]):
                raise ValueError("The eclipse layout changed. Update web/demo/start-figures.js.")
            # The other two boundary rays mirror these about y = 180.
            row.append(rounded(marks["ray0"] + marks["outer0"]))
        rows.append(row)
    return dict(sun=SUN, earth=EARTH, total=TOTAL, distances=[*DISTANCES], moons=[*MOONS], rows=rows,
                refusals=[dict(message=message, why=why) for message, why in REFUSALS.items()])


def circuit():
    def reading(volts, ohms):
        steps = science.solve(dict(op="series_dc", title="Series", args=dict(volts=volts, ohms=ohms)))["steps"]
        current = re.search(r"= ([^=]+) A$", steps[1])[1]
        return "|".join([current, *(re.search(r"→ (.+) V$", step)[1] for step in steps[2:])])

    drawing = TOOLS["render_relationships"].call(science.series_schematic(
        dict(op="series_dc", title="Series", args=dict(volts=12, ohms=[4, 8]))))
    paths = re.findall(r'<path d="([^"]+)" fill="none" stroke="(#\w+)"', drawing["svg"])
    if len(paths) != 4:
        raise ValueError("The circuit drawing changed. Update web/demo/start-figures.js.")
    return dict(volts=[*VOLTS], ohms=[*OHMS], paths=paths,
                rows=[[[reading(volts, [first, second]) for second in OHMS] for first in OHMS] for volts in VOLTS])


def ramp():
    names = "weight", "normal", "friction", "net", "acceleration"

    def reading(mass, mu, motion):
        facts, groups = ramp_diagram(dict(mass=f"{mass:g}", gravity="9.8", mu=f"{mu:.2f}", motion=motion), "map")
        ends = {item["color"]: rounded(item["points"][2:])
                for group in groups for item in group if item["type"] == "arrow"}
        return [*(facts[name] for name in names), ends["blue"], ends["green"], ends.get("red")]

    return dict(center=RAMP["center"], ramp=RAMP["ramp"], block=RAMP["block"], masses=MASSES, frictions=FRICTIONS,
                rows={motion: [[reading(mass, mu, motion) for mu in FRICTIONS] for mass in MASSES]
                      for motion in ("up", "down")})


def target_check():
    """Save the shared rule's verdict for each pair of requested and supplied outputs."""
    cart = science.solve(dict(op="motion_1d", title="Motion",
                              args=dict(initialMps=7, accelerationMps2=-2, seconds=5)))
    if [(row["symbol"], row["value"]) for row in cart["readings"]] != [("v", "-3"), ("Δx", "10")]:
        raise ValueError("The cart example changed. Update web/demo/start.html.")
    if MISMATCH not in intent_verification.__loader__.get_source(intent_verification.__name__):
        raise ValueError("The mismatch message changed.")
    outputs = "Δx", "v"
    return dict(message=MISMATCH, pairs={f"{asked}/{given}": bool(guards.ordered_rows([asked], [given]))
                                         for asked in outputs for given in outputs})


def figures():
    return dict(eclipse=eclipse(), circuit=circuit(), ramp=ramp(), check=target_check())
