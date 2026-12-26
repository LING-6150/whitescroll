"""Constant-speed position graphs on one fixed, closed time interval."""
from fractions import Fraction
from typing import NamedTuple

from ..drawing.figures import array, fields, line, mark, number, rational_label, require, text
from ..lean import guards, runtime as rules
from ..planner import clean
from .geometry import crossing

SPEC = """Use trajectories for the position-time graph of two named objects moving
at constant speeds over the same specified time window from zero. Use duration (end time),
units [time unit, position unit] and tracks, an array in source order of exactly two
{name, initial, speed, direction}. Copy names (up to 8 characters), initial positions,
nonnegative speeds, and units (up to 4 characters each). direction is "+" for increasing
position and "-" for decreasing position. Both speeds must use position units per time
unit. Use only the original inputs. Do not supply computed endpoints or intersections."""


def _label(value, size):
    require(clean(value, size) == value and value.isprintable(), "Use a short literal name or unit.")
    return value


def operands(args):
    """Ordered values for blind source review and the final public snapshot."""
    fields(args, "duration units tracks")
    duration = number(args["duration"])
    require(duration > 0, "Specify a positive time interval.")
    names = []
    values = [str(duration), *[_label(u, 4) for u in array(args["units"], 2, 2)]]
    for row in array(args["tracks"], 2, 2):
        fields(row, "name initial speed direction")
        names.append(_label(row["name"], 8))
        first, speed = number(row["initial"]), number(row["speed"])
        require(speed >= 0 and row["direction"] in ("+", "-"), "Use a nonnegative speed and a direction.")
        values.extend([names[-1], str(first), str(speed), row["direction"]])
    require(guards.distinct(names), "Give the moving objects distinct names.")
    return values


class Motion(NamedTuple):
    segments: list
    meeting: tuple | None
    gap: Fraction
    captions: list[str]


def evaluate(args, zh=False):
    operands(args)
    time, distance = args["units"]
    duration = number(args["duration"])
    end = rational_label(duration)
    captions = [f"0 ≤ t ≤ {end} {time}"]
    segments = []
    for row in args["tracks"]:
        initial, speed = number(row["initial"]), number(row["speed"])
        velocity = speed if row["direction"] == "+" else -speed
        last = rules.affine(initial, velocity, duration)
        segments.append(((0, initial), (duration, last)))
        captions.append(f"{row['name']} · {rational_label(initial)} → {rational_label(last)} {distance}"
                        f" · {rational_label(velocity)} {distance}/{time}")
    # Use the plot engine's exact segment intersection. Coincident segments
    # have no unique solution and are rejected before any preview is shown.
    hit = crossing(*segments[0], *segments[1], segments=True)
    if hit is None:
        answer = "在此时间段内未相遇" if zh else "No meeting in this interval"
    else:
        t, position = hit
        require(rules.contains(0, duration, True, True, t), "Crossing outside the time window.")
        answer = f"t = {rational_label(t)} {time}, x = {rational_label(position)} {distance}"
    gap = abs(segments[0][1][1] - segments[1][1][1])
    return Motion(segments, hit, gap, [*captions, answer])


def render(args, count):
    result = evaluate(args)
    duration = number(args["duration"])
    values = [y for segment in result.segments for _, y in segment]
    lo, hi = min(values), max(values)
    require(hi > lo, "Choose distinguishable positions.")

    def point(t, x):
        return rules.affine(80, 272, t/duration), rules.affine(224, -176, (x-lo)/(hi-lo))

    time, distance = args["units"]
    marks = [mark("arrow","ink",80,224,382,224), mark("arrow","ink",80,224,80,19),
             text(38,48,rational_label(hi),cell=68), text(38,224,rational_label(lo),cell=68),
             text(80,247,"0"), text(350,247,rational_label(duration),cell=84),
             text(38,19,f"x ({distance})",cell=70), text(215,248,f"t ({time})",cell=120),
             text(235,19,result.captions[0],cell=280)]
    ends = [len(marks)]
    for i, segment in enumerate(result.segments):
        color = ("blue", "green")[i]
        marks += [line(color, *point(*segment[0]), *point(*segment[1])),
                  text(200,284+36*i,result.captions[i+1],color,id=f"v{i}",cell=380)]
        ends.append(len(marks))
    if result.meeting is not None:
        marks.append(mark("circle","red",*point(*result.meeting),6))
    marks.append(text(200,365,result.captions[-1],"red",cell=380))
    ends.append(len(marks))
    schedule = [ends[round(3*i/(count-1))] for i in range(count)]
    return marks, schedule, " · ".join(result.captions)


def read(args, zh):
    result = evaluate(args, zh)
    *rows, answer = result.captions
    gap = rational_label(result.gap) + " " + args["units"][1]
    rows.append(("终点间距" if zh else "Final gap") + " = " + gap)
    return [*rows, answer], result.gap
