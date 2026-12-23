#!/usr/bin/env python3
"""Draw the PIMP icon theme and brand artwork.

Only needed when changing the artwork; the results are committed.
Requires shapely (pip install shapely).

GTK recolours symbolic icons by overriding `fill`, never `stroke`, so every
icon is drawn as strokes here and written out as one filled outline.
All coordinates are on a 24x24 grid, y pointing down.
"""
import math
import shutil
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "icons" / "PIMP"
W = 1.5            # stroke width
FG = "#dcdcdc"     # fill of the non-symbolic variants


# --- drawing helpers -------------------------------------------------------

def line(*pts, w=W, closed=False):
    if closed:
        pts = pts + (pts[0],)
    return LineString(pts).buffer(w / 2, quad_segs=6, join_style="round")

def fill(*pts):
    return Polygon(pts)

def disc(x, y, r):
    return Point(x, y).buffer(r, quad_segs=12)

def ring(x, y, r, w=W):
    return disc(x, y, r + w / 2) - disc(x, y, r - w / 2)

def oval(x, y, rx, ry):
    return affinity.scale(disc(x, y, 1), rx, ry, origin=(x, y))

def curve(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append(tuple(u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*d
                         for a, b, c, d in zip(p0, p1, p2, p3)))
    return out

def bez(*pts, w=W):
    return LineString(curve(*pts)).buffer(w / 2, quad_segs=6)

def arc(x, y, r, a0, a1, w=W, n=24):
    pts = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
           for i in range(n + 1)]
    return LineString(pts).buffer(w / 2, quad_segs=6)

def rect(x0, y0, x1, y1, w=W):
    return line((x0, y0), (x1, y0), (x1, y1), (x0, y1), w=w, closed=True)

def dashed(geom_line, on, off, w=W):
    out, d = [], 0
    from shapely.ops import substring
    while d < geom_line.length:
        out.append(substring(geom_line, d, min(d + on, geom_line.length))
                   .buffer(w / 2, cap_style="flat"))
        d += on + off
    return unary_union(out)

