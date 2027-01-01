"""Editable planar figures and anchored objects on the shared board canvas."""
from fractions import Fraction
from math import ceil, floor, hypot, isqrt, log10

from ..subjects import geometry
from . import constraints, layers, plane_work
from .figures import PALETTE, array, fields, fmt, line, mark, number, quadratic_samples, require, text
from .figures import flag, rational_label
from ..lean import guards, runtime
from ..lean.runtime import affine
from ..planner import verbatim

ARITY = {"midpoint": 2, "foot": 3, "intersection": 4, "reflection": 1, "translation": 1}
TRANSFORMS = {"reflection": "line", "translation": "delta"}
AXIS_LINES = {"xAxis": ("y", 0), "yAxis": ("x", 0)}
POSITIONS = {"left": 0, "center": Fraction(1,2), "right": 1}
CURVE_FEATURES = ("vertex", "zeros", "yIntercept", "endpoints", "symmetryAxis", "intersections")
# Two additional strokes have distinct colors and fit in the nine-row legend.
LINE_LIMIT = 2


def construct(points, items):
    """Add named results in dependency order, collecting their supporting segments."""
    lines, angles, lengths = [], [], []
    for item in array(items, 0, 4):
        kind = item.get("kind") if isinstance(item, dict) else None
        require(isinstance(kind, str) and kind in ARITY, "Unknown construction.")
        fields(item, ("kind name refs " + TRANSFORMS.get(kind, "")).rstrip())
        name = verbatim(item["name"], 8)
        require(name not in points, "A construction must introduce a new name.")
        refs = array(item["refs"], ARITY[kind], ARITY[kind])
        require(all(isinstance(k,str) and k in points for k in refs), "Reference only previously defined points.")
        args = [points[k] for k in refs]
        if kind in TRANSFORMS:
            value = transform(args[0],kind,item[TRANSFORMS[kind]])
        elif kind == "midpoint":
            a, b = args
            require(not runtime.aligned(*a,*b), "A midpoint needs a nonzero segment.")
            value = geometry.at(a, geometry.delta(a,b), Fraction(1,2))
            lines.append((a,b))
        elif kind == "intersection":
            a,b,c,d = args
            value = geometry.crossing(a,b,c,d)
            require(value is not None, "The lines must have a unique intersection.")
            for u,v in ((a,b),(c,d)):
                lines.append((min(u,v,value),max(u,v,value)))
        else:
            p,a,b = args
            value = geometry.perpendicular(p,a,b)
            require(value != p, "The point is already on the line.")
            lines.extend([(min(a,b,value),max(a,b,value)),(p,value)])
            angles.append((p,value,a if value != a else b))
            dx, dy = geometry.delta(p, value)
            distance = fmt(hypot(dx, dy))
            relation = "=" if Fraction(distance)**2 == dx*dx + dy*dy else "≈"
            lengths.append(f"|{refs[0]}{name}| {relation} {distance}")
        require(max(map(abs,value)) <= 1000000, "Construction exceeds the coordinate range.")
        points[name] = value
    return lines, angles, lengths


def mirror_line(line):
    """Named axes specify the running coordinate. Equations specify the fixed one."""
    if isinstance(line, str):
        require(line in AXIS_LINES, "Use a named coordinate axis or a line equation.")
        return AXIS_LINES[line]
    return guide_lines([line])[0]


def reflected(point, line):
    """Use Geometry.mirror_spec in the normal/tangent frame of the given line."""
    axis, fixed = mirror_line(line)
    normal = 0 if axis == "x" else 1
    image = list(point)
    image[normal] = affine(-point[normal], 2, fixed)
    return tuple(image)


def transform(point, kind, operand):
    if kind == "reflection":
        return reflected(point, operand)
    require(kind == "translation", "Unknown point transformation.")
    return geometry.at(point, tuple(map(number, array(operand,2,2))), 1)


def guide_lines(items):
    result = []
    for item in array(items, 0, 4):
        fields(item, "axis value")
        require(item["axis"] in ("x", "y"), "Choose the fixed x or y coordinate.")
        pair = item["axis"], number(item["value"])
        require(pair not in result, "Declare each reference line once.")
        result.append(pair)
    return result


def guide_defaults(paths, points):
    """Axes and full lines already represented by a requested horizontal or vertical side."""
    defaults = set(AXIS_LINES.values())
    for start,end in path_segments(paths,points):
        for axis,a,b in zip(("x","y"),points[start],points[end],strict=True):
            if guards.ordered_rows([str(a)],[str(b)]):
                defaults.add((axis,a))
    return sorted(defaults)


