"""Editable dimensions and calibrated marks on a common physical scale."""
from fractions import Fraction

from ..lean import guards, runtime as rules
from ..planner import verbatim
from .figures import array, exact, fields, flag, inset_data, line, mark, number, require, shade, text


# Preserve the original display for direct tools and saved drawings.
TRAPEZOID_DISPLAY = dict(areas=True, rightAngle=False)


def partition(args):
    fields(args, "top bottom height offset unit", " ".join(TRAPEZOID_DISPLAY))
    for key in TRAPEZOID_DISPLAY.keys() & args.keys():
        flag(args[key])
    top, bottom, height = (number(args[k]) for k in ("top","bottom","height"))
    unit = verbatim(args["unit"], 6, optional=True)
    require(not unit or unit.strip(), "Choose a length unit or an empty string.")
    narrow, wide = sorted((top,bottom))
    require(narrow > 0 and height > 0, "Both bases and the height must be positive.")
    gap = wide - narrow
    left = gap/2 if args["offset"] == "center" else number(args["offset"])
    require(rules.contains(0,gap,True,True,left), "The shorter base must project inside the longer one.")
    return top, bottom, height, left, unit


def trapezoid(args):
    """Area labels stay inside the regions, independently of which base is longer."""
    top, bottom, height, left, unit = partition(args)
    narrow, wide = sorted((top,bottom))
    right = wide-narrow-left
    display = {**TRAPEZOID_DISPLAY, **args}
    scale = min(636/wide, 254/height)
    h, w = height*scale, wide*scale
    require(h>=116 if display["areas"] else h>=48, "The height is too small for the requested marks.")
    x0, x3 = 392-w/2, 392+w/2
    x1, x2 = x0+left*scale, x3-right*scale
    y0, y1 = 200-h/2, 200+h/2
    a,b = (y0,y1) if top<=bottom else (y1,y0)
    out = [line("ink", x0,b, x1,a, x2,a, x3,b, x0,b),
           text((x1+x2)/2, a+(-34 if a<b else 34), exact(narrow)+unit, cell=226),
           text(392, b+(34 if a<b else -34), exact(wide)+unit, cell=226),
           line("blue",732,y0,750,y0,741,y0,741,y1,732,y1,750,y1),
           text(825,200,exact(height)+unit,"blue",cell=142)]
    for x,overhang in ((x1,left),(x2,right)):
        if overhang:
            out.append(line("blue", x,a, x,b))
    if display["rightAngle"]:
        # Put the square inside the rectangular region, on a projected
        # altitude when available. For equal bases the side is the altitude.
        x, dx = (x1, 16) if left or not right else (x2, -16)
        require(x2-x1 >= abs(dx)+4, "The projected base is too narrow for the right-angle mark.")
        y = b-abs(dx) if a < b else b+abs(dx)
        out.append(line("blue", x,y, x+dx,y, x+dx,b))
    if not display["areas"]:
        return out, ""
    parts = rules.sections(narrow, wide, left, height/2)
    suffix = unit+"²" if unit else ""
    answers = []

    def area(value,x,y,width):
        if not value:
            return
        label = exact(value)+suffix
        require(width>=max(36,12*len(label)), "A region is too narrow for its area label.")
        out.append(text(x,y,label,"green",cell=round(float(width),3)))
        answers.append(label)

    # At three quarters of the altitude a side triangle has three quarters
    # of its base width. Reserve a margin for the text's vertical extent.
    y = (a+3*b)/4
    area(parts[0], x1-(x1-x0)*.30, y, (x1-x0)*.52)
    area(parts[1], (x1+x2)/2, 200, x2-x1-14)
    area(parts[2], x2+(x3-x2)*.30, y, (x3-x2)*.52)
    return out, " · ".join(answers)


def _unit(name):
    require(isinstance(name,str) and name in rules.UNITS, "Choose a supported metric unit.")
    return rules.UNITS[name]


