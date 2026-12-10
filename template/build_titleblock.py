"""Build the MAGNARAB title block (design approved 10 Dec 2026) into the kit DXFs.

Replaces the geometry of blocks MAGNARAB_LAUNDRY_PROJECTS_TITLEBLOCK_A1 / _A3 in every
template DXF, keeping the block names, the size (A1 811 x 55 mm, A3 = x 400/811) and the
12 attribute tags, so magnarab_cad.py and existing AutoCAD inserts keep working.

Layout (left to right): logo panel | drawing title + project / client | 3 x 2 grid of
Drawing no., Revision, Scale, Date, Sheet, Status (status in a dark green badge) |
Drawn / Checked / Approved with signature lines. One teal line runs along the top edge.

Usage:  python3 build_titleblock.py        (run inside 1-rules/template)
"""
import os
import sys

import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import magnarab_logo  # noqa: E402

W, H = 811.0, 55.0                     # A1 block size, mm
ACCENT_H = 1.4
GREEN = (13, 56, 37)                   # MAGNARAB dark green (wordmark)
TEAL = (14, 136, 112)                  # logo frame teal, the one accent
GREY = (107, 119, 112)                 # labels
RULE = (201, 211, 206)                 # hairlines
FONT, FONT_B = "MAG_TB", "MAG_TB_BOLD"

# column edges (A1 mm)
X_BRAND, X_TITLE, X_META, X_SIGN = 0.0, 165.0, 466.0, 681.0
META_W = (X_SIGN - X_META) / 3
ROW_MID = (H - ACCENT_H) / 2


def build(doc, name, k):
    if name in doc.blocks:
        doc.blocks.delete_block(name, safe=False)
    blk = doc.blocks.new(name)
    for lay in ("TB_FRAME", "TB_RULES", "TB_ACCENT", "TB_TEXT", "TB_VALUES", "TB_LOGO", "TB_BADGE"):
        if lay not in doc.layers:
            doc.layers.add(lay)
    if FONT not in doc.styles:
        doc.styles.add(FONT, font="Montserrat-Regular.ttf")
    if FONT_B not in doc.styles:
        doc.styles.add(FONT_B, font="Montserrat-SemiBold.ttf")

    def line(x1, y1, x2, y2, rgb, layer="TB_RULES", lw=18):
        e = blk.add_line((x1 * k, y1 * k), (x2 * k, y2 * k), dxfattribs={"layer": layer, "lineweight": lw})
        e.rgb = rgb

    def solid(x1, y1, x2, y2, rgb, layer):
        h = blk.add_hatch(dxfattribs={"layer": layer})
        h.set_solid_fill(rgb=rgb)
        h.paths.add_polyline_path([(x1 * k, y1 * k), (x2 * k, y1 * k), (x2 * k, y2 * k), (x1 * k, y2 * k)], is_closed=True)

    def text(s, x, y, ht, rgb=GREY, bold=True, layer="TB_TEXT", align=TA.LEFT):
        t = blk.add_text(s, height=ht * k, dxfattribs={"layer": layer, "style": FONT_B if bold else FONT})
        t.rgb = rgb
        t.set_placement((x * k, y * k), align=align)

    def attdef(tag, x, y, ht, rgb=GREEN, align=TA.LEFT):
        a = blk.add_attdef(tag, insert=(x * k, y * k), text=tag.replace("_", " ").title(),
                           dxfattribs={"layer": "TB_VALUES", "height": ht * k, "style": FONT_B})
        a.rgb = rgb
        a.set_placement((x * k, y * k), align=align)

    def label(s, x, y):
        text(s.upper(), x, y, 2.8)

    top = H - ACCENT_H
    # frame and accent
    solid(0, top, W, H, TEAL, "TB_ACCENT")
    for x1, y1, x2, y2 in ((0, 0, W, 0), (0, 0, 0, top), (W, 0, W, top), (0, top, W, top)):
        line(x1, y1, x2, y2, GREEN, "TB_FRAME", 35)
    for x in (X_TITLE, X_META, X_SIGN):
        line(x, 0, x, top, RULE)

    # 1 brand panel: official logo + company line
    magnarab_logo.draw(blk, k, x0=8.0, y0=23.0, height=23.0)
    text("MAGNARAB Equipment Trading L.L.C.", 8, 15.5, 3.0, GREEN)
    text("Al Qusais Industrial Area 3, Dubai", 8, 10.5, 2.6, GREY, bold=False)
    text("+971 50 100 1175  ·  www.magnarab.com", 8, 5.5, 2.6, GREY, bold=False)

    # 2 title
    xt = X_TITLE + 10
    label("Drawing title", xt, 45.0)
    attdef("DRAWING_TITLE", xt, 34.5, 6.2)
    label("Project", xt, 16.5)
    attdef("PROJECT", xt, 8.0, 3.8)
    label("Client", xt + 150, 16.5)
    attdef("CLIENT", xt + 150, 8.0, 3.8)

    # 3 meta grid
    line(X_META, ROW_MID, X_SIGN, ROW_MID, RULE)
    for i in (1, 2):
        line(X_META + META_W * i, 0, X_META + META_W * i, top, RULE)
    cells = [("Drawing no.", "DRAWING_NO"), ("Revision", "REVISION"), ("Scale", "SCALE"),
             ("Date", "DATE"), ("Sheet", "SHEET"), ("Status", "STATUS")]
    for i, (lab, tag) in enumerate(cells):
        cx = X_META + META_W * (i % 3) + 7
        cy = top if i < 3 else ROW_MID
        label(lab, cx, cy - 7.0)
        if tag == "STATUS":
            solid(cx, cy - 20.0, cx + 52, cy - 12.0, GREEN, "TB_BADGE")
            attdef(tag, cx + 26, cy - 16.0, 3.3, (255, 255, 255), TA.MIDDLE_CENTER)
        else:
            attdef(tag, cx, cy - 17.5, 3.8)

    # 4 sign-offs
    xs = X_SIGN + 8
    for row, (lab, tag) in enumerate((("Drawn", "DRAWN_BY"), ("Checked", "CHECKED_BY"), ("Approved", "APPROVED_BY"))):
        y = 40.0 - row * 15.5
        label(lab, xs, y)
        attdef(tag, xs + 32, y, 3.6)
        line(xs + 32, y - 2.4, W - 8, y - 2.4, RULE)
    return blk