def dashed_rect(x0, y0, x1, y1):
    n = LineString([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
    unit = n.length / 16
    return dashed(affinity.translate(n), unit * .58, unit * .42)

def rot(g, a, o=(12, 12)):
    return affinity.rotate(g, a, origin=o)

def move(g, x, y):
    return affinity.translate(g, x, y)

def scale(g, s, o=(12, 12)):
    return affinity.scale(g, s, s, origin=o)

def U(*g):
    return unary_union(g)

def head(x, y, a, s=2.6):
    """Solid arrow head with its tip at x,y pointing along angle a."""
    return rot(fill((x, y), (x - s, y - s * .8), (x - s, y + s * .8)), a, (x, y))


# --- brand -----------------------------------------------------------------

def hat():
    """The PIMP mark: a tilted wide-brim hat with a feather."""
    crown = Polygon([(6.6, 14.6)] +
                    curve((6.6, 14.6), (6.6, 10.5), (7.2, 7.0), (9.2, 6.6)) +
                    curve((9.2, 6.6), (10.6, 6.3), (11.0, 7.6), (12.0, 7.6)) +
                    curve((12.0, 7.6), (13.0, 7.6), (13.4, 6.3), (14.8, 6.6)) +
                    curve((14.8, 6.6), (16.8, 7.0), (17.4, 10.5), (17.4, 14.6)))
    brim = Polygon(curve((1.8, 13.4), (4.5, 15.4), (19.5, 15.4), (22.2, 13.4)) +
                   curve((22.2, 13.4), (21.5, 18.9), (2.5, 18.9), (1.8, 13.4)))
    band = Polygon([(6.0, 11.6), (18.0, 11.6), (18.0, 13.3), (6.0, 13.3)])
    feather = Polygon(curve((15.4, 12.8), (15.2, 8.0), (17.6, 4.2), (21.4, 2.6)) +
                      curve((21.4, 2.6), (21.6, 7.0), (19.6, 11.0), (16.4, 12.9)))
    quill = LineString(curve((15.9, 12.6), (16.8, 9.0), (18.4, 6.0), (20.4, 4.0))).buffer(.28)
    gap = feather.buffer(.7)
    body = rot(U(crown - band - gap, brim), -8)
    return body, rot(feather - quill, -8)

def hat_mono():
    return U(*hat())

def hat_sad():
    """Error variant: the mark plus an exclamation mark."""
    h = affinity.scale(hat_mono(), .78, .78, origin=(0, 24))
    bang = U(line((20.6, 13.2), (20.6, 18.2), w=2.4), disc(20.6, 21.6, 1.4))
    return U(h - bang.buffer(1), bang)


# --- tools -----------------------------------------------------------------

def move_tool():
    g = [line((12, 4), (12, 20)), line((4, 12), (20, 12))]
    for a, p in ((0, (22, 12)), (90, (12, 22)), (180, (2, 12)), (270, (12, 2))):
        g.append(head(*p, a, 3.4))
    return U(*g)

def wand(sparks=True):
    g = [line((3.5, 20.5), (13, 11), w=2.2)]
    for a in range(0, 360, 45):
        r0, r1 = 3.0, 5.6 if a % 90 == 0 else 4.6
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        if a != 135:
            g.append(line((15.5 + r0*c, 8.5 + r0*s), (15.5 + r1*c, 8.5 + r1*s), w=1.3))
    return U(*g)

def brush():
    handle = Polygon([(20.8, 2.4), (21.8, 3.4), (12.6, 14.6), (9.6, 11.8)])
    tip = Polygon(curve((8.6, 12.8), (11.4, 13.4), (12.6, 16.2), (10.0, 18.6)) +
                  curve((10.0, 18.6), (7.6, 21.0), (4.4, 21.2), (2.2, 19.8)) +
                  curve((2.2, 19.8), (5.6, 19.0), (4.4, 13.0), (8.6, 12.8)))
    return U(handle, tip)

def pencil():
    outer = line((15.8, 3.6), (20.4, 8.2), (8.2, 20.4), (3.0, 21.0), (3.6, 15.8), closed=True)
    return U(outer, line((13.0, 6.4), (17.6, 11.0)), fill((3, 21), (3.3, 18.2), (5.8, 20.7)))

def stamp():
    return U(oval(12, 5.4, 3.4, 3.2), fill((10.4, 7.6), (13.6, 7.6), (14.4, 13), (9.6, 13)),
             rect(4.5, 13, 19.5, 17.2), line((4, 20.8), (20, 20.8)))

def bandage():
    body = LineString([(5.5, 12), (18.5, 12)]).buffer(4.4) - LineString([(5.5, 12), (18.5, 12)]).buffer(2.9)
    pad = U(line((8.8, 8.4), (8.8, 15.6)), line((15.2, 8.4), (15.2, 15.6)))
    dots = U(*[disc(x, y, .75) for x in (10.8, 13.2) for y in (10.8, 13.2)])
    return rot(U(body, pad, dots), -45)

def eraser():
    b = line((9.2, 19), (3.4, 13.2), (13, 3.6), (20.4, 11), (12.4, 19), closed=True)
    return U(b, fill((9.2, 19), (3.4, 13.2), (7.8, 8.8), (15.2, 16.2), (12.4, 19)), line((8, 20.6), (20.5, 20.6)))

def bucket():
    b = line((4.0, 12.4), (11.4, 5.0), (19.2, 12.8), (11.0, 20.0), closed=True)
    paint = fill((4.0, 12.6), (19.2, 12.8), (11.2, 20.0))
    drop = Polygon(curve((21, 14.6), (23.4, 18), (23, 21), (21, 21)) + curve((21, 21), (19, 21), (18.6, 18), (21, 14.6)))
    return U(b, paint, drop, line((11.4, 9.5), (7.6, 2.8)))

def gradient():
    """Six steps from solid to clear: a list of (shape, opacity)."""
    steps = [(box(4 + i * 16 / 6, 5.5, 4 + (i + 1) * 16 / 6, 18.5), 1 - i * .18) for i in range(6)]
    return [(rect(3.4, 5, 20.6, 19), 1)] + steps

def drop():
    return Polygon(curve((12, 2.5), (15, 8), (19, 11.5), (19, 15.4)) +
                   curve((19, 15.4), (19, 23.4), (5, 23.4), (5, 15.4)) +
                   curve((5, 15.4), (5, 11.5), (9, 8), (12, 2.5)))

def blur():
    d = drop()
    return U(d - d.buffer(-W), arc(12, 15.2, 3.6, 20, 90))

def dodge():
    return U(ring(9.4, 9, 5.8), line((13.6, 13.2), (21, 20.6), w=2.6))

def smudge():
    # pointing finger
    return U(line((8.2, 13.5), (8.2, 4.4), w=1.5), arc(9.9, 4.4, 1.7, 180, 360), line((11.6, 4.4), (11.6, 10.6)),
             line((11.6, 10.8), (18.6, 12.2), (19.2, 16.2), (17.4, 21.2), (9.6, 21.2), (4.2, 14.6), (5.8, 13.2), (8.2, 15.4)))

def pen():
    nib = line((12, 2.4), (17.6, 11.6), (15.2, 17.2), (8.8, 17.2), (6.4, 11.6), closed=True)
    return rot(U(nib, line((12, 2.4), (12, 10)), disc(12, 11.4, 1.6), rect(8.8, 19.2, 15.2, 21.6)), 0)

def text():
    return U(box(4, 3.6, 20, 6), box(4, 3.6, 5.8, 8.6), box(18.2, 3.6, 20, 8.6),
             box(10.8, 3.6, 13.2, 20.4), box(8.4, 18.8, 15.6, 20.4))

def dropper():
    return U(line((13.4, 6.6), (17.4, 10.6), w=2.6), line((15.6, 8.4), (19.4, 4.6), w=4.4),
             line((13.6, 8.4), (4.6, 17.4), (3.6, 20.4), (6.6, 19.4), (15.6, 10.4)))

def zoom():
    return U(ring(10, 10, 6.6), line((15, 15), (21, 21), w=2.6))

def crop():
    return U(line((6.5, 1.8), (6.5, 17.5), (22.2, 17.5)), line((1.8, 6.5), (17.5, 6.5), (17.5, 22.2)))

def lasso():
    loop = oval(12.6, 9, 9.2, 6.3) - oval(12.6, 9, 7.7, 4.8)
    return U(loop, ring(6.6, 16, 1.7, 1.4), bez((6.2, 17.8), (6.6, 20), (5.4, 21.4), (3.6, 22)))

def scissors():
    return U(ring(6, 18, 2.5), ring(18, 18, 2.5), line((7.4, 15.8), (15.6, 2.8)), line((16.6, 15.8), (8.4, 2.8)))

def person():
    return U(disc(12, 8, 3.3), Polygon(curve((5.6, 19), (5.6, 10.8), (18.4, 10.8), (18.4, 19))))

def frame_handles():
    g = [rect(5, 5, 19, 19, w=1.3)]
    g += [box(x - 1.8, y - 1.8, x + 1.8, y + 1.8) for x in (5, 19) for y in (5, 19)]
    return g

def rotate():
    return U(arc(12, 12.6, 7.6, -20, 250), head(8.0, 5.6, -28, 4.4))

def flip():
    return U(dashed(LineString([(12, 2), (12, 22)]), 2.4, 1.6), fill((9.4, 5.5), (9.4, 18.5), (2, 18.5)),
             line((15.2, 7.4), (15.2, 17.8), (21.2, 17.8), closed=True))

def warp():
    g = []
    for i in range(3):
        y = 5 + 7 * i
        g.append(bez((3, y), (8, y - 3.6), (15, y + 3.6), (21, y), w=1.3))
        g.append(bez((y, 3), (y - 3.6, 8), (y + 3.6, 15), (y, 21), w=1.3))
    return U(*g)

def cage():
    pts = [(12, 3.4), (20, 9), (17.4, 19.4), (6.6, 19.4), (4, 9)]
    return U(line(*pts, closed=True, w=1.3), *[disc(*p, 2.1) for p in pts])

def shape_tool():
    return U(rect(3, 3, 14.5, 14.5) - disc(15.4, 15.4, 7.0), ring(15.4, 15.4, 5.4))

def ruler():
    r = [rect(2, 8, 22, 16)]
    r += [line((x, 8), (x, 12 if i % 2 else 10.6), w=1.2) for i, x in enumerate((5.4, 8.7, 12, 15.3, 18.6))]
    return rot(U(*r), -45)

def airbrush():
    return U(rect(8, 10, 16, 21.4), box(9.6, 6.6, 14.4, 10), box(10.8, 4, 13.2, 7),
             *[disc(x, y, .85) for x, y in ((7.6, 4.2), (4.8, 2.6), (4.8, 5.8), (2.2, 4.2), (2.2, 1.4), (2.2, 7))])

def ink():
    return rot(U(fill((12, 22), (8.6, 13), (15.4, 13)) - LineString([(12, 22), (12, 16.5)]).buffer(.45), rect(9.2, 2.6, 14.8, 12.4)), 45)

def mypaint():
    return U(scale(brush(), .82, (0, 24)), bez((3, 6.5), (6, 1), (8.5, 10), (12, 4.4)))

def persp(solid=False):
    p = [(6.6, 5), (17.4, 5), (21.4, 19), (2.6, 19)]
    return U(line(*p, closed=True), line((12, 5), (12, 19), w=1.1), line((4.8, 11.4), (19.2, 11.4), w=1.1))

def cube():
    return U(line((12, 2.8), (20, 7.2), (20, 16.8), (12, 21.2), (4, 16.8), (4, 7.2), closed=True),
             line((4, 7.2), (12, 11.8), (20, 7.2)), line((12, 11.8), (12, 21.2)))

def align():
    return U(line((3, 2.5), (3, 21.5)), box(6, 5, 20.5, 10), box(6, 14, 14.5, 19))

def scale_tool():
    return U(rect(3, 11.5, 12.5, 21), line((14, 10), (18.4, 5.6)), head(21, 3, -45, 4.6),
             line((3, 7.5), (3, 3), (9, 3)))

def shear():
    return line((8, 5), (22, 5), (16, 19), (2, 19), closed=True)


# --- panel icons -----------------------------------------------------------

def layers():
    top = line((12, 3), (21.4, 8.4), (12, 13.8), (2.6, 8.4), closed=True)
    return U(top, line((2.6, 12.4), (12, 17.8), (21.4, 12.4)), line((2.6, 16.2), (12, 21.6), (21.4, 16.2)))

def eye():
    lid = Polygon(curve((1.6, 12), (6.5, 3.8), (17.5, 3.8), (22.4, 12)) + curve((22.4, 12), (17.5, 20.2), (6.5, 20.2), (1.6, 12)))
    return U(lid - lid.buffer(-W), disc(12, 12, 3.3))

def padlock():
    return U(box(4.6, 10.6, 19.4, 21), arc(12, 7.6, 4.3, 180, 360, w=1.9),
             line((7.7, 7.6), (7.7, 11), w=1.9), line((16.3, 7.6), (16.3, 11), w=1.9)) - U(disc(12, 14.8, 1.5), box(11.4, 15, 12.6, 18))

def folder():
    return line((2.6, 5), (9.4, 5), (11.4, 7.6), (21.4, 7.6), (21.4, 19.2), (2.6, 19.2), closed=True)

def new_doc():
    return U(rect(3.4, 3.4, 20.6, 20.6), line((12, 7.8), (12, 16.2)), line((7.8, 12), (16.2, 12)))

def trash():
    return U(line((3.6, 6), (20.4, 6)), line((9, 5.6), (9, 3), (15, 3), (15, 5.6)),
             line((5.4, 6), (6.6, 21.2), (17.4, 21.2), (18.6, 6)), line((10, 10), (10, 17.4)), line((14, 10), (14, 17.4)))

def mask():
    return rect(3, 5, 21, 19).union(disc(12, 12, 4.2))

def channels():
    return U(ring(12, 8.4, 5.2), ring(8, 15.2, 5.2), ring(16, 15.2, 5.2))

def paths():
    return U(bez((4.5, 19), (4.5, 8), (12, 5), (19, 5)), box(2.4, 17, 6.6, 21.2), box(17, 2.9, 21.2, 7.1),
             disc(8, 9.2, 2))

def fx():
    f = U(bez((3.4, 21), (7.4, 21.6), (6.8, 3), (12, 3.2), w=2), line((4.6, 10.6), (10.6, 10.6), w=1.8))
    return U(f, line((12.6, 11.6), (20.4, 20), w=2), line((20.4, 11.6), (12.6, 20), w=2))

def history():
    return U(arc(12.6, 12, 8, -150, 150), head(3.6, 10.0, 120, 4.6), line((12.6, 7), (12.6, 12.4), (16.4, 14.6)))

def sliders():
    g = []
    for y, x in ((5.5, 15.5), (12, 8), (18.5, 13.5)):
        g += [line((3, y), (21, y)) - disc(x, y, 3.4), ring(x, y, 2.2)]
    return U(*g)

def swap():
    return U(line((5.6, 16.6), (5.6, 5.6), (16.6, 5.6)), head(21, 5.6, 0, 5), head(5.6, 21, 90, 5))

def default_colors():
    return U(rect(9.5, 9.5, 21, 21), box(2.5, 2.5, 15, 15)) - (box(9.5, 9.5, 15.8, 15.8).buffer(0) - box(2.5, 2.5, 15, 15))


ICONS = {
    "gimp-wilber": hat_mono, "gimp-wilber-eek": hat_sad,
    "gimp-tool-move": move_tool, "gimp-tool-align": align,
    "gimp-tool-rect-select": lambda: dashed_rect(3, 4, 21, 20),
    "gimp-tool-ellipse-select": lambda: dashed(LineString(oval(12, 12, 9.2, 8).exterior.coords), 3.1, 2.3),
    "gimp-tool-free-select": lasso, "gimp-tool-iscissors": scissors,
    "gimp-tool-foreground-select": lambda: U(dashed_rect(2.6, 2.6, 21.4, 21.4), person()),
    "gimp-tool-paint-select": lambda: U(scale(brush(), .85, (24, 0)), dashed(LineString(disc(7.4, 16.6, 5.4).exterior.coords), 2.2, 2.0)) ,
    "gimp-tool-fuzzy-select": wand,
    "gimp-tool-by-color-select": lambda: U(box(3, 3, 10.4, 10.4), rect(14.2, 3.8, 20.2, 9.8), rect(3.8, 14.2, 9.8, 20.2), box(13.6, 13.6, 21, 21)),
    "gimp-tool-crop": crop,
    "gimp-tool-unified-transform": lambda: U(*frame_handles(), disc(12, 12, 1.7)),
    "gimp-tool-rotate": rotate, "gimp-tool-scale": scale_tool, "gimp-tool-shear": shear,
    "gimp-tool-flip": flip, "gimp-tool-perspective": persp, "gimp-tool-transform-3d": cube,
    "gimp-tool-handle-transform": lambda: U(line((5, 19), (12, 5), (19, 19), closed=True, w=1.3), *[disc(*p, 2.3) for p in ((5, 19), (12, 5), (19, 19))]),
    "gimp-tool-warp": warp, "gimp-tool-cage": cage,
    "gimp-tool-bucket-fill": bucket, "gimp-tool-gradient": gradient,
    "gimp-tool-paintbrush": brush, "gimp-tool-pencil": pencil, "gimp-tool-airbrush": airbrush,
    "gimp-tool-ink": ink, "gimp-tool-mypaint-brush": mypaint, "gimp-tool-eraser": eraser,
    "gimp-tool-clone": stamp, "gimp-tool-heal": bandage,
    "gimp-tool-perspective-clone": lambda: U(scale(stamp(), .72, (12, 0)), line((6, 18.6), (18, 18.6), (21.4, 22.4), (2.6, 22.4), closed=True, w=1.2)),
    "gimp-tool-smudge": smudge, "gimp-tool-blur": blur, "gimp-tool-dodge": dodge,
    "gimp-tool-path": pen, "gimp-tool-shape": shape_tool, "gimp-tool-text": text,
    "gimp-tool-color-picker": dropper, "gimp-tool-measure": ruler, "gimp-tool-zoom": zoom,
    "gimp-tool-options": sliders,
    "gimp-layers": layers, "gimp-layer": layers, "gimp-group-layer": folder, "gimp-layer-mask": mask,
    "gimp-channels": channels, "gimp-paths": paths, "gimp-path": paths,
    "gimp-visible": eye, "gimp-lock": padlock, "gimp-effects": fx, "gimp-undo-history": history,
    "gimp-swap-colors": swap, "gimp-default-colors": default_colors,
    "document-new": new_doc, "edit-delete": trash,
}


# --- output ----------------------------------------------------------------

def path_data(geom):
    geom = geom.simplify(.02)
    polys = geom.geoms if hasattr(geom, "geoms") else [geom]
    d = []
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            pts = list(r.coords)[:-1]
            d.append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z")
    return "".join(d)

def shapes(drawn, fill):
    layers = drawn if isinstance(drawn, list) else [(drawn, 1)]
    return "".join(
        f'<path fill="{fill}"' + (f' fill-opacity="{o:.2g}"' if o < 1 else "") +
        f' fill-rule="evenodd" d="{path_data(g)}"/>' for g, o in layers)

def svg(body, size=24, view=24):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 {view} {view}">{body}</svg>\n')

def tile(size=256):
    """Application icon: the mark on a violet tile."""
    body, feather = (affinity.affine_transform(g, [.74, 0, 0, .74, 3.12, 3.3]) for g in hat())
    return svg('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
               '<stop offset="0" stop-color="#6d3fd1"/><stop offset="1" stop-color="#35186f"/>'
               '</linearGradient></defs>'
               '<rect x="1" y="1" width="22" height="22" rx="4.6" fill="url(#g)"/>'
               f'<path fill="#f6efff" fill-rule="evenodd" d="{path_data(body)}"/>'
               f'<path fill="#ffc53d" fill-rule="evenodd" d="{path_data(feather)}"/>', size)

def wordmark():
    """P I M P, drawn rather than typeset so no font is needed."""
    P = lambda x: U(box(x, 0, x + 3, 16),
                    (LineString([(x + 1.5, 5), (x + 6, 5)]).buffer(5) -
                     LineString([(x + 1.5, 5), (x + 6, 5)]).buffer(2)) - box(x - 9, -9, x + 1, 20))
    I = lambda x: box(x, 0, x + 3, 16)
    M = lambda x: U(box(x, 0, x + 3, 16), box(x + 11, 0, x + 14, 16),
                    fill((x, 0), (x + 3.4, 0), (x + 7, 7.4), (x + 10.6, 0), (x + 14, 0), (x + 8.2, 12), (x + 5.8, 12)))
    return U(P(0), I(14.5), M(21), P(38.5))

def splash():
    body, feather = hat()
    d = lambda g, a: path_data(affinity.affine_transform(g, a))
    big = [17, 0, 0, 17, 60, 70]
    ghost = [44, 0, 0, 44, 330, -300]
    word = affinity.affine_transform(wordmark(), [4.6, 0, 0, 4.6, 88, 480])
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="750" viewBox="0 0 1200 750">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c1430"/>'
            '<stop offset=".55" stop-color="#43208c"/><stop offset="1" stop-color="#8a4be0"/></linearGradient></defs>'
            '<rect width="1200" height="750" fill="url(#g)"/>'
            f'<path fill="#fff" fill-opacity=".05" fill-rule="evenodd" d="{d(U(body, feather), ghost)}"/>'
            f'<path fill="#f6efff" fill-rule="evenodd" d="{d(body, big)}"/>'
            f'<path fill="#ffc53d" fill-rule="evenodd" d="{d(feather, big)}"/>'
            f'<path fill="#fff" fill-rule="evenodd" d="{path_data(word)}"/></svg>\n')

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    apps = OUT / "scalable" / "apps"
    apps.mkdir(parents=True)
    for name, draw in ICONS.items():
        drawn = draw()
        (apps / f"{name}.svg").write_text(svg(shapes(drawn, FG), 16))
        (apps / f"{name}-symbolic.svg").write_text(svg(shapes(drawn, "#bebebe"), 16))
    for name in ("gimp", "pimp", "org.gimp.GIMP"):
        (apps / f"{name}.svg").write_text(tile())
    (OUT / "index.theme").write_text(
        "[Icon Theme]\nName=PIMP\nComment=Flat icons for the PIMP skin\nExample=gimp-tool-move\n"
        "Inherits=Default\nDirectories=scalable/apps\n\n"
        "[scalable/apps]\nMinSize=1\nSize=128\nMaxSize=512\nContext=Applications\nType=Scalable\n")
    (ROOT / "extension" / "splashes" / "pimp-splash.svg").write_text(splash())

if __name__ == "__main__":
    main()
