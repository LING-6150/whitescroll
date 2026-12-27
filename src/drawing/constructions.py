"""Editable planar figures and anchored objects on the shared board canvas."""
from fractions import Fraction
from math import ceil, floor, hypot, isqrt, log10, sqrt

from ..subjects import geometry
from . import plane_work
from .figures import PALETTE, array, fields, fmt, line, mark, number, quadratic_samples, require, text
from .figures import flag, rational_label
from ..lean import guards, runtime
from ..lean.runtime import affine
from ..planner import verbatim

ARITY = {"midpoint": 2, "foot": 3, "intersection": 4, "reflection": 1, "translation": 1}
TRANSFORMS = {"reflection": "line", "translation": "delta"}
AXIS_LINES = {"xAxis": ("y", 0), "yAxis": ("x", 0)}
POSITIONS = {"left": 0, "center": Fraction(1,2), "right": 1}
CURVE_FEATURES = ("vertex", "zeros", "yIntercept", "endpoints")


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
            lengths.append(f"|{refs[0]}{name}| = {fmt(hypot(*geometry.delta(p,value)))}")
        require(value not in points.values(), "Use one name for each distinct position.")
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
    """An explicit quadratic on a finite interval, without model-supplied samples."""
    fields(curve, "coefficients domain features")
    coefficients = tuple(map(number,array(curve["coefficients"],3,3)))
    low,high = map(number,array(curve["domain"],2,2))
    features = array(curve["features"],0,len(CURVE_FEATURES))
    require(coefficients[0] and low < high, "Use a quadratic and a nonempty increasing domain.")
    require(all(isinstance(k,str) for k in features) and guards.selection(list(CURVE_FEATURES),features),
            "Choose distinct curve features.")
    return coefficients,low,high,sorted(features)


def curve_solution(curve, solve):
    """Combine optional labels and the coordinates used in the displayed solution."""
    coeff, low, high, features = curve_data(curve)
    (disc,_), (vertex,_), (height,_) = runtime.library("quadratic_vertex",coeff)
    selected = set(features)
    if solve:
        extremum = plane_work.turning_extremum(coeff[0],low,high,vertex)
        if "vertex" in solve or extremum in solve:
            selected.add("vertex")
        if "zeros" in solve or "laterZero" in solve:
            selected.add("zeros")
        if "yIntercept" in solve:
            selected.add("yIntercept")
    return coeff, low, high, (disc,vertex,height), sorted(selected)


def quadratic(curve, work=None):
    """Sample the exact worksheet and include every indicated landmark in the stroke."""
    worksheet = plane_work.curve_fields(work) if work is not None else None
    coeff,low,high,(disc,vx,vy),features = curve_solution(curve, worksheet[2] if worksheet else [])
    a,_,c = coeff
    values = quadratic_samples(coeff,low,high)
    labels = {}
    def label(x,y,approx=False):
        values[x] = y
        show = fmt if approx else rational_label
        labels[x] = ("≈ " if approx else "") + f"({show(x)}, {show(y)})"

    visible_vertex = runtime.contains(low,high,True,True,vx)
    if visible_vertex:
        values[vx] = vy
    if "vertex" in features:
        require(visible_vertex, "The vertex is outside the requested domain.")
        label(vx,vy)
    if "yIntercept" in features:
        require(runtime.contains(low,high,True,True,0), "The domain excludes the vertical axis.")
        label(Fraction(0),c)
    if "endpoints" in features:
        for x in (low,high):
            label(x,values[x])
    visible, exact = [], True
    if "zeros" in features:
        require(disc >= 0, "The quadratic has no real zeros.")
        root = Fraction(isqrt(disc.numerator),isqrt(disc.denominator))
        exact = root*root == disc
        if not exact:
            root = Fraction(sqrt(disc))
        zeros = {vx+sign*root/(2*a) for sign in (-1,1)}
        visible = [x for x in zeros if runtime.contains(low,high,True,True,x)]
        require(visible, "The domain contains no real zeros.")
        for x in visible:
            require(not exact or runtime.library("quadratic_derivative",(*coeff,x))[0][0]==0,
                    "Inconsistent quadratic root.")
            label(x,0,not exact)

    steps = []
    axes = ["x", "y"]
    if work is not None:
        axes, steps = plane_work.quadratic_steps(coeff,(low,high),(vx,vy),disc,visible,exact,worksheet,values)
        plane_work.legend(steps, len(labels))

    return function_drawing(values, labels, axes, steps, work=work)