def rebuild(path):
    doc = ezdxf.readfile(path)
    names = {e.dxf.name for e in doc.modelspace().query("INSERT")}
    for name in [b.name for b in doc.blocks if b.name.startswith("MAGNARAB_LAUNDRY_PROJECTS_TITLEBLOCK")]:
        k = 1.0 if name.endswith("A1") else 400.0 / 811.0
        build(doc, name, k)
    # re-sync inserted attributes with the new definitions
    for ins in doc.modelspace().query("INSERT"):
        if not ins.dxf.name.startswith("MAGNARAB_LAUNDRY_PROJECTS_TITLEBLOCK"):
            continue
        old = {a.dxf.tag: a.dxf.text for a in ins.attribs}
        for a in list(ins.attribs):
            ins.attribs.remove(a)
            doc.entitydb.delete_entity(a)
        blkdef = doc.blocks.get(ins.dxf.name)
        for ad in blkdef.query("ATTDEF"):
            val = old.get(ad.dxf.tag, ad.dxf.text)
            a = ins.add_attrib(ad.dxf.tag, val, dxfattribs={"layer": ad.dxf.layer, "style": ad.dxf.style,
                                                         "height": ad.dxf.height * ins.dxf.xscale})
            a.rgb = ad.rgb
            a.dxf.halign, a.dxf.valign = ad.dxf.halign, ad.dxf.valign
            p = ins.dxf.insert
            s = ins.dxf.xscale
            a.dxf.insert = (p.x + ad.dxf.insert.x * s, p.y + ad.dxf.insert.y * s)
            a.dxf.align_point = (p.x + ad.dxf.align_point.x * s, p.y + ad.dxf.align_point.y * s)
    doc.saveas(path)
    print("rebuilt", os.path.basename(path), sorted(names))


if __name__ == "__main__":
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".dxf") and f.startswith("MAGNARAB_"):
            rebuild(os.path.join(HERE, f))