def calibration(args):
    fields(args, "scales level vessel")
    require(type(args["vessel"]) is bool, "Specify whether to draw a vessel.")
    level = args["level"]
    fields(level, "value unit")
    family, factor = _unit(level["unit"])
    amount = number(level["value"])*factor
    rows, bounds = [], None
    for row in array(args["scales"],1,2):
        fields(row, "unit start end step")
        kind, multiplier = _unit(row["unit"])
        require(kind==family, "Use one physical quantity for all scales and the level.")
        low, high, step = (number(row[k]) for k in ("start","end","step"))
        require(low<high and step>0, "Use an increasing scale with positive steps.")
        require(not args["vessel"] or low==0, "The bottom of a vessel must be zero.")
        count = (high-low)/step
        require(count.denominator==1 and 1<=count<=8, "Use 1–8 equal, complete intervals per scale.")
        physical = low*multiplier, high*multiplier
        if bounds is not None:
            require(rules.aligned(*bounds,*physical), "The two scales must have the same physical endpoints.")
        else:
            bounds = physical
        rows.append((row["unit"],low,high,step,int(count),amount/multiplier))
    require(guards.distinct([r[0] for r in rows]), "Use a different unit on each side.")
    start, end = bounds
    require(rules.contains(start,end,True,True,amount), "The level is outside the scales.")
    return rows, rules.ARITHMETIC["divide"](amount-start,end-start)


def gauge(args):
    """Every tick and the fill use the same increasing vertical axis."""
    rows, fraction = calibration(args)
    def y(t):
        return rules.affine(360,-320,t)
    surface = y(fraction)
    require(not fraction or 360-surface >= 4, "The level is too small to shade visibly.")
    out = []
    if args["vessel"]:
        out += [line("ink",262,19,300,40,300,360,600,360,600,40,600,19),
                line("ink",600,70,649,70,665,91,665,260,649,282,600,282)]
    else:
        out.append(mark("box","ink",300,40,300,320))
    # A stroke holds at most 48 rows under the shared point limit.
    remaining = int((360-surface)/4)
    while remaining:
        n = min(remaining,48)
        out.append(shade("blue",304,360-4*remaining,292,n))
        remaining -= n
    out.append(line("red",288,surface,612,surface))
    captions = []
    for i,(unit,low,high,step,count,reading) in enumerate(rows):
        x, tick, label = (300,324,164) if i==0 else (600,576,780)
        for j in range(count+1):
            value = rules.affine(low,step,j)
            pos = y(Fraction(j,count))
            hue = "red" if value==reading else "ink"
            out += [line(hue,x,pos,tick,pos), text(label,pos,exact(value)+" "+unit,hue,cell=196)]
        captions.append(exact(reading)+" "+unit)
    title = " = ".join(captions)
    require(len(title)<=34, "The level label is too wide.")
    out.append(text(450,18,title,"red",cell=272))
    return out, title

# Each registered drawing uses its own parser for supervision and MCP.
READERS = {"trapezoid":partition, "gauge":calibration, "inset":inset_data}


def dimensions(reading):
    """The independent reader classifies the longer side before mapping to screen order."""
    args = {k:v for k,v in reading.items() if k!="evidence"}
    if "longer" in args:
        side = args.pop("longer")
        wide, narrow = args.pop("wide"), args.pop("narrow")
        require(rules.selected(number(narrow), number(wide), side in ("upper","lower"),
                               side=="equal", False), "The base lengths must agree with their orientation.")
        args["top"], args["bottom"] = (wide,narrow) if side=="upper" else (narrow,wide)
    return args


def operands(value):
    """Canonicalize integer and decimal notation without reordering arrays."""
    if type(value) in (int,float):
        return number(value).as_integer_ratio()
    if isinstance(value,dict):
        return {k:operands(v) for k,v in value.items()}
    if isinstance(value,list):
        return [operands(v) for v in value]
    return value