def function_drawing(values, labels, axes, steps, *, work=True, extend=False):
    """Plot verified abscissas with owned coordinate labels and a shared legend."""
    low, high = min(values), max(values)
    xmin,xmax = min(0,low),max(0,high)
    ymin,ymax = min(0,min(values.values())),max(0,max(values.values()))
    if ymax == ymin and not any(values.values()):
        ymin, ymax = -1, 1
    require(ymax > ymin, "The curve needs a nonzero vertical extent.")
    width = 418 if work else 464
    def xy(x,y):
        return 100+width*(x-xmin)/(xmax-xmin),320-262*(y-ymin)/(ymax-ymin)
    ox,oy = xy(0,0)
    left,right = xy(low,0)[0],xy(high,0)[0]
    require(right-left>=100, "Choose an interval visible at the scale of the axes.")
    drawing = [mark("arrow","ink",68,oy,542 if work else 601,oy),mark("arrow","ink",ox,349,ox,26)]
    if work:
        drawing.extend([text(594,oy,axes[0],cell=96),text(ox+64,21,axes[1],cell=120)])
    else:
        drawing.extend([text(620,oy,"x"),text(ox+21,26,"y")])
    for x,u in ((low,left),(high,right)):
        drawing.extend([line("ink",u,oy-5,u,oy+5),text(u,373,fmt(x),cell=110)])
    for y in (ymin,ymax):
        v = xy(0,y)[1]
        drawing.extend([line("ink",ox-5,v,ox+5,v),text(44,v,fmt(y),cell=84)])
    if extend:
        # Arrowheads indicate the line continues outside the viewport.
        middle = xy((low+high)/2,(values[low]+values[high])/2)
        drawing.extend(mark("arrow","blue",*middle,*xy(x,values[x])) for x in (low,high))
    else:
        drawing.append(line("blue",*(v for pair in sorted(values.items()) for v in xy(*pair))))
    placed = []
    rows = len(labels) + len(steps)
    pitch = min(44,370/max(rows,1)) if steps else 48
    def ordinate(i):
        return 200+pitch*(i-(rows-1)/2)
    for i,x in enumerate(sorted(labels)):
        u,v = xy(x,values[x])
        require(all(hypot(u-p,v-q)>=14 for p,q in placed), "Curve labels are too close at this scale.")
        placed.append((u,v))
        key,color = f"pt{i}",PALETTE[(i+1)%len(PALETTE)]
        drawing.extend([mark("circle",color,u,v,6,id=key),
                        text(772 if work else 758,ordinate(i),labels[x],color,owner=key,cell=244 if work else 268)])
    for i,row in enumerate(steps,len(labels)):
        drawing.append(text(772,ordinate(i),row,"ink",cell=244))
    return drawing, "\n".join(steps) if steps else ", ".join(labels[x] for x in sorted(labels))


def path_segments(paths, points):
    """Reduce polylines to undirected connections between named vertices."""
    edges = []
    for path in array(paths,0,8):
        ids = array(path,2,9)
        require(all(isinstance(k,str) and k in points for k in ids), "Path endpoints need named points.")
        for a,b in zip(ids,ids[1:]):
            require(a != b, "Consecutive vertices must be distinct.")
            edges.append(tuple(sorted((a,b))))
    return list(dict.fromkeys(edges))


def axis_points(args):
    """Solve the named axis cuts of a*x + b*y = c using exact rationals."""
    fields(args, "a b c xName yName drawLine")
    flag(args["drawLine"])
    c = number(args["c"])
    cuts = {}
    for axis, key in (("x", "a"), ("y", "b")):
        k = number(args[key])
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


