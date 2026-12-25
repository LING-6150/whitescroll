"""Editable planar figures and anchored objects on the shared board canvas."""
from fractions import Fraction
from math import ceil, floor, hypot, log10

from ..subjects import geometry
from .figures import PALETTE, array, fields, fmt, line, mark, number, require, text
from ..lean.runtime import affine
from ..planner import verbatim

ARITY = {"midpoint": 2, "foot": 3, "intersection": 4}
POSITIONS = {"left": 0, "center": Fraction(1,2), "right": 1}


def construct(points, items):
    """Add named results in dependency order, collecting their supporting segments."""
    lines, angles, lengths = [], [], []
    for item in array(items, 0, 4):
        fields(item, "kind name refs")
        name, kind = verbatim(item["name"], 8), item["kind"]
        require(name not in points, "A construction must introduce a new name.")
        require(isinstance(kind, str) and kind in ARITY, "Unknown construction.")
        refs = array(item["refs"], ARITY[kind], ARITY[kind])
        require(all(isinstance(k,str) and k in points for k in refs), "Reference only previously defined points.")
        args = [points[k] for k in refs]
        if kind == "midpoint":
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


def guide_lines(items):
    result = []
    for item in array(items, 0, 4):
        fields(item, "axis value")
        require(item["axis"] in ("x", "y"), "Choose the fixed x or y coordinate.")
        pair = item["axis"], number(item["value"])
        require(pair not in result, "Declare each reference line once.")
        result.append(pair)
    return result


def plane(args):
    fields(args, "points", "paths origin construct guides")
    guides = guide_lines(args.get("guides", []))
    raw = args["points"]
    require(isinstance(raw,dict) and 1 <= len(raw) <= 8, "Supply 1–8 named points.")
    points = {verbatim(k,8): tuple(map(number,array(v,2,2))) for k,v in raw.items()}
    require(len(set(points.values())) == len(points), "Use one name per position.")
    segments, angles, lengths = construct(points,args.get("construct",[]))
    require(len(points) <= 8, "Show at most eight points including constructed points.")
    origin = verbatim(args.get("origin","0"), 8)
    require(origin not in points or points[origin] == (0,0), "The origin must be at (0,0).")
    for path in array(args.get("paths",[]),0,8):
        ids = array(path,2,9)
        require(all(isinstance(k,str) and k in points for k in ids), "Path endpoints need named points.")
        for a,b in zip(ids,ids[1:]):
            require(a != b, "Consecutive vertices must be distinct.")
            segments.append((points[a],points[b]))
    segments = list(dict.fromkeys(tuple(sorted(pair)) for pair in segments))
    require(len(segments) <= 12, "Show at most twelve distinct segments.")

    # Use one scale in both directions so a right angle stays a right angle.
    xs,ys = zip((0,0), *points.values(), *((v,0) if k=="x" else (0,v) for k,v in guides))
    span = max((max(xs)-min(xs))/9, (max(ys)-min(ys))/6)
    require(not span or span >= Fraction(1,10**12), "Choose larger units for the axes.")
    base = Fraction(10)**floor(log10(float(span))) if span else 1
    step = next(k*base for k in (1,2,5,10,20) if k*base >= span)
    fixed = 9+len(segments)+len(angles)+len(lengths)+3*len(points)+2*len(guides)
    require(fixed + 2*sum(int(min(a)<0)+int(max(a)>0) for a in (xs,ys)) <= 64,
            "Too many marks for one coordinate plane.")
    while True:
        xl,xh = floor(min(xs)/step),ceil(max(xs)/step)
        yl,yh = floor(min(ys)/step),ceil(max(ys)/step)
        if fixed+2*(xh-xl+yh-yl) <= 64:
            break
        step *= 2
    unit = min(545/(xh-xl+2),280/(yh-yl+2))
    ox,oy = 346-unit*(xl+xh)/2,200+unit*(yl+yh)/2

    def xy(p):
        return affine(ox,unit,float(p[0]/step)),affine(oy,-unit,float(p[1]/step))

    def label(x,y,w,name,color="ink",**extra):
        return mark("text",color,x,y,text=name,cell=w,**extra)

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
        labels[name]=geometry.label_position(options,min(36,16*len(name)+2),wires,occupied)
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
        # Keep coordinate labels clear of the axes and the line work.
        caption=f"{name} ({fmt(p[0])}, {fmt(p[1])})"
        out.append(label(785,200+(i-(rows-1)/2)*pitch,206,caption,color,owner=key))
        if name in labels:
            out.append(label(*labels[name],36,name,color,owner=key))
    for i,caption in enumerate(lengths,len(points)):
        out.append(label(785,200+(i-(rows-1)/2)*pitch,206,caption,"red"))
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
        last=48
        for j,name in enumerate(items):
            top=affine(103,100,j)
            key=f"n{i}{j}"
            color=PALETTE[i%len(PALETTE)]
            out.extend([line("ink",x,last,x,top),mark("box",color,x-width/2,top,width,50,id=key),
                        mark("text",color,x,top+25,text=name,cell=width-10,owner=key)])
            last=top+50
    return out, ""
