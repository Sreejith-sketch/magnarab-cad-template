"""Put the official MAGNARAB logo (logos/MAGNARAB, 22 Nov 2026) into the title block.

Removes the retired logo (old green frame, grey marks, "MAGNARAB" text and
"Laundry Projects") from the MAGNARAB_LAUNDRY_PROJECTS_TITLEBLOCK_A1/A3 block
and draws magnarab-logo-icon-name-colour.svg as solid hatches in the logo panel.
Usage: import magnarab_logo; magnarab_logo.apply(doc)
"""
import os, re
from ezdxf import bbox

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "magnarab-logo-icon-name-colour.svg")
PANEL_W, TB_H = 198.0, 55.0          # A1 block units (mm); A3 = x 400/811
LOGO_H = 36.0                        # logo height on A1


def _paths(svg):
    s = open(svg).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    out = []
    for fill, d in re.findall(r'<path[^>]*fill="(#\w+)"[^>]*d="([^"]+)"', s):
        toks = re.findall(r'[MLHVQZ]|-?\d+(?:\.\d+)?', d)
        loops, cur, i, cmd, x, y = [], [], 0, None, 0.0, 0.0
        while i < len(toks):
            t = toks[i]
            if t.isalpha():
                cmd = t; i += 1
                if cmd == 'Z':
                    if len(cur) > 2: loops.append(cur)
                    cur = []
                continue
            n = lambda k: float(toks[i + k])
            if cmd == 'M':
                if len(cur) > 2: loops.append(cur)
                x, y = n(0), n(1); cur = [(x, y)]; i += 2; cmd = 'L'
            elif cmd == 'L':
                x, y = n(0), n(1); cur.append((x, y)); i += 2
            elif cmd == 'H':
                x = n(0); cur.append((x, y)); i += 1
            elif cmd == 'V':
                y = n(0); cur.append((x, y)); i += 1
            elif cmd == 'Q':
                cx, cy, ex, ey = n(0), n(1), n(2), n(3)
                for k in range(1, 9):
                    tt = k / 8
                    cur.append(((1-tt)**2*x + 2*(1-tt)*tt*cx + tt*tt*ex,
                                (1-tt)**2*y + 2*(1-tt)*tt*cy + tt*tt*ey))
                x, y = ex, ey; i += 4
        if len(cur) > 2: loops.append(cur)
        out.append((fill, loops))
    return vb, out


def draw(blk, k, x0, y0, height):
    """Draw the official logo (icon + MAGNARAB) as solid hatches; (x0, y0) bottom-left, A1 mm x k."""
    vb, paths = _paths(SVG)
    sc = height * k / vb[3]
    for fill, loops in paths:
        h = blk.add_hatch(dxfattribs={"layer": "TB_LOGO"})
        rgb = tuple(int(fill[j:j+2], 16) for j in (1, 3, 5))
        h.set_solid_fill(rgb=rgb)
        for lp in loops:
            h.paths.add_polyline_path(
                [(x0 * k + px * sc, y0 * k + (vb[3] - py) * sc) for px, py in lp], is_closed=True)
    return vb[2] * sc


def apply(doc):
    vb, paths = _paths(SVG)
    for blk in doc.blocks:
        if not blk.name.startswith("MAGNARAB_LAUNDRY_PROJECTS_TITLEBLOCK"):
            continue
        k = 1.0 if blk.name.endswith("A1") else 400.0 / 811.0
        dead = []
        for e in blk:
            if e.dxf.layer in ("TB_LOGO_GREEN", "TB_LOGO_SILVER", "TB_LOGO"):
                dead.append(e); continue
            if e.dxftype() == "TEXT" and e.dxf.text.strip() in ("MAGNARAB", "Laundry Projects"):
                dead.append(e); continue
            if e.dxftype() == "LINE" and e.dxf.layer == "TB_ACCENT":
                s, t = e.dxf.start, e.dxf.end
                if abs(s.y - t.y) < 1e-6 and max(s.x, t.x) < PANEL_W * k and min(s.x, t.x) > 1 * k:
                    dead.append(e)     # rule between old wordmark and "Laundry Projects"
        for e in dead:
            blk.delete_entity(e)
        if "TB_LOGO" not in doc.layers:
            doc.layers.add("TB_LOGO")
        sc = LOGO_H * k / vb[3]
        w = vb[2] * sc
        x0 = (PANEL_W * k - w) / 2
        y0 = (TB_H * k - LOGO_H * k) / 2
        for fill, loops in paths:
            h = blk.add_hatch(dxfattribs={"layer": "TB_LOGO"})
            h.rgb = tuple(int(fill[j:j+2], 16) for j in (1, 3, 5))
            h.set_solid_fill(rgb=h.rgb)
            for lp in loops:
                h.paths.add_polyline_path(
                    [(x0 + px * sc, y0 + (vb[3] - py) * sc) for px, py in lp], is_closed=True)
    return doc