def intercepts(args):
    cuts = axis_points(args)
    labels = {}
    facts = []
    for name, point in cuts.items():
        labels.setdefault(point, []).append(name)
        facts.append(f"{name} ({rational_label(point[0])}, {rational_label(point[1])})")
    points = {", ".join(names): point for point, names in labels.items()}
    equation = tuple(number(args[k]) for k in "abc") if args["drawLine"] else None
    drawing, _ = _coordinate_drawing(points, [], [], [], [], "0", equation=equation, both_axes=True)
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


def plane(args, *, validate_only=False):
    """Validate a hosted draft before counting its unconfirmed display rows."""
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
    require(len(set(points.values())) == len(points), "Use one name per position.")
    segments, angles, lengths = construct(points,args.get("construct",[]))
    require(len(points) <= 8, "Show at most eight points including constructed points.")
    origin = verbatim(args.get("origin","0"), 8)
    require(origin not in points or points[origin] == (0,0), "The origin must be at (0,0).")
    segments.extend((points[a],points[b]) for a,b in path_segments(args.get("paths",[]),points))
    segments = list(dict.fromkeys(tuple(sorted(pair)) for pair in segments))
    require(len(segments) <= 12, "Show at most twelve distinct segments.")
    if validate_only:
        if "work" in args:
            plane_work.point_fields(args["work"],points,pending=True)
        return
    if "work" in args:
        steps = plane_work.point_steps(args["work"], points)
        plane_work.legend(steps, len(points)+len(lengths)+len(guides))
        lengths.extend(steps)
    drawing, answer = _coordinate_drawing(points, segments, angles, lengths, guides, origin)
    return drawing, "\n".join(lengths) if "work" in args else answer


def _coordinate_drawing(points, segments, angles, lengths, guides, origin, *, equation=None, both_axes=False):
    display = rational_label if both_axes else fmt

    # Use one scale in both directions so a right angle stays a right angle.
    xs,ys = zip((0,0), *points.values(), *((v,0) if k=="x" else (0,v) for k,v in guides))
    span = max((max(xs)-min(xs))/9, (max(ys)-min(ys))/6)
    require(not span or span >= Fraction(1,10**12), "Choose larger units for the axes.")
    base = Fraction(10)**floor(log10(float(span))) if span else Fraction(1)
    step = next(k*base for k in (1,2,5,10,20) if k*base >= span)
    fixed = 9+len(segments)+len(angles)+len(lengths)+3*len(points)+2*len(guides)
    fixed += int(equation is not None)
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
    guides_xy = []
    for axis, value in guides:
        x,y = xy((value,value))
        pair = ((x,38),(x,342)) if axis == "x" else ((74,y),(638,y))
        guides_xy.append(pair)
    wires.extend(guides_xy)
    wires += [((60,oy),(650,oy)),((ox,24),(ox,374))]
    wires += [(xy(p),xy(p)) for p in points.values()]
    occupied = [(667,oy,13,14),(ox+20,23,12,14),(346,380,330,24)]

    def place(options,width,name,color="ink",**extra):
        size=min(width,16*len(name)+2)
        x,y=geometry.label_position(options,size,wires,occupied)
        return label(x,y,width,name,color,**extra)

    out = [mark("arrow","ink",68,oy,650,oy),mark("arrow","ink",ox,352,ox,24),
           label(667,oy,26,"x"),label(ox+20,23,25,"y")]
    if (0,0) not in points.values():
        out.append(place([(ox+u,oy+v) for u,v in ((-21,22),(21,22),(-21,-22),(21,-22),
                          (-24,51),(24,51),(-24,-51),(24,-51))],34,origin))
    # Keep labels adjacent to the vertices even where several lines meet.
    labels={}
    for name,p in points.items():
        if len(name)>3:
            continue
        x,y=xy(p)
        dx,dy=(1 if x>=ox else -1),(-1 if y<=oy else 1)
        options=[(x+dx*u,y+dy*v) for u,v in ((23,18),(23,-18),(-23,18),(-23,-18),
                  (32,0),(-32,0),(0,28),(0,-28),(34,27),(-34,27),(34,-27),(-34,-27))]
        options.extend((x+u,y+v) for a,b in ((45,0),(0,43),(46,20),(19,52),(52,35),(35,52))
                       for u in (a,-a) for v in (b,-b))
        labels[name]=len(occupied)
        geometry.label_position(options,min(36,16*len(name)+2),wires,occupied)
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
    rows=len(points)+len(lengths)+len(guides)
    require(rows <= 12, "Separate crowded coordinate labels across figures.")
    pitch=min(44,370/rows)
    placed=[]
    for i,(name,p) in enumerate(points.items()):
        x,y=xy(p)
        require(all(hypot(x-u,y-v)>=14 for u,v in placed), "Distinct points are too close at this scale.")
        placed.append((x,y))
        color=PALETTE[(i+1)%len(PALETTE)]
        key="pt"+str(i)
        out.append(mark("circle",color,x,y,6,id=key))
        # Expand the reserved name into a full coordinate pair when there is
        # room. Leave the other points' reservations and scale margins intact.
        caption=f"{name} ({display(p[0])}, {display(p[1])})"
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
        out.append(label(790,200+(i-(rows-1)/2)*pitch,206,caption,"red"))
    for i,(axis,value) in enumerate(guides):
        row = len(points)+len(lengths)+i
        out.append(label(785,200+(row-(rows-1)/2)*pitch,206,
                         f"{axis} = {fmt(value)}","purple",owner=f"g{i}"))
    return out, ", ".join(lengths)