def curve_data(curve):
    """Validate original equations independently of the drawing window."""
    fields(curve, "coefficients domain features", "lines")
    coeff = tuple(map(number,array(curve["coefficients"],3,3)))
    require(coeff[0], "Use a quadratic with nonzero leading coefficient.")
    domain = curve["domain"]
    if domain != "auto":
        domain = tuple(map(number,array(domain,2,2)))
        require(domain[0] < domain[1], "Use a nonempty increasing domain.")
    features = array(curve["features"],0,len(CURVE_FEATURES))
    require(all(isinstance(k,str) for k in features) and guards.selection(list(CURVE_FEATURES),features),
            "Choose distinct curve features.")
    lines = []
    if "lines" in curve:
        for item in array(curve["lines"],1,LINE_LIMIT):
            fields(item, "slope intercept")
            pair = number(item["slope"]),number(item["intercept"])
            require(pair not in lines, "Give each line only once.")
            lines.append(pair)
    require("intersections" not in features or lines, "Give the lines to intersect with the quadratic.")
    require("endpoints" not in features or domain != "auto", "Supply the endpoints to label.")
    return coeff,domain,sorted(features),sorted(lines)


def _roots(coeff, domain):
    """Get the real roots of a quadratic, checking exact roots against the original polynomial."""
    (disc,_),(vx,_),_ = runtime.library("quadratic_vertex",coeff)
    if disc < 0:
        return {}
    root = Fraction(isqrt(disc.numerator),isqrt(disc.denominator))
    exact = root*root == disc
    if not exact:
        # Keep enough decimal guard digits to distinguish binary64 inputs.
        # Still reject any mark whose interval side cannot be certified.
        scale = 10**40
        n, d = disc.numerator * scale**2, disc.denominator
        ticks = isqrt(n // d)
        require(runtime.root_floor(n, d, ticks), "Invalid discriminant enclosure.")
        root = Fraction(ticks, scale)
    result = {}
    for sign in (-1,1):
        x = vx+sign*root/(2*coeff[0])
        require(not exact or runtime.library("quadratic_derivative",(*coeff,x))[0][0]==0,
                "Inconsistent quadratic root.")
        if not exact:
            # Over the rationals neither endpoint can equal this irrational root.
            # Reflect the comparison for the lower branch about the vertex.
            if domain != "auto":
                for boundary in domain:
                    gap = sign * 2 * coeff[0] * (boundary - vx)
                    require(x != boundary and runtime.above_root(disc, gap) ==
                            (sign * coeff[0] * (boundary - x) > 0),
                            "The rounded root cannot be separated from an interval boundary.")
            require(x != vx and x not in result, "The plotted roots cannot be distinguished.")
        result[x] = not exact
    return result


def _line_caption(m,k, symbols=("x","y")):
    x,y = symbols
    if not m:
        return y+" = "+rational_label(k)
    slope = "" if m == 1 else "-" if m == -1 else rational_label(m)
    return y+" = "+slope+x+((" + " if k>0 else " - ")+rational_label(abs(k)) if k else "")


def quadratic(curve, work=None):
    """Use one transform for the curve, affine lines, axis and every labeled point."""
    coeff,domain,features,lines = curve_data(curve)
    (disc,_),(vx,_),(vy,_) = runtime.library("quadratic_vertex",coeff)
    worksheet = plane_work.curve_fields(work) if work is not None else None
    solve = worksheet[2] if worksheet else []
    if solve:
        require(domain != "auto", "Give an explicit interval for the quadratic worksheet.")
        turning = plane_work.turning_extremum(coeff[0], *domain, vx)
        features = set(features)
        if "vertex" in solve or turning in solve:
            features.add("vertex")
        if "zeros" in solve or "laterZero" in solve:
            features.add("zeros")
        if "yIntercept" in solve:
            features.add("yIntercept")
    a,b,c = coeff
    zeros = _roots(coeff, domain) if domain == "auto" or "zeros" in features else {}
    crossings = {}
    for m,k in lines:
        residual = (a,*runtime.residual(b,c,m,k))
        for x,approx in _roots(residual, domain).items():
            y = affine(k,m,x)
            require(x not in crossings or crossings[x][0] == y, "Indistinguishable intersection coordinates.")
            crossings[x] = y,approx

    if domain == "auto":
        # Fit all finite landmarks even if their captions are hidden.
        xs = [Fraction(0), vx, *zeros, *crossings]
        pad = max(Fraction(1), (max(xs)-min(xs))/4)
        low,high = min(xs)-pad,max(xs)+pad
    else:
        low,high = domain
    values = quadratic_samples(coeff,low,high)
    labels = {}

    def label(x,y,approx=False):
        values[x] = y
        show = rational_label if worksheet and not approx else fmt
        labels[x] = ("≈ " if approx else "") + f"({show(x)}, {show(y)})"

    if low <= vx <= high:
        values[vx] = vy
    if "vertex" in features or "symmetryAxis" in features:
        require(low <= vx <= high, "The vertex is outside the requested domain.")
    if "vertex" in features:
        label(vx,vy)
    if "yIntercept" in features:
        require(low <= 0 <= high, "The domain excludes the vertical axis.")
        label(Fraction(0),c)
    if "endpoints" in features:
        for x in (low,high):
            label(x,values[x])
    visible = []
    if "zeros" in features:
        require(zeros, "The quadratic has no real zeros.")
        visible = [x for x in zeros if low <= x <= high]
        require(visible, "The domain contains no real zeros.")
        for x in visible:
            label(x,0,zeros[x])
    for x,(y,approx) in crossings.items():
        if low <= x <= high:
            values[x] = y
            if "intersections" in features:
                label(x,y,approx)

    steps = []
    if worksheet:
        axes, steps = plane_work.quadratic_steps(
            coeff, (low,high), (vx,vy), disc, visible, not any(zeros.values()), worksheet, values)
    width = 418 if worksheet else 464
    xmin,xmax = min(0,low),max(0,high)
    strokes = [(affine(k,m,low),affine(k,m,high)) for m,k in lines]
    ys = [0,*values.values(),*(y for pair in strokes for y in pair)]
    ymin,ymax = min(ys),max(ys)
    require(ymax > ymin, "The curve needs a nonzero vertical extent.")
    def xy(x,y):
        return 100+width*(x-xmin)/(xmax-xmin),320-262*(y-ymin)/(ymax-ymin)
    ox,oy = xy(0,0)
    left,right = xy(low,0)[0],xy(high,0)[0]
    require(right-left>=100, "Choose an interval visible at the scale of the axes.")
    drawing = [mark("arrow","ink",68,oy,542 if worksheet else 601,oy),mark("arrow","ink",ox,349,ox,26)]
    if worksheet:
        drawing.extend([text(594,oy,axes[0],cell=96),text(ox+64,21,axes[1],cell=120)])
    else:
        drawing.extend([text(620,oy,"x"),text(ox+21,26,"y")])
    for x,u in ((low,left),(high,right)):
        drawing.extend([line("ink",u,oy-5,u,oy+5),text(u,373,fmt(x),cell=110)])
    for y in (ymin,ymax):
        v = xy(0,y)[1]
        drawing.extend([line("ink",ox-5,v,ox+5,v),text(44,v,fmt(y),cell=84)])

    legend = []
    symbols = worksheet[0] if worksheet else ("x", "y")
    for (m,k),(start,end),color in zip(lines,strokes,("green","red")[:len(lines)],strict=True):
        drawing.append(line(color,*xy(low,start),*xy(high,end)))
        legend.append((_line_caption(m,k,symbols),color,None))
    if "symmetryAxis" in features:
        drawing.append(line("purple",*xy(vx,ymin),*xy(vx,ymax)))
        legend.append((symbols[0]+" = "+rational_label(vx),"purple",None))
    drawing.append(line("blue",*(v for pair in sorted(values.items()) for v in xy(*pair))))
    placed = []
    for i,x in enumerate(sorted(labels)):
        u,v = xy(x,values[x])
        require(all(hypot(u-p,v-q)>=14 for p,q in placed), "Curve labels are too close at this scale.")
        placed.append((u,v))
        key,color = f"pt{i}",PALETTE[(i+1)%len(PALETTE)]
        drawing.append(mark("circle",color,u,v,6,id=key))
        legend.append((labels[x],color,key))
    if worksheet:
        plane_work.legend(steps, len(legend))
        legend.extend((row,"ink",None) for row in steps)
    else:
        require(len(legend)<=9, "Too many curve labels. Select fewer features.")
    spacing = min(44,370/max(1,len(legend))) if worksheet else min(48,320/max(1,len(legend)-1))
    for i,(caption,color,key) in enumerate(legend):
        drawing.append(text(772 if worksheet else 758,200+spacing*(i-(len(legend)-1)/2),
                            caption,color,cell=244 if worksheet else 268,
                            **({"owner":key} if key else {})))
    return drawing, "\n".join(steps) if steps else ", ".join(labels[x] for x in sorted(labels))


def path_segments(paths, points, *, supporting=()):
    """Return undirected edges beyond the strokes already drawn by construct.

    The reading schema supplies only names. Once coordinates are available,
    reject an edge whose two named vertices occupy the same position.
    Only an exact endpoint pair duplicates a stroke, never a partial overlap.
    """
    drawn = {tuple(sorted(pair)) for pair in supporting}
    edges = []
    for path in array(paths,0,8):
        ids = array(path,2,9)
        require(all(isinstance(k,str) and k in points for k in ids), "Path endpoints need named points.")
        for a,b in zip(ids,ids[1:]):
            require(a != b, "Consecutive vertices must be distinct.")
            if isinstance(points, dict):
                require(not runtime.aligned(*points[a], *points[b]), "A segment must have nonzero length.")
            if not drawn or tuple(sorted((points[a],points[b]))) not in drawn:
                edges.append(tuple(sorted((a,b))))
    return list(dict.fromkeys(edges))


def intercept_line(args):
    """Bind a single line to its supplied equation or two distinct source points."""
    pair = isinstance(args, dict) and "through" in args
    fields(args, ("through" if pair else "a b c") + " xName yName drawLine")
    flag(args["drawLine"])
    if not pair:
        return layers.normalized_line(args)
    (x, y), (u, v) = (tuple(map(number, array(row, 2, 2))) for row in array(args["through"], 2, 2))
    require(not runtime.aligned(x, y, u, v), "Specify two distinct points to determine the line.")
    equation = y-v, u-x, u*y-x*v
    require(runtime.line_mark(*equation, x, y) and runtime.line_mark(*equation, u, v),
            "The line must pass through both supplied points.")
    return equation


def axis_points(args):
    """Solve the named axis cuts of a*x + b*y = c using exact rationals."""
    return _axis_points(args, intercept_line(args))


def _axis_points(args, equation):
    a, b, c = equation
    cuts = {}
    for axis, k in (("x", a), ("y", b)):
        name = verbatim(args[axis+"Name"], 8, optional=True)
        if not name:
            continue
        require(name.strip() and name not in cuts, "Give each intercept a distinct name.")
        require(k != 0, f"The {axis}-axis intersection is not unique or does not exist.")
        t = runtime.solve(runtime.ARITHMETIC["divide"](Fraction(1), k), Fraction(), c)
        point = (t, Fraction()) if axis == "x" else (Fraction(), t)
        value, other = point if axis == "x" else point[::-1]
        require(runtime.axis_cut(k, c, value, other),
                "The proposed point failed its axis equation.")
        cuts[name] = point
    require(cuts, "Name at least one requested intercept.")
    return cuts


def _point_labels(points):
    """Only the final display groups names. References retain their exact coordinates."""
    positions = []
    for name, point in points.items():
        for coords, names in positions:
            if runtime.aligned(*coords, *point):
                names.append(name)
                break
        else:
            positions.append((point, [name]))
    result = {}
    for coords, names in positions:
        caption = ", ".join(names)
        require(caption not in result, "Use unambiguous point names in the coordinate labels.")
        result[caption] = coords
    return result

def intercepts(args):
    equation = intercept_line(args)
    cuts = _axis_points(args, equation)
    facts = []
    for name, point in cuts.items():
        facts.append(f"{name} ({rational_label(point[0])}, {rational_label(point[1])})")
    points = _point_labels(cuts)
    drawing, _ = _coordinate_drawing(points, [], [], [], [], "0",
                                     equation=equation if args["drawLine"] else None, both_axes=True)
    return drawing, ", ".join(facts)


def _clip_line(equation, left, right, low, high):
    """Clip in data space before converting to board coordinates."""
    a, b, c = equation
    ends = set()
    if b:
        for x in (left, right):
            y = (c-a*x)/b
            if low <= y <= high:
                ends.add((x, y))
    if a:
        for y in (low, high):
            x = (c-b*y)/a
            if left <= x <= right:
                ends.add((x, y))
    require(len(ends) == 2, "The line cannot be displayed at this scale.")
    return tuple(sorted(ends))


def oblique_projection(args, equation):
    """Project onto the given equation in exact data coordinates before drawing."""
    p = tuple(map(number, array(args["point"], 2, 2)))
    name = verbatim(args.get("name", "P"), 8)
    label = verbatim(args["footName"], 8) if "footName" in args else ""
    require(label != name, "Use distinct names for the input point and its foot.")
    a, b, c = equation
    # The origin of this parametrization is internal, never a supplied point.
    anchor = (Fraction(0), c / b)
    direction = (b, -a)
    foot = geometry.perpendicular(p, anchor, geometry.at(anchor, direction, 1))
    diff = geometry.delta(foot, p)
    require(runtime.line_mark(*equation, *foot) and runtime.project(*direction, *diff)[0] == 0,
            "The perpendicular foot does not match the supplied line.")
    require(foot != p, "The point already lies on the line.")
    require(max(map(abs, foot)) <= 1000000, "Construction exceeds the coordinate range.")
    scene = layers.Frame()
    scene.lines.append((equation, "purple"))
    scene.label(p, "blue", name)
    scene.label(foot, "red", label)
    # Pick a reference along the line at least as far as the point for the
    # right-angle marker. This is not an extra vertex or a displayed length.
    other = geometry.at(foot, direction, sum(map(abs, diff)) / max(map(abs, direction)))
    distance = fmt(hypot(*diff))
    length = ("|" + name + label + "|" if label else "d") + " ≈ " + distance
    marks, _ = _coordinate_drawing({p:p, foot:foot}, [(p, foot)], [(p, foot, other)],
                                    [length], [], "0", both_axes=True, scene=scene)
    coords = ", ".join(map(rational_label, foot))
    return marks, f"{label}({coords}) · {length}"


def plane(args, *, validate_only=False):
    if isinstance(args, dict) and "layers" in args:
        scene = layers.frame(args)
        # A marker can carry several names or only its exact coordinates.
        points = {p:p for p in scene.names}
        return _coordinate_drawing(points, [], [], [], [], "0", both_axes=True, scene=scene)
    if isinstance(args,dict) and "curve" in args:
        fields(args,"curve","work")
        if "work" in args:
            require(isinstance(args["work"],dict), "Expected quadratic working fields.")
        if validate_only:
            curve_data(args["curve"])
            if "work" in args:
                plane_work.curve_fields(args["work"], pending=True)
            return
        return quadratic(args["curve"],args.get("work"))
    fields(args, "points", "paths origin construct guides work")
    guides = guide_lines(args.get("guides", []))
    raw = args["points"]
    require(isinstance(raw,dict) and 1 <= len(raw) <= 8, "Supply 1–8 named points.")
    points = {verbatim(k,8): tuple(map(number,array(v,2,2))) for k,v in raw.items()}
    given = points.copy()
    segments, angles, lengths = construct(points,args.get("construct",[]))
    require(len(points) <= 8, "Show at most eight points including constructed points.")
    origin = verbatim(args.get("origin","0"), 8)
    require(origin not in points or points[origin] == (0,0), "The origin must be at (0,0).")
    edges = path_segments(args.get("paths",[]),points,supporting=segments)
    segments.extend((points[a],points[b]) for a,b in edges)
    segments = list(dict.fromkeys(tuple(sorted(pair)) for pair in segments))
    require(len(segments) <= 12, "Show at most twelve distinct segments.")
    labels = _point_labels(points)
    if validate_only:
        if "work" in args:
            plane_work.point_fields(args["work"], given, pending=True)
        return
    if "work" in args:
        steps = plane_work.point_steps(args["work"], given)
        if args["work"]["unit"]:
            lengths = [row + " " + args["work"]["unit"] for row in lengths]
        plane_work.legend(steps, len(labels)+len(lengths)+len(guides))
        lengths.extend(steps)
    drawing, answer = _coordinate_drawing(labels, segments, angles, lengths, guides, origin,
                                           exact_coordinates="work" in args)
    return drawing, "\n".join(lengths) if "work" in args else answer


def _coordinate_drawing(points, segments, angles, lengths, guides, origin, *, equation=None, both_axes=False,
                        scene=None, exact_coordinates=False):
    display = rational_label if both_axes or exact_coordinates else fmt

    # Use one scale in both directions so a right angle stays a right angle.
    extent = scene.extent if scene else points.values()
    xs,ys = zip((0,0), *extent, *((v,0) if k=="x" else (0,v) for k,v in guides))
    span = max((max(xs)-min(xs))/9, (max(ys)-min(ys))/6)
    require(not span or span >= Fraction(1,10**12), "Choose larger units for the axes.")
    base = Fraction(10)**floor(log10(float(span))) if span else Fraction(1)
    step = next(k*base for k in (1,2,5,10,20) if k*base >= span)
    fixed = 9+len(segments)+len(angles)+len(lengths)+3*len(points)+2*len(guides)
    fixed += int(equation is not None)
    if scene:
        fixed += 2*len(scene.lines)+len(scene.legs)
        require(fixed+8 <= 64, "Too many layers for the two margin scales.")
    require(fixed + 2*sum(int(min(a)<0)+int(max(a)>0) for a in (xs,ys)) <= 64,
            "Too many marks for one coordinate plane.")
    while True:
        xl,xh = floor(min(xs)/step),ceil(max(xs)/step)
        yl,yh = floor(min(ys)/step),ceil(max(ys)/step)
        if both_axes:
            xl, xh, yl, yh = min(xl, -1), max(xh, 1), min(yl, -1), max(yh, 1)
        if fixed+2*(xh-xl+yh-yl) <= 64:
            break
        step *= 2
    unit = min(545/(xh-xl+2),280/(yh-yl+2))
    ox,oy = 346-unit*(xl+xh)/2,200+unit*(yl+yh)/2

    def xy(p):
        return affine(ox,unit,float(p[0]/step)),affine(oy,-unit,float(p[1]/step))

    def label(x,y,w,name,color="ink",**extra):
        return mark("text",color,x,y,text=name,cell=w,**extra)

    if equation is not None:
        segments = [_clip_line(equation, (xl-1)*step, (xh+1)*step, (yl-1)*step, (yh+1)*step)]
    wires = [(xy(a),xy(b)) for a,b in segments]
    overlays, captions = [], []
    if scene:
        for i,(eq,color) in enumerate(scene.lines):
            a,b,c = eq
            pair = _clip_line(eq, (xl-1)*step, (xh+1)*step, (yl-1)*step, (yh+1)*step)
            require(all(runtime.line_mark(*eq,*p) for p in pair), "Clipping changed the line.")
            start,end = map(xy,pair)
            require(hypot(*geometry.delta(start,end)) >= 24, "Insufficient visible line length.")
            for left,right in wires:
                # Reject strokes that would be indistinguishable at this zoom.
                dx,dy = geometry.delta(left,right)
                length = hypot(dx,dy)
                require(max(abs(dx*(y-left[1])-dy*(x-left[0])) for x,y in (start,end)) >= 5*length,
                        "Lines are too close to distinguish at this scale.")
            wires.append((start,end))
            key = f"eq{i}"
            caption = _line_caption(-a/b,c/b) if b else "x = "+rational_label(c/a)
            require(len(caption) <= 24, "The exact equation is too long to display.")
            overlays.append(mark("line",color,*start,*end,id=key))
            captions.append((caption,color,key))
        for i,(p,q,color) in enumerate(scene.legs):
            start,end = xy(p),xy(q)
            delta = geometry.delta(start,end)
            length = hypot(*delta)
            require(length >= 32, "A route arrow would be too short to see.")
            wires.append((start,end))
            # Leave the arrowhead clear of the destination's point marker.
            if q in points:
                end = geometry.at(end,delta,-7/length)
            overlays.append(mark("arrow",color,*start,*end,id=f"leg{i}"))
    guides_xy = []
    for axis, value in guides:
        x,y = xy((value,value))
        pair = ((x,38),(x,342)) if axis == "x" else ((74,y),(638,y))
        guides_xy.append(pair)
    wires.extend(guides_xy)
    wires += [((60,oy),(650,oy)),((ox,24),(ox,374))]
    wires += [(xy(p),xy(p)) for p in points.values()]
    occupied = [(667,oy,13,14),(ox+20,23,12,14),(346,380,330,24)]

    out = [mark("arrow","ink",68,oy,650,oy),mark("arrow","ink",ox,352,ox,24),
           label(667,oy,26,"x"),label(ox+20,23,25,"y")]
    groups=[]
    base=len(occupied)
    # Both margin scales already show zero. Only a distinct origin name
    # needs space in the plot. Keep close labels for all named vertices.
    show_origin=origin != "0" and (0,0) not in points.values()
    if show_origin:
        options=[(ox+u,oy+v) for u,v in ((-21,22),(21,22),(-21,-22),(21,-22),
                                         (-24,51),(24,51),(-24,-51),(24,-51))]
        groups.append((options,min(34,16*len(origin)+2)))
    # Keep labels adjacent to the vertices even where several lines meet.
    labels={}
    for name,p in points.items():
        if scene or len(name)>3:
            continue
        x,y=xy(p)
        dx,dy=(1 if x>=ox else -1),(-1 if y<=oy else 1)
        options=[(x+dx*u,y+dy*v) for u,v in ((23,18),(23,-18),(-23,18),(-23,-18),
                  (32,0),(-32,0),(0,28),(0,-28),(34,27),(-34,27),(34,-27),(-34,-27))]
        # Sweep nested boxes at half-radius increments, from just clear
        # of the marker (radius six plus three units) to two label radii.
        width=min(36,16*len(name)+2)
        rx,ry=width/2+9,14+9
        for scale in (1,1.5,2):
            for t in (0,.25,-.25,.5,-.5,.75,-.75):
                for sign in (1,-1):
                    options.extend(((x+sign*dx*rx*scale,y+t*dy*ry*scale),
                                    (x+t*dx*rx*scale,y+sign*dy*ry*scale)))
        options.extend((x+u,y+v) for a,b in ((45,0),(0,43),(46,20),(19,52),(52,35),(35,52))
                       for u in (a,-a) for v in (b,-b))
        labels[name]=base+len(groups)
        groups.append((options,width))
    geometry.reserve_group(groups,wires,occupied)
    if show_origin:
        out.append(label(*occupied[base][:2],34,origin))
    # Number both scales along the margins. A horizontal edge can otherwise
    # bisect its own tick label, and moving a single number changes its reading.
    internal = fixed+3*(xh-xl+yh-yl) <= 64
    for lo,hi,horizontal in ((xl,xh,True),(yl,yh,False)):
        for i in range(lo,hi+1):
            value=fmt(i*step)
            if horizontal:
                x=affine(ox,unit,i)
                out.extend([line("ink",x,347,x,355),label(x,376,min(unit-2,48),value)])
                if internal and i:
                    out.append(line("ink",x,oy-5,x,oy+5))
            else:
                y=affine(oy,-unit,i)
                out.extend([line("ink",60,y,68,y),label(32,y,48,value)])
                if internal and i:
                    out.append(line("ink",ox-5,y,ox+5,y))
    for i, (a,b) in enumerate(guides_xy):
        out.append(dict(line("purple",*a,*b), id=f"g{i}"))
    out.extend(overlays)
    for a,b in segments:
        out.append(line("blue",*xy(a),*xy(b)))
    for point,foot,other in angles:
        start = xy(foot)
        def leg(target):
            dx,dy=geometry.delta(start,xy(target))
            size=hypot(dx,dy)
            require(size >= 22, "Insufficient room for a right-angle marker.")
            return 14*dx/size,14*dy/size
        u,v=leg(point),leg(other)
        corner=geometry.at(start,u,1)
        out.append(line("red",*corner,*geometry.at(corner,v,1),*geometry.at(start,v,1)))
    rows=len(points)+len(lengths)+len(guides)+len(captions)
    require(rows <= 12, "Separate crowded coordinate labels across figures.")
    pitch=min(44,370/max(rows,1))
    placed=[]
    for i,(name,p) in enumerate(points.items()):
        x,y=xy(p)
        require(all(hypot(x-u,y-v)>=14 for u,v in placed), "Distinct points are too close at this scale.")
        placed.append((x,y))
        color=scene.colors[p] if scene else PALETTE[(i+1)%len(PALETTE)]
        key="pt"+str(i)
        out.append(mark("circle",color,x,y,6,id=key))
        # Expand the reserved name into a full coordinate pair when there is
        # room. Leave the other points' reservations and scale margins intact.
        prefix = ", ".join(scene.names[p]) if scene else name
        caption = (prefix+" " if prefix else "")+f"({display(p[0])}, {display(p[1])})"
        require(len(caption) <= 48, "Shorten point names to fit the complete coordinate label.")
        width=14*len(caption)+6
        if width <= 206:
            free=occupied.copy()
            if name in labels:
                free.pop(labels[name])
            dy=-1 if y<=oy else 1
            dx=1 if x>=ox else -1
            options=((x+dx*u,y+dy*v) for v in (26,-26,0)
                     for u in (0,32,-32,width/2+14,-width/2-14) if x+dx*u>=68+width/2)
            near=geometry.reserve_label(options,width,wires,free,canvas=(644,340))
            if near is not None:
                if name in labels:
                    occupied[labels[name]]=free[-1]
                else:
                    occupied.append(free[-1])
                out.append(label(*near,width,caption,color,owner=key))
                continue
        out.append(label(785,200+(i-(rows-1)/2)*pitch,206,caption,color,owner=key))
        if name in labels:
            out.append(label(*occupied[labels[name]][:2],36,name,color,owner=key))
    for i,caption in enumerate(lengths,len(points)):
        out.append(label(785,200+(i-(rows-1)/2)*pitch,206,caption,"red"))
    for i,(axis,value) in enumerate(guides):
        row = len(points)+len(lengths)+i
        out.append(label(785,200+(row-(rows-1)/2)*pitch,206,
                         f"{axis} = {fmt(value)}","purple",owner=f"g{i}"))
    for i,(caption,color,key) in enumerate(captions,len(points)+len(lengths)+len(guides)):
        out.append(label(785,200+(i-(rows-1)/2)*pitch,206,caption,color,owner=key))
    return out, ", ".join(lengths)


class StationConflict(geometry.InvalidFigure):
    """Positions overlap. Only the anchor grouping can be reconsidered."""


# At most eight distinct stations fit 680 units with 80-unit labels and
# 14 units of clearance. At least one station carries a chain.
MAX_SUPPORTS = 7


def supports(args):
    require("pivot" not in args or "supports" not in args, "Use supports or one pivot, never both.")
    if "pivot" in args:
        return [args["pivot"]]
    return array(args.get("supports", []), 0, MAX_SUPPORTS)


def attachments(args):
    """Each station defines a top-to-bottom chain on a normalized horizontal rail."""
    fields(args, "anchors", "pivot supports")

    def position(v):
        if isinstance(v,str):
            require(v in POSITIONS, "Use left, center, right or a fraction from 0 to 1.")
            return POSITIONS[v]
        return number(v)

    stations = []
    for anchor in array(args["anchors"], 1, 5):
        fields(anchor, "position items")
        items = [verbatim(v, 16) for v in array(anchor["items"], 1, 3)]
        stations.append((position(anchor["position"]), items, ""))
    for support in supports(args):
        fields(support, "position label")
        label = support["label"]
        if label != "" or "pivot" in args:
            label = verbatim(label, 16)
        stations.append((position(support["position"]), None, label))
    stations.sort(key=lambda row: row[0])
    require(all(0 <= t <= 1 for t, _, _ in stations), "Positions must be fractions from 0 to 1.")
    xs = [affine(110, 680, t) for t, _, _ in stations]
    width = min([166]+[b-a-14 for a, b in zip(xs, xs[1:])])
    if width < 80:
        raise StationConflict("Positions must be distinct and at least 0.14 apart. Put a hanging chain in "
                              "one anchor's items in top-to-bottom order. Keep supports separate from hanging items.")
    # Make half-width representable on the same 0.001-unit grid as the station.
    width = floor(width*500)/500
    out = [mark("line", "ink", 110, 48, 790, 48, id="rail")]
    subjects = {}
    for i, (x, (_, items, label)) in enumerate(zip(xs, stations)):
        parent = f"s{i}"
        station = mark("circle", "ink", x, 48, 5, id=parent, mount="rail")
        subjects[parent] = station
        out.append(station)
        if items is None:
            out.append(mark("line", "purple", x, 48, x-31, 100, x+31, 100, x, 48,
                            id=f"p{i}", mount=parent))
            if label:
                out.append(text(x, 131, label, "purple", cell=width, owner=f"p{i}"))
            continue
        axis, last, _ = station["points"]
        for j, name in enumerate(items):
            top = affine(103, 100, j)
            key = f"n{i}{j}"
            color = PALETTE[i % len(PALETTE)]
            box = mark("box", color, axis-width/2, top, width, 50, id=key)
            subjects[key] = box
            wire = constraints.line(subjects, "ink", "hanging", parent, key)
            left, edge, span, height = box["points"]
            require(runtime.suspended(axis, last, left, left+span, edge, *wire["points"]),
                    "A hanging connection does not join the requested parent and child.")
            out.extend([box, wire, text(x, top+25, name, color, cell=width-10, owner=key)])
            parent, last = key, edge+height
    return out, ""