class StationConflict(geometry.InvalidFigure):
    """Positions overlap. Only the anchor grouping can be reconsidered."""


def attachments(args):
    """Each station defines a top-to-bottom chain on a normalized horizontal rail."""
    fields(args,"anchors","pivot")
    def position(v):
        if isinstance(v,str):
            require(v in POSITIONS, "Use left, center, right or a fraction from 0 to 1.")
            return POSITIONS[v]
        return number(v)
    stations=[]
    for anchor in array(args["anchors"],1,5):
        fields(anchor,"position items")
        items=[verbatim(v,16) for v in array(anchor["items"],1,3)]
        stations.append((position(anchor["position"]),items))
    if "pivot" in args:
        fields(args["pivot"],"position label")
        stations.append((position(args["pivot"]["position"]),None))
    stations.sort(key=lambda row: row[0])
    require(all(0<=t<=1 for t,_ in stations), "Positions must be fractions from 0 to 1.")
    xs=[affine(110,680,t) for t,_ in stations]
    width=float(min([166]+[b-a-14 for a,b in zip(xs,xs[1:])]))
    if width < 80:
        raise StationConflict("Positions must be distinct and at least 0.14 apart. Put a hanging chain in "
                              "one anchor's items in top-to-bottom order. Declare a pivot only in pivot.")
    out=[line("ink",110,48,790,48)]
    for i,(x,(_,items)) in enumerate(zip(xs,stations)):
        out.append(mark("circle","ink",x,48,5))
        if items is None:
            out.append(line("purple",x,48,x-31,100,x+31,100,x,48))
            out.append(mark("text","purple",x,131,cell=width,text=verbatim(args["pivot"]["label"],16)))
            continue
        # Start at the rendered station. Each successive anchor comes from
        # the preceding box, using the same rounded coordinates as the UI.
        axis, last, _ = out[-1]["points"]
        for j,name in enumerate(items):
            top=affine(103,100,j)
            key=f"n{i}{j}"
            color=PALETTE[i%len(PALETTE)]
            wire = line("ink",x,last,x,top)
            box = mark("box",color,x-width/2,top,width,50,id=key)
            left, edge, span, height = box["points"]
            require(runtime.suspended(axis,last,left,left+span,edge,*wire["points"]),
                    "A hanging connection does not join the requested parent and child.")
            out.extend([wire,box,
                        mark("text",color,x,top+25,text=name,cell=width-10,owner=key)])
            last=edge+height
    return out, ""
