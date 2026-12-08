#!/usr/bin/env python3
"""
Generate clean, minimalist editable Draw.io (.drawio) diagrams inspired by GPU-Sentry.drawio:
- Varied component sizes with clear visual hierarchy (hero components vs. compact auxiliaries)
- Crisp vector icons (GPU chip, NVMe SSD cylinder, Pod cube) in both Matplotlib and Draw.io
- Minimal text: omit redundant explanations on self-explanatory blocks
- Intuitive plain-English labels (no cryptic U-P / T_A / T_B / 0 Readers)
"""
import html
import os
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use("Agg")
# Embed TrueType fonts in vector PDFs for IEEE submission.
matplotlib.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42})
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Rectangle

SOURCE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SOURCE_DIR)
DIAG_DIR = os.path.join(SOURCE_DIR, "diagrams")
FIG_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(DIAG_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

PALETTE = {
    "blue":   ("#dae8fc", "#6c8ebf"),
    "green":  ("#d5e8d4", "#82b366"),
    "yellow": ("#fff2cc", "#d6b656"),
    "orange": ("#ffe6cc", "#d79b00"),
    "purple": ("#e1d5e7", "#9673a6"),
    "red":    ("#f8cecc", "#b85450"),
    "gray":   ("#f5f5f5", "#666666"),
    "white":  ("#ffffff", "#666666"),
    # 8 distinct pair colors for full GPU-Domain topology visualization
    "p0": ("#cfe2ff", "#1d4ed8"),  # Blue
    "p1": ("#ccfbf1", "#0f766e"),  # Teal
    "p2": ("#ffedd5", "#c2410c"),  # Orange
    "p3": ("#fee2e2", "#b91c1c"),  # Red
    "p4": ("#ede9fe", "#6d28d9"),  # Purple
    "p5": ("#fce7f3", "#be185d"),  # Pink
    "p6": ("#dcfce7", "#15803d"),  # Green
    "p7": ("#fef9c3", "#a16207"),  # Amber
    # Subtle containers & semantic accents for Fig. 1 and Fig. 3
    "slate_bg":   ("#f8fafc", "#94a3b8"),
    "stage_hdr":  ("#eef2f6", "#64748b"),
    "purple_bg":  ("#faf7fc", "#9673a6"),
    "data_bg":    ("#fffafa", "#d9a3a0"),
    "amber_bg":   ("#fffbeb", "#d97706"),
    "domain_bg":  ("#f2fbf4", "#2f7a3e"),
    "ext_blue":   ("#dae8fc", "#2b6cb0"),
    "ext_green":  ("#d5e8d4", "#2f7a3e"),
    "ext_orange": ("#ffe6cc", "#c26d00"),
    "ext_purple": ("#e1d5e7", "#6b46c1"),
    "card_bg":    ("#fbfcfd", "#cbd5e1"),
}


def draw_ssd_icon(ax, cx, cy, w=18, h=22, color="#b86b00", fill="#ffe0b2", zorder=6):
    """Draw a clean flat cylindrical NVMe SSD icon."""
    ry = h * 0.20
    body_h = h - ry
    rect = Rectangle((cx - w / 2, cy - body_h / 2), w, body_h,
                     facecolor=fill, edgecolor=color, lw=0.95, zorder=zorder)
    ax.add_patch(rect)
    top = Ellipse((cx, cy - body_h / 2), w, ry * 2,
                  facecolor="#fff3e0", edgecolor=color, lw=0.95, zorder=zorder + 0.2)
    bot = Ellipse((cx, cy + body_h / 2), w, ry * 2,
                  facecolor=fill, edgecolor=color, lw=0.95, zorder=zorder - 0.1)
    ax.add_patch(bot)
    ax.add_patch(top)
    # Subtle platter/LED line
    ax.plot([cx - w * 0.30, cx + w * 0.30], [cy + 1.5, cy + 1.5], color=color, lw=0.7, zorder=zorder + 0.3)


def draw_gpu_icon(ax, cx, cy, size=20, color="#2f6b3a", fill="#c8e6c9", zorder=6):
    """Draw a clean flat GPU chip icon with pins."""
    half = size / 2.0
    # Pins on all 4 sides
    for off in (-0.30, 0.0, 0.30):
        d = off * size
        ax.plot([cx + d, cx + d], [cy - half - 3.2, cy - half], color=color, lw=0.85, zorder=zorder)
        ax.plot([cx + d, cx + d], [cy + half, cy + half + 3.2], color=color, lw=0.85, zorder=zorder)
        ax.plot([cx - half - 3.2, cx - half], [cy + d, cy + d], color=color, lw=0.85, zorder=zorder)
        ax.plot([cx + half, cx + half + 3.2], [cy + d, cy + d], color=color, lw=0.85, zorder=zorder)
    outer = FancyBboxPatch((cx - half, cy - half), size, size,
                           boxstyle="round,pad=0,rounding_size=2.2",
                           facecolor=fill, edgecolor=color, lw=0.95, zorder=zorder + 0.1)
    inner = Rectangle((cx - half * 0.52, cy - half * 0.52), size * 0.52, size * 0.52,
                      facecolor="#ffffff", edgecolor=color, lw=0.75, zorder=zorder + 0.2)
    ax.add_patch(outer)
    ax.add_patch(inner)


def draw_pod_icon(ax, cx, cy, size=16, color="#3b6ea5", fill="#e3f0ff", zorder=6):
    """Draw a clean isometric container/Pod hexagon icon."""
    r = size * 0.56
    pts = [
        (cx, cy - r),
        (cx + r * 0.86, cy - r * 0.5),
        (cx + r * 0.86, cy + r * 0.5),
        (cx, cy + r),
        (cx - r * 0.86, cy + r * 0.5),
        (cx - r * 0.86, cy - r * 0.5),
    ]
    poly = patches.Polygon(pts, closed=True, facecolor=fill, edgecolor=color, lw=0.95, zorder=zorder)
    ax.add_patch(poly)
    ax.plot([cx, cx], [cy, cy + r], color=color, lw=0.75, zorder=zorder + 0.2)
    ax.plot([cx, cx + r * 0.86], [cy, cy - r * 0.5], color=color, lw=0.75, zorder=zorder + 0.2)
    ax.plot([cx, cx - r * 0.86], [cy, cy - r * 0.5], color=color, lw=0.75, zorder=zorder + 0.2)


class DrawioDiagram:
    def __init__(self, name, width, height):
        self.name = name
        self.width = width
        self.height = height
        self.boxes = []
        self.edges = []
        self.icons = []
        self._id = 2

    def next_id(self):
        i = str(self._id)
        self._id += 1
        return i

    def add_box(self, x, y, w, h, title="", subtitle="", color="white",
                dashed=False, title_size=8.2, sub_size=6.3, title_bold=True,
                rounded=True, align="center", valign="middle", lw=0.95, zorder=2,
                icon=None, text_x_offset=0.0, stacked=False, text_color=None,
                sub_color=None, pad_x=10.0, pad_y=8.0, rounding=6.0,
                borderless=False, emit_lw=False):
        bid = self.next_id()
        self.boxes.append(dict(
            id=bid, x=x, y=y, w=w, h=h, title=title, subtitle=subtitle,
            color=color, dashed=dashed, title_size=title_size, sub_size=sub_size,
            title_bold=title_bold, rounded=rounded, align=align, valign=valign,
            lw=0.0 if borderless else lw, zorder=zorder, icon=icon,
            text_x_offset=text_x_offset, stacked=stacked, text_color=text_color,
            sub_color=sub_color, pad_x=pad_x, pad_y=pad_y, rounding=rounding,
            borderless=borderless, emit_lw=emit_lw
        ))
        return bid

    def add_icon(self, kind, cx, cy, size=18, color=None, fill=None, zorder=6):
        self.icons.append(dict(kind=kind, cx=cx, cy=cy, size=size, color=color, fill=fill, zorder=zorder))

    def add_edge(self, points, source=None, target=None, color="#333333", dashed=False,
                 label="", label_pos=None, lw=1.15, arrow_end=True, arrow_start=False,
                 fontsize=6.4, zorder=5, label_color=None, label_bold=False, label_bg=False,
                 split_at_label=False, label_half_w=0.0, label_half_h=0.0, start_dot=False):
        eid = self.next_id()
        self.edges.append(dict(
            id=eid, points=points, source=source, target=target, color=color, dashed=dashed,
            label=label, label_pos=label_pos, lw=lw, arrow_end=arrow_end,
            arrow_start=arrow_start, fontsize=fontsize, zorder=zorder,
            label_color=label_color, label_bold=label_bold, label_bg=label_bg,
            split_at_label=split_at_label, label_half_w=label_half_w,
            label_half_h=label_half_h, start_dot=start_dot
        ))
        return eid

    def _format_drawio_html(self, b):
        t_px = int(round(b["title_size"] * 1.45))
        s_px = int(round(b["sub_size"] * 1.45))
        parts = []
        t_col = b.get("text_color")
        s_col = b.get("sub_color") or "#333333"
        if b["title"]:
            t_esc = html.escape(b["title"]).replace("\n", "<br>")
            c_css = f";color:{t_col}" if t_col else ""
            if b["title_bold"]:
                parts.append(f'<b style="font-size:{t_px}px{c_css}">{t_esc}</b>')
            else:
                parts.append(f'<span style="font-size:{t_px}px{c_css}">{t_esc}</span>')
        if b["subtitle"]:
            s_esc = html.escape(b["subtitle"]).replace("\n", "<br>")
            parts.append(f'<font style="font-size:{s_px}px;color:{s_col}">{s_esc}</font>')
        return "<br>".join(parts)

    def to_drawio_xml(self):
        mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
        diagram = ET.SubElement(mxfile, "diagram", id="page1", name=self.name)
        model = ET.SubElement(
            diagram, "mxGraphModel",
            dx="1200", dy="800", grid="1", gridSize="10", guides="1",
            tooltips="1", connect="1", arrows="1", fold="1", page="1",
            pageScale="1", pageWidth=str(int(self.width)), pageHeight=str(int(self.height)),
            math="0", shadow="0"
        )
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")

        for b in self.boxes:
            fill, stroke = PALETTE[b["color"]]
            if b.get("stacked"):
                bg_id = f"{b['id']}_bg"
                bg_style = (
                    f"rounded={'1' if b['rounded'] else '0'};whiteSpace=wrap;html=1;"
                    f"fillColor={fill};strokeColor={stroke};strokeWidth=0.9;opacity=75;"
                )
                bg_cell = ET.SubElement(root, "mxCell", id=bg_id, value="", style=bg_style, vertex="1", parent="1")
                ET.SubElement(
                    bg_cell, "mxGeometry", x=str(b["x"] - 5), y=str(b["y"] - 4),
                    width=str(b["w"]), height=str(b["h"]), **{"as": "geometry"}
                )
            xml_fill = "none" if b.get("borderless") else fill
            xml_stroke = "none" if b.get("borderless") else stroke
            style_parts = [
                f"rounded={'1' if b['rounded'] else '0'}",
                "whiteSpace=wrap", "html=1",
                f"fillColor={xml_fill}", f"strokeColor={xml_stroke}",
                "fontFamily=Helvetica",
                f"align={b['align']}",
                f"verticalAlign={b['valign']}",
            ]
            if b.get("emit_lw"):
                style_parts.append(f"strokeWidth={b['lw']}")
            if b["icon"] in ("ssd", "cylinder_box"):
                style_parts.insert(0, "shape=cylinder3;boundedLbl=1;size=10")
            elif b["icon"] == "diamond":
                style_parts.insert(0, "rhombus;whiteSpace=wrap")
            if b["dashed"]:
                style_parts.append("dashed=1")
            cell = ET.SubElement(
                root, "mxCell", id=b["id"], value=self._format_drawio_html(b),
                style=";".join(style_parts) + ";", vertex="1", parent="1"
            )
            ET.SubElement(
                cell, "mxGeometry", x=str(b["x"]), y=str(b["y"]),
                width=str(b["w"]), height=str(b["h"]), **{"as": "geometry"}
            )

        for e in self.edges:
            style_parts = [
                "edgeStyle=orthogonalEdgeStyle", "rounded=0", "orthogonalLoop=1",
                "jettySize=auto", "html=1",
                f"strokeColor={e['color']}",
                f"strokeWidth={e['lw']}",
                f"endArrow={'classic' if e['arrow_end'] else 'none'}",
                f"startArrow={'classic' if e['arrow_start'] else 'none'}",
            ]
            if e["dashed"]:
                style_parts.append("dashed=1")
            if e["label"] and not e.get("label_bg", False):
                style_parts.append("labelBackgroundColor=none")
            if e.get("start_dot"):
                dot_cell = ET.SubElement(
                    root, "mxCell", id=f"{e['id']}_dot", value="",
                    style=f"ellipse;fillColor={e['color']};strokeColor={e['color']};",
                    vertex="1", parent="1"
                )
                ET.SubElement(
                    dot_cell, "mxGeometry",
                    x=str(e["points"][0][0] - 2.6), y=str(e["points"][0][1] - 2.6),
                    width="5.2", height="5.2", **{"as": "geometry"}
                )
            attribs = dict(id=e["id"], value=e["label"], style=";".join(style_parts) + ";",
                           edge="1", parent="1")
            if e["source"] is not None:
                attribs["source"] = e["source"]
            if e["target"] is not None:
                attribs["target"] = e["target"]
            cell = ET.SubElement(root, "mxCell", **attribs)
            geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
            p0 = e["points"][0]
            p1 = e["points"][-1]
            if e["source"] is None:
                ET.SubElement(geom, "mxPoint", x=str(p0[0]), y=str(p0[1]), **{"as": "sourcePoint"})
            if e["target"] is None:
                ET.SubElement(geom, "mxPoint", x=str(p1[0]), y=str(p1[1]), **{"as": "targetPoint"})
            if len(e["points"]) > 2:
                arr = ET.SubElement(geom, "Array", **{"as": "points"})
                for px, py in e["points"][1:-1]:
                    ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))

        ET.indent(mxfile, space="  ")
        return ET.tostring(mxfile, encoding="unicode", xml_declaration=True)

    def render(self, stem, fig_width_in=7.1):
        drawio_path = os.path.join(DIAG_DIR, f"{stem}.drawio")
        with open(drawio_path, "w", encoding="utf-8") as f:
            f.write(self.to_drawio_xml())

        aspect = self.height / self.width
        fig, ax = plt.subplots(figsize=(fig_width_in, fig_width_in * aspect))
        ax.set_xlim(0, self.width)
        ax.set_ylim(self.height, 0)
        ax.axis("off")
        plt.subplots_adjust(left=0, right=1, top=1, bottom=0)

        pt_to_data = self.width / (fig_width_in * 72.0)

        for b in self.boxes:
            fill, stroke = PALETTE[b["color"]]
            ls = "--" if b["dashed"] else "-"
            if b.get("icon") == "cylinder_box":
                # Clean flat storage cylinder for SwapDomain / SSD nodes
                cx_b = b["x"] + b["w"] / 2.0
                ry = 4.2
                body_y = b["y"] + ry
                body_h = b["h"] - 2 * ry
                bot_e = Ellipse((cx_b, body_y + body_h), b["w"], ry * 2,
                                facecolor=fill, edgecolor=stroke, lw=b["lw"], linestyle=ls, zorder=b["zorder"])
                rect_b = Rectangle((b["x"], body_y), b["w"], body_h,
                                   facecolor=fill, edgecolor="none", zorder=b["zorder"] + 0.05)
                ax.add_patch(bot_e)
                ax.add_patch(rect_b)
                ax.plot([b["x"], b["x"]], [body_y, body_y + body_h], color=stroke, lw=b["lw"], linestyle=ls, zorder=b["zorder"] + 0.1)
                ax.plot([b["x"] + b["w"], b["x"] + b["w"]], [body_y, body_y + body_h], color=stroke, lw=b["lw"], linestyle=ls, zorder=b["zorder"] + 0.1)
                top_e = Ellipse((cx_b, body_y), b["w"], ry * 2,
                                facecolor="#ffffff", edgecolor=stroke, lw=b["lw"], linestyle=ls, zorder=b["zorder"] + 0.15)
                # Tinted top cap (blend fill gently)
                top_e.set_facecolor(fill)
                ax.add_patch(top_e)
            elif b.get("icon") == "diamond":
                cx_d = b["x"] + b["w"] / 2.0
                cy_d = b["y"] + b["h"] / 2.0
                pts_d = [
                    (cx_d, b["y"]),
                    (b["x"] + b["w"], cy_d),
                    (cx_d, b["y"] + b["h"]),
                    (b["x"], cy_d),
                ]
                poly_d = patches.Polygon(pts_d, closed=True, facecolor=fill, edgecolor=stroke,
                                         linewidth=b["lw"], linestyle=ls, zorder=b["zorder"])
                ax.add_patch(poly_d)
            elif b.get("icon") == "chip_box":
                # Distinct GPU chip box with subtle pins on top & bottom edges
                for frac in (0.25, 0.50, 0.75):
                    px = b["x"] + b["w"] * frac
                    ax.plot([px, px], [b["y"] - 3.5, b["y"]], color=stroke, lw=1.1, zorder=b["zorder"] - 0.1)
                    ax.plot([px, px], [b["y"] + b["h"], b["y"] + b["h"] + 3.5], color=stroke, lw=1.1, zorder=b["zorder"] - 0.1)
                patch = FancyBboxPatch(
                    (b["x"], b["y"]), b["w"], b["h"],
                    boxstyle="round,pad=0,rounding_size=2.5",
                    facecolor=fill, edgecolor=stroke, linewidth=b["lw"],
                    linestyle=ls, zorder=b["zorder"]
                )
                ax.add_patch(patch)
            elif b["rounded"]:
                if b.get("stacked"):
                    bg_patch = FancyBboxPatch(
                        (b["x"] - 5.0, b["y"] - 4.0), b["w"], b["h"],
                        boxstyle=f"round,pad=0,rounding_size={b.get('rounding', 6.0)}",
                        facecolor=fill, edgecolor=stroke, linewidth=max(0.75, b["lw"] * 0.65),
                        alpha=0.65, linestyle=ls, zorder=b["zorder"] - 0.1
                    )
                    ax.add_patch(bg_patch)
                patch = FancyBboxPatch(
                    (b["x"], b["y"]), b["w"], b["h"],
                    boxstyle=f"round,pad=0,rounding_size={b.get('rounding', 6.0)}",
                    facecolor=fill, edgecolor=stroke, linewidth=b["lw"],
                    linestyle=ls, zorder=b["zorder"]
                )
                ax.add_patch(patch)
            else:
                if not b.get("borderless"):
                    patch = patches.Rectangle(
                        (b["x"], b["y"]), b["w"], b["h"],
                        facecolor=fill, edgecolor=stroke, linewidth=b["lw"],
                        linestyle=ls, zorder=b["zorder"]
                    )
                    ax.add_patch(patch)

            pad_x = b.get("pad_x", 10.0)
            pad_y = b.get("pad_y", 8.0)
            if b["align"] == "left":
                tx = b["x"] + pad_x + b["text_x_offset"]
                ha = "left"
            elif b["align"] == "right":
                tx = b["x"] + b["w"] - pad_x + b["text_x_offset"]
                ha = "right"
            else:
                tx = b["x"] + b["w"] / 2.0 + b["text_x_offset"]
                ha = "center"

            has_t = bool(b["title"])
            has_s = bool(b["subtitle"])
            t_col = b.get("text_color")
            s_col = b.get("sub_color") or "#333333"

            if has_t and not has_s:
                if b.get("icon") == "cylinder_box":
                    ty, va = b["y"] + b["h"] * 0.62, "center"
                elif b["valign"] == "top":
                    ty, va = b["y"] + pad_y, "top"
                elif b["valign"] == "bottom":
                    ty, va = b["y"] + b["h"] - pad_y + 1, "bottom"
                else:
                    ty, va = b["y"] + b["h"] / 2.0, "center"
                ax.text(
                    tx, ty, b["title"], ha=ha, va=va,
                    fontsize=b["title_size"],
                    fontweight="bold" if b["title_bold"] else "normal",
                    fontfamily="DejaVu Sans", color=t_col or "#1a1a1a",
                    zorder=b["zorder"] + 0.5, linespacing=1.18
                )
            elif has_t and has_s:
                t_lines = b["title"].count("\n") + 1
                s_lines = b["subtitle"].count("\n") + 1
                t_h = t_lines * b["title_size"] * 1.18 * pt_to_data
                s_h = s_lines * b["sub_size"] * 1.20 * pt_to_data
                gap = max(2.6, b["sub_size"] * 0.40 * pt_to_data)
                total_h = t_h + gap + s_h
                if b.get("icon") == "cylinder_box":
                    top_y = b["y"] + 8.5 + (b["h"] - 8.5 - total_h) / 2.0
                elif b["valign"] == "top":
                    top_y = b["y"] + pad_y
                else:
                    top_y = b["y"] + (b["h"] - total_h) / 2.0
                t_cy = top_y + t_h / 2.0
                s_cy = top_y + t_h + gap + s_h / 2.0
                ax.text(
                    tx, t_cy, b["title"], ha=ha, va="center",
                    fontsize=b["title_size"],
                    fontweight="bold" if b["title_bold"] else "normal",
                    fontfamily="DejaVu Sans", color=t_col or "#111111",
                    zorder=b["zorder"] + 0.5, linespacing=1.15
                )
                ax.text(
                    tx, s_cy, b["subtitle"], ha=ha, va="center",
                    fontsize=b["sub_size"], fontweight="normal",
                    fontfamily="DejaVu Sans", color=s_col,
                    zorder=b["zorder"] + 0.5, linespacing=1.20
                )

        for ic in self.icons:
            if ic["kind"] == "ssd":
                draw_ssd_icon(ax, ic["cx"], ic["cy"], w=ic["size"], h=ic["size"] * 1.22,
                              color=ic["color"] or "#b86b00", fill=ic["fill"] or "#ffe0b2", zorder=ic["zorder"])
            elif ic["kind"] == "gpu":
                draw_gpu_icon(ax, ic["cx"], ic["cy"], size=ic["size"],
                              color=ic["color"] or "#2f6b3a", fill=ic["fill"] or "#c8e6c9", zorder=ic["zorder"])
            elif ic["kind"] == "pod":
                draw_pod_icon(ax, ic["cx"], ic["cy"], size=ic["size"],
                              color=ic["color"] or "#3b6ea5", fill=ic["fill"] or "#e3f0ff", zorder=ic["zorder"])

        def _clip_segment_for_gap(pA, pB, lx, ly, hw, hh):
            if hw <= 0 and hh <= 0:
                return [(pA, pB)]
            x0, y0 = pA
            x1, y1 = pB
            if abs(x1 - x0) < 1e-6 and abs(lx - x0) <= hw:
                ylo, yhi = min(y0, y1), max(y0, y1)
                g0, g1 = ly - hh, ly + hh
                if g1 <= ylo or g0 >= yhi:
                    return [(pA, pB)]
                sign = 1.0 if y1 >= y0 else -1.0
                segs = []
                if sign > 0:
                    if g0 > y0:
                        segs.append(((x0, y0), (x0, g0)))
                    if y1 > g1:
                        segs.append(((x0, g1), (x0, y1)))
                else:
                    if y0 > g1:
                        segs.append(((x0, y0), (x0, g1)))
                    if g0 > y1:
                        segs.append(((x0, g0), (x0, y1)))
                return segs
            if abs(y1 - y0) < 1e-6 and abs(ly - y0) <= hh:
                xlo, xhi = min(x0, x1), max(x0, x1)
                g0, g1 = lx - hw, lx + hw
                if g1 <= xlo or g0 >= xhi:
                    return [(pA, pB)]
                sign = 1.0 if x1 >= x0 else -1.0
                segs = []
                if sign > 0:
                    if g0 > x0:
                        segs.append(((x0, y0), (g0, y0)))
                    if x1 > g1:
                        segs.append(((g1, y0), (x1, y0)))
                else:
                    if x0 > g1:
                        segs.append(((x0, y0), (g1, y0)))
                    if g0 > x1:
                        segs.append(((g0, y0), (x1, y0)))
                return segs
            return [(pA, pB)]

        def _draw_arrow_triangle(tip, tail, color, head_len, head_hw, zorder):
            dx = tip[0] - tail[0]
            dy = tip[1] - tail[1]
            L = max((dx * dx + dy * dy) ** 0.5, 1e-6)
            ux, uy = dx / L, dy / L
            base_x = tip[0] - ux * head_len
            base_y = tip[1] - uy * head_len
            notch_x = tip[0] - ux * (head_len * 0.86)
            notch_y = tip[1] - uy * (head_len * 0.86)
            px, py = -uy, ux
            tri = [
                (tip[0], tip[1]),
                (base_x + px * head_hw, base_y + py * head_hw),
                (notch_x, notch_y),
                (base_x - px * head_hw, base_y - py * head_hw),
            ]
            ax.add_patch(patches.Polygon(tri, closed=True, facecolor=color, edgecolor="none", zorder=zorder))

        for e in self.edges:
            pts = list(e["points"])
            ls = "--" if e["dashed"] else "-"
            if e["label"]:
                if e["label_pos"] is not None:
                    lx, ly = e["label_pos"]
                else:
                    mid = len(pts) // 2
                    lx = (pts[mid - 1][0] + pts[mid][0]) / 2.0
                    ly = (pts[mid - 1][1] + pts[mid][1]) / 2.0
            else:
                lx, ly = None, None

            hw = e.get("label_half_w", 0.0)
            hh = e.get("label_half_h", 0.0)
            use_split = bool(e.get("split_at_label") and e["label"] and lx is not None)

            # Unified, proportional crisp vector arrowheads for both single- and multi-segment edges
            shaft_w = e["lw"] * pt_to_data
            base_head_len = max(8.2, shaft_w * 2.15)
            base_head_hw = max(3.6, shaft_w * 1.05)

            first_L = max(((pts[1][0] - pts[0][0]) ** 2 + (pts[1][1] - pts[0][1]) ** 2) ** 0.5, 1e-6)
            last_L = max(((pts[-1][0] - pts[-2][0]) ** 2 + (pts[-1][1] - pts[-2][1]) ** 2) ** 0.5, 1e-6)
            is_single = (len(pts) == 2)
            max_frac = 0.38 if (is_single and e["arrow_start"] and e["arrow_end"]) else 0.48

            hl_start = min(base_head_len, first_L * max_frac) if e["arrow_start"] else 0.0
            hw_start = base_head_hw * (hl_start / base_head_len) if hl_start > 0 else 0.0
            hl_end = min(base_head_len, last_L * max_frac) if e["arrow_end"] else 0.0
            hw_end = base_head_hw * (hl_end / base_head_len) if hl_end > 0 else 0.0

            shaft_pts = list(pts)
            if e["arrow_start"] and first_L > hl_start:
                trim_s = hl_start * 0.78
                ux0 = (pts[1][0] - pts[0][0]) / first_L
                uy0 = (pts[1][1] - pts[0][1]) / first_L
                shaft_pts[0] = (pts[0][0] + ux0 * trim_s, pts[0][1] + uy0 * trim_s)
            if e["arrow_end"] and last_L > hl_end:
                trim_e = hl_end * 0.78
                ux1 = (pts[-1][0] - pts[-2][0]) / last_L
                uy1 = (pts[-1][1] - pts[-2][1]) / last_L
                shaft_pts[-1] = (pts[-1][0] - ux1 * trim_e, pts[-1][1] - uy1 * trim_e)

            if use_split:
                for k in range(len(shaft_pts) - 1):
                    for sA, sB in _clip_segment_for_gap(shaft_pts[k], shaft_pts[k + 1], lx, ly, hw, hh):
                        ax.plot([sA[0], sB[0]], [sA[1], sB[1]], color=e["color"],
                                linewidth=e["lw"], linestyle=ls, solid_capstyle="butt",
                                dash_capstyle="butt", solid_joinstyle="miter", zorder=e["zorder"])
            else:
                xs = [p[0] for p in shaft_pts]
                ys = [p[1] for p in shaft_pts]
                ax.plot(xs, ys, color=e["color"], linewidth=e["lw"], linestyle=ls,
                        solid_capstyle="butt", dash_capstyle="butt",
                        solid_joinstyle="miter", zorder=e["zorder"])

            if e["arrow_end"]:
                _draw_arrow_triangle(pts[-1], pts[-2], e["color"], hl_end, hw_end, e["zorder"] + 0.15)
            if e["arrow_start"]:
                _draw_arrow_triangle(pts[0], pts[1], e["color"], hl_start, hw_start, e["zorder"] + 0.15)

            if e.get("start_dot"):
                ax.add_patch(Ellipse(
                    pts[0], 5.2, 5.2, facecolor=e["color"],
                    edgecolor=e["color"], lw=0.5, zorder=e["zorder"] + 0.2
                ))

            if e["label"]:
                if e["label_pos"] is not None:
                    lx, ly = e["label_pos"]
                else:
                    mid = len(pts) // 2
                    lx = (pts[mid - 1][0] + pts[mid][0]) / 2.0
                    ly = (pts[mid - 1][1] + pts[mid][1]) / 2.0
                bbox_kw = dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.95) if e.get("label_bg", False) else None
                ax.text(
                    lx, ly, e["label"], ha="center", va="center",
                    fontsize=e["fontsize"], fontfamily="DejaVu Sans",
                    fontweight="bold" if e.get("label_bold") else "normal",
                    color=e.get("label_color") or "#222222",
                    bbox=bbox_kw,
                    zorder=e["zorder"] + 1
                )

        pdf_path = os.path.join(FIG_DIR, f"{stem}.pdf")
        fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.03)
        plt.close(fig)
        print(f"Generated {drawio_path} -> {pdf_path}")


def build_fig1_architecture():
    """
    Fig 1: Planar, crossing-free end-to-end architecture showing:
    - Pure sequential workflow ①–⑥: ① Submit -> ② On-Demand -> ③ Provision Domain ->
      ④ Compound Claim -> ⑤ NodePrepare -> ⑥ CDI / MPS Daemon
    - Dedicated ScadaRequest Controller*, SwapDomain Controller* (Server Lifecycle & DRA Capacity),
      PV / PVC, and SCADA CSI* (Volume Controller) positioned left-center directly above Pods
    - Unified branched Named Slab RO/RW Grant to both Tenant App Pods and SCADA Server Pod
    - Explicit SwapDomain boundary on Worker Node (SCADA Server Pod + Server GPU + NVMe SSDs)
      and crisp red GPU-initiated data path (CUDA IPC, NVMe Cmds, direct PCIe DMA).
    """
    d = DrawioDiagram("SCADA-for-Kubernetes-Architecture", 1040, 566)

    # Subtle corner legend: * = Our Extensions
    d.add_box(22, 16, 178, 22, title="* = Our Extensions", color="white",
              rounded=False, borderless=True, title_size=6.5, title_bold=True,
              text_color="#1e293b", align="left", pad_x=2, zorder=3)

    # ==================== LAYER 1: CRDs (TOP) ====================
    b_req = d.add_box(366, 12, 288, 40, title="ScadaRequest* (CRD)",
                      subtitle="GPU / MIG, Swap Quota, Named Slab",
                      color="ext_blue", lw=1.55, emit_lw=True, stacked=True,
                      title_size=7.3, sub_size=5.5, zorder=4)

    b_sd_crd = d.add_box(780, 12, 220, 40, title="SwapDomain* (CRD)",
                         subtitle="Shared / Dedicated Pool",
                         color="ext_green", lw=1.55, emit_lw=True, stacked=True,
                         title_size=7.3, sub_size=5.5, zorder=4)

    # ==================== LAYER 2: K8S CONTROL PLANE ====================
    d.add_box(16, 74, 1008, 172,
              title="Kubernetes Control Plane",
              color="slate_bg", dashed=True, lw=0.85,
              title_size=7.3, text_color="#334155", align="left", valign="top",
              pad_x=12, pad_y=6, zorder=1)

    b_dra = d.add_box(28, 98, 186, 56, title="K8s Scheduler & DRA",
                      subtitle="Pair-First Co-Allocation*",
                      color="purple", lw=1.0, title_size=7.1, sub_size=5.3, zorder=3)

    b_req_ctrl = d.add_box(398, 96, 224, 58, title="ScadaRequest Controller*",
                           subtitle="Claims, Slabs & On-Demand",
                           color="ext_green", lw=1.7, emit_lw=True, title_size=7.0, sub_size=5.3, zorder=3)

    b_sd_ctrl = d.add_box(774, 96, 232, 58, title="SwapDomain Controller*",
                          subtitle="Server Lifecycle & DRA Capacity",
                          color="ext_green", lw=1.7, emit_lw=True, title_size=7.1, sub_size=5.2, zorder=3)

    # Lower Row inside Control Plane (LEFT-CENTER): PV / PVC & SCADA CSI*
    b_pvpvc = d.add_box(296, 182, 138, 52, title="PV / PVC",
                        subtitle="Named Slab",
                        color="white", lw=1.05, rounding=5,
                        title_size=7.0, sub_size=5.3, text_color="#1e293b", zorder=3)

    b_csi = d.add_box(522, 182, 152, 52, title="SCADA CSI*",
                      subtitle="Volume Controller",
                      color="ext_orange", lw=1.65, emit_lw=True,
                      title_size=7.2, sub_size=5.3, zorder=3)

    # --- Control Plane Edges (PURE SEQUENTIAL ①–⑥, ZERO CROSSINGS) ---
    d.add_edge([(510, 52), (510, 96)], source=b_req, target=b_req_ctrl,
               color="#2b6cb0", lw=1.35, label="① Submit",
               label_pos=(552, 65), fontsize=5.8, label_color="#1e3a5f", label_bold=True, zorder=5)

    d.add_edge([(622, 114), (684, 114), (684, 32), (775, 32)],
               source=b_req_ctrl, target=b_sd_crd,
               color="#2f7a3e", lw=1.25, dashed=True, label="② On-Demand",
               label_pos=(726, 21), fontsize=5.4, label_color="#1f5a2c", label_bold=True, zorder=5)

    d.add_edge([(890, 52), (890, 96)], source=b_sd_crd, target=b_sd_ctrl,
               color="#2f7a3e", lw=1.3, zorder=5)

    d.add_edge([(398, 136), (214, 136)], source=b_req_ctrl, target=b_dra,
               color="#2f7a3e", lw=1.35, label="④ Compound Claim\n(App GPU + SwapDomain)",
               label_pos=(306, 116), fontsize=5.2, label_color="#1f5a2c", label_bold=True)

    d.add_edge([(416, 154), (416, 182)], source=b_req_ctrl, target=b_pvpvc,
               color="#2f7a3e", lw=1.25, label="Create / Bind",
               label_pos=(468, 168), fontsize=5.3, label_color="#1f5a2c", label_bold=True)

    d.add_edge([(434, 208), (522, 208)], source=b_pvpvc, target=b_csi,
               color="#c26d00", lw=1.2, dashed=True, label="On Delete",
               label_pos=(478, 197), fontsize=5.3, label_color="#9a5400", label_bold=True)

    # ==================== LAYER 3: WORKER NODE ====================
    d.add_box(16, 282, 1008, 278, title="Worker Node",
              color="slate_bg", dashed=True, lw=0.85,
              title_size=7.3, text_color="#334155", align="left", valign="top",
              pad_x=12, pad_y=6, zorder=1)

    d.add_box(26, 306, 186, 242, title="Node Agents*",
              color="purple_bg", dashed=True, lw=0.9,
              title_size=6.8, text_color="#5b3a82", align="center", valign="top",
              pad_y=6, zorder=2)

    b_scada_np = d.add_box(36, 334, 166, 54, title="SCADA Node Plugin*",
                           subtitle="DRA & CSI Node Server",
                           color="ext_purple", lw=1.55, emit_lw=True, title_size=6.2, sub_size=5.0, zorder=3)

    b_nv_dra = d.add_box(36, 434, 166, 56, title="NVIDIA DRA Ext.*",
                         subtitle="Device-Scoped MPS\n(GPU / MIG)",
                         color="ext_purple", lw=1.55, emit_lw=True, title_size=6.3, sub_size=4.9, zorder=3)

    # --- SwapDomain Boundary Box on the RIGHT ---
    b_swapdom = d.add_box(582, 306, 430, 210, title="SwapDomain",
                          color="domain_bg", dashed=True, lw=1.15, rounding=7,
                          title_size=7.0, text_color="#1f5a2c", align="right", valign="top",
                          pad_x=12, pad_y=6, zorder=2)

    # --- Pods Row ---
    b_app = d.add_box(312, 330, 178, 54, title="Tenant App Pods",
                      subtitle="SCADA Client Library",
                      color="blue", lw=1.25, stacked=True,
                      title_size=7.2, sub_size=5.3, text_x_offset=12, zorder=4)
    d.add_icon("pod", 330, 357, size=16, color="#3b6ea5", fill="#e3f0ff", zorder=6)

    b_srv = d.add_box(596, 330, 188, 54, title="SCADA Server Pod",
                      subtitle="Server + Slab Registry*",
                      color="ext_green", lw=1.7, emit_lw=True,
                      title_size=7.2, sub_size=5.4, text_x_offset=14, zorder=4)
    d.add_icon("pod", 613, 357, size=16, color="#2f6b3a", fill="#e0f2e1", zorder=6)

    # Control Path between Pods (Unix Socket)
    d.add_edge([(490, 357), (596, 357)], source=b_app, target=b_srv,
               color="#64748b", lw=1.15, dashed=True, arrow_start=True, arrow_end=True,
               label="Control\n(Unix Socket)", label_pos=(536, 338), fontsize=5.2,
               label_color="#475569", zorder=5)

    # --- Co-Location Dashed Amber Group wrapping Both GPUs ---
    b_coloc = d.add_box(300, 412, 494, 92,
                        title="Co-Location via Cross-Claim MPS*",
                        color="amber_bg", dashed=True, lw=1.1, rounding=6,
                        title_size=5.8, text_color="#92400e", align="center", valign="top",
                        pad_y=5, zorder=3)

    b_app_gpu = d.add_box(312, 436, 178, 56, title="Application GPU",
                          subtitle="Portal Cache",
                          color="green", lw=1.3, rounding=6,
                          title_size=7.1, sub_size=5.6, text_x_offset=14, zorder=4)
    d.add_icon("gpu", 336, 464, size=18, color="#2f6b3a", fill="#c8e6c9", zorder=6)

    b_srv_gpu = d.add_box(596, 436, 188, 56, title="Server GPU",
                          subtitle="Worker Kernels",
                          color="green", lw=1.3, rounding=6,
                          title_size=7.3, sub_size=5.6, text_x_offset=14, zorder=4)
    d.add_icon("gpu", 621, 464, size=18, color="#2f6b3a", fill="#c8e6c9", zorder=6)

    # Double-Cylinder NVMe SSD Pool (inside SwapDomain)
    d.add_box(886, 422, 116, 62, title="", color="orange", lw=0.95,
              icon="cylinder_box", zorder=3)
    b_ssd = d.add_box(876, 430, 116, 62, title="NVMe SSDs",
                      subtitle="unvme Pool",
                      color="orange", lw=1.35, title_size=7.0, sub_size=5.3,
                      icon="cylinder_box", zorder=4)

    # ==================== CONTROL-PLANE -> WORKER NODE ARROWS (ZERO CROSSINGS) ====================
    d.add_edge([(166, 154), (166, 306)], source=b_dra, target=b_scada_np,
               color="#6b46c1", lw=1.3, label="⑤ NodePrepare",
               label_pos=(218, 264), fontsize=5.8, label_color="#5b3a82", label_bold=True)

    # Branched Named Slab RO/RW Grant covering both Tenant App Pods and SCADA Server Pod
    d.add_edge([(365, 234), (365, 326)], source=b_pvpvc, target=b_app,
               color="#2b6cb0", lw=1.25, dashed=True)

    d.add_edge([(365, 269), (610, 269), (610, 330)],
               source=None, target=b_srv,
               color="#2b6cb0", lw=1.25, dashed=True, start_dot=True,
               label="Named Slab RO/RW Grant",
               label_pos=(488, 258), fontsize=5.5, label_color="#1e3a5f", label_bold=True)

    d.add_edge([(656, 234), (656, 330)], source=b_csi, target=b_srv,
               color="#c26d00", lw=1.2, dashed=True, label="Reclaim Slab",
               label_pos=(704, 264), fontsize=5.4, label_color="#9a5400", label_bold=True)

    d.add_edge([(890, 154), (890, 269), (756, 269), (756, 330)],
               source=b_sd_ctrl, target=b_srv, color="#2f7a3e", lw=1.3,
               label="③ Provision Domain", label_pos=(824, 258), fontsize=5.6,
               label_color="#1f5a2c", label_bold=True)

    # ==================== STEP ⑥: NODE AGENTS -> WORKER PODS (CDI) & GPU (MPS) ====================
    d.add_edge([(202, 346), (307, 346)], source=b_scada_np, target=b_app,
               color="#6b46c1", lw=1.25, dashed=True, label="⑥ CDI (SCADA)",
               label_pos=(257, 335), fontsize=5.1, label_color="#5b3a82", label_bold=True)

    d.add_edge([(202, 444), (232, 444), (232, 372), (307, 372)],
               source=b_nv_dra, target=b_app,
               color="#6b46c1", lw=1.2, dashed=True, label="⑥ CDI\n(GPU/MIG)",
               label_pos=(269, 394), fontsize=5.0, label_color="#5b3a82", label_bold=True)

    d.add_edge([(202, 474), (300, 474)], source=b_nv_dra, target=b_coloc,
               color="#6b46c1", lw=1.25, dashed=True, label="⑥ MPS\nDaemon",
               label_pos=(256, 456), fontsize=5.1, label_color="#5b3a82", label_bold=True)

    # Server Pod -> NVMe SSDs (unvme setup)
    d.add_edge([(784, 357), (940, 357), (940, 422)], source=b_srv, target=b_ssd,
               color="#9a5400", lw=1.1, dashed=True, label="unvme",
               label_pos=(884, 345), fontsize=5.7, label_color="#9a5400")

    # ==================== BOLD RED GPU-INITIATED DATA PATH ====================
    d.add_edge([(378, 384), (378, 436)], source=b_app, target=b_app_gpu,
               color="#b91c1c", lw=2.4, arrow_start=True, arrow_end=True, zorder=7)
    d.add_edge([(712, 384), (712, 436)], source=b_srv, target=b_srv_gpu,
               color="#b91c1c", lw=2.4, arrow_start=True, arrow_end=True, zorder=7)

    d.add_edge([(490, 464), (596, 464)], source=b_app_gpu, target=b_srv_gpu,
               color="#b91c1c", lw=2.5, arrow_start=True, arrow_end=True,
               label="CUDA IPC", label_pos=(543, 450), fontsize=6.0,
               label_color="#b91c1c", label_bold=True, zorder=7)

    d.add_edge([(784, 464), (876, 464)], source=b_srv_gpu, target=b_ssd,
               color="#b91c1c", lw=2.4, arrow_start=False, arrow_end=True,
               label="NVMe Cmds", label_pos=(832, 450), fontsize=5.4,
               label_color="#b91c1c", label_bold=True, zorder=7)

    d.add_edge([(402, 492), (402, 536), (934, 536), (934, 492)],
               source=b_app_gpu, target=b_ssd,
               color="#b91c1c", lw=2.6, arrow_start=True, arrow_end=True,
               label="PCIe DMA (Direct Page Transfer)", label_pos=(668, 524), fontsize=6.0,
               label_color="#b91c1c", label_bold=True, zorder=7)

    d.render("fig1_architecture", fig_width_in=7.1)


def build_fig2_reconcile_flow():
    """
    Clean top-to-bottom ScadaRequest reconciliation flowchart:
    - Terminal outcomes cleanly aligned at the BOTTOM: ONLY [Submit Compound DRA Claim] and [Reject / Wait]
    - Reopen Named Slab authorization failure routes cleanly to [Reject / Wait]
    - Plain-English decision labels (no Wait & Requeue box in the middle)
    """
    d = DrawioDiagram("ScadaRequest-Reconciliation-Flow", 520, 400)

    # Top Start
    b_start = d.add_box(160, 8, 200, 30, title="ScadaRequest Arrives", color="blue", title_size=6.4)

    # Decision 1: Reopen existing Named Slab?
    d1 = d.add_box(165, 56, 190, 50, title="Reopen existing\nNamed Slab?", color="yellow",
                   title_size=5.7, icon="diamond")

    # Left branch of D1 (Yes): Authorized namespace?
    d_auth = d.add_box(14, 126, 168, 48, title="Namespace owns\nPVC & domain?", color="yellow",
                       title_size=5.4, icon="diamond")
    b_pin = d.add_box(18, 212, 160, 34, title="Pin to Slab's Domain", color="orange", title_size=5.7)

    # Right branch of D1 (No): Ready matching domain?
    d2 = d.add_box(238, 124, 212, 52, title="Ready domain matches\nmode, GPU & space?", color="yellow",
                   title_size=5.4, icon="diamond")

    # Below D2 (No): On-demand creation allowed?
    d3 = d.add_box(246, 204, 196, 52, title="On-demand domain\ncreation allowed?", color="yellow",
                   title_size=5.5, icon="diamond")

    # Below D3 (Yes): Provision / wait for new SwapDomain -> leads straight to Submit Claim!
    b_prov = d.add_box(244, 280, 200, 36, title="Provision SwapDomain",
                       subtitle="(or wait if already starting)", color="blue", title_size=5.7, sub_size=4.8)

    # BOTTOM TERMINAL ROW: ONLY TWO CLEAN OUTCOMES!
    b_rej = d.add_box(28, 348, 150, 36, title="Reject / Wait", color="red", title_size=6.2)
    b_sub = d.add_box(244, 348, 200, 36, title="Submit Compound\nDRA Claim", color="green", title_size=6.1)

    # Edges
    d.add_edge([(260, 38), (260, 56)], source=b_start, target=d1, color="#444444", lw=1.15)
    # D1 -> Yes (left to Auth)
    d.add_edge([(165, 81), (98, 81), (98, 126)], source=d1, target=d_auth, color="#d79b00", lw=1.15,
               label="Yes", label_pos=(132, 72), fontsize=5.3)
    # D1 -> No (right to Ready domain check)
    d.add_edge([(355, 81), (370, 81), (370, 112), (344, 112), (344, 124)], source=d1, target=d2, color="#444444", lw=1.15,
               label="No", label_pos=(384, 96), fontsize=5.3)

    # Auth -> Yes (down to Pin -> down/right to Submit)
    d.add_edge([(98, 174), (98, 212)], source=d_auth, target=b_pin, color="#2f855a", lw=1.15,
               label="Yes", label_pos=(112, 192), fontsize=5.3)
    d.add_edge([(98, 246), (98, 326), (300, 326), (300, 348)], source=b_pin, target=b_sub, color="#2f855a", lw=1.2)

    # Auth -> No (left outer channel straight down to Reject!)
    d.add_edge([(14, 150), (6, 150), (6, 366), (28, 366)], source=d_auth, target=b_rej, color="#b85450", lw=1.15,
               label="No", label_pos=(16, 290), fontsize=5.3)

    # D2 -> Yes (right outer channel straight down to Submit!)
    d.add_edge([(450, 150), (492, 150), (492, 366), (444, 366)], source=d2, target=b_sub, color="#2f855a", lw=1.2,
               label="Yes (Reuse)", label_pos=(476, 138), fontsize=5.2)

    # D2 -> No (down to D3)
    d.add_edge([(344, 176), (344, 204)], source=d2, target=d3, color="#444444", lw=1.15,
               label="No", label_pos=(332, 189), fontsize=5.3)

    # D3 -> Yes (down to Provision -> straight down to Submit!)
    d.add_edge([(344, 256), (344, 280)], source=d3, target=b_prov, color="#2b6cb0", lw=1.15,
               label="Yes", label_pos=(358, 267), fontsize=5.3)
    d.add_edge([(344, 316), (344, 348)], source=b_prov, target=b_sub, color="#2b6cb0", lw=1.2)

    # D3 -> No (left/down to Reject!)
    d.add_edge([(246, 230), (206, 230), (206, 366), (178, 366)], source=d3, target=b_rej, color="#b85450", lw=1.15,
               label="No", label_pos=(226, 220), fontsize=5.3)

    d.render("fig2_reconcile_flow", fig_width_in=3.45)


def build_fig3_named_slabs():
    d = DrawioDiagram("Named-Slabs-and-Accounting", 1040, 344)

    d.add_box(12, 6, 1016, 186,
              title="(a) Named Slab Lifecycle",
              color="slate_bg", dashed=True, lw=0.85,
              title_size=7.4, text_color="#1e293b", align="left", valign="top",
              pad_x=12, pad_y=6, zorder=1)

    col_xs = [25, 277, 529, 781]
    col_w = 234
    col_cxs = [x + col_w / 2.0 for x in col_xs]

    x1, cx1 = col_xs[0], col_cxs[0]
    p1 = d.add_box(x1, 28, col_w, 154, title="", color="card_bg", lw=1.0, rounding=6, zorder=2)
    d.add_box(x1, 28, col_w, 23, title="1. Writer Creates", color="stage_hdr",
              lw=1.0, rounding=5, title_size=7.0, text_color="#1e293b", zorder=3)
    b1_a = d.add_box(x1 + 16, 60, col_w - 32, 36, title="Pod A (Writer)",
                     subtitle="20G Temp",
                     color="blue", lw=1.05, rounding=4, title_size=6.7, sub_size=5.4,
                     text_x_offset=9, zorder=4)
    d.add_icon("pod", x1 + 32, 78, size=14, color="#3b6ea5", fill="#e3f0ff", zorder=6)
    b1_s = d.add_box(x1 + 30, 128, col_w - 60, 44, title="Named Slab (30G)",
                     color="orange", lw=1.15, title_size=6.4, icon="cylinder_box", zorder=4)
    d.add_edge([(cx1, 96), (cx1, 128)], source=b1_a, target=b1_s,
               color="#2b6cb0", lw=1.2, label="Create & Sync",
               label_pos=(cx1, 112), fontsize=5.5, label_color="#1e3a5f", zorder=5,
               split_at_label=True, label_half_w=28, label_half_h=5.5)

    x2, cx2 = col_xs[1], col_cxs[1]
    p2 = d.add_box(x2, 28, col_w, 154, title="", color="card_bg", lw=1.0, rounding=6, zorder=2)
    d.add_box(x2, 28, col_w, 23, title="2. Writer Exits", color="stage_hdr",
              lw=1.0, rounding=5, title_size=7.0, text_color="#1e293b", zorder=3)
    d.add_box(x2 + 16, 60, col_w - 32, 36, title="Pod A Exited",
              subtitle="20G Temp Freed",
              color="gray", dashed=True, lw=1.0, rounding=4,
              title_size=6.6, sub_size=5.4, text_color="#475569",
              text_x_offset=9, zorder=4)
    d.add_icon("pod", x2 + 32, 78, size=14, color="#64748b", fill="#f1f5f9", zorder=6)
    d.add_box(x2 + 30, 128, col_w - 60, 44, title="Named Slab (30G)",
              color="orange", lw=1.15, title_size=6.4, icon="cylinder_box", zorder=4)

    x3, cx3 = col_xs[2], col_cxs[2]
    p3 = d.add_box(x3, 28, col_w, 154, title="", color="card_bg", lw=1.0, rounding=6, zorder=2)
    d.add_box(x3, 28, col_w, 23, title="3. Concurrent Readers", color="stage_hdr",
              lw=1.0, rounding=5, title_size=7.0, text_color="#1e293b", zorder=3)
    b3_b = d.add_box(x3 + 10, 60, 102, 36, title="Pod B", subtitle="20G Temp",
                     color="green", lw=1.05, rounding=4, title_size=6.5, sub_size=5.3,
                     text_x_offset=8, zorder=4)
    d.add_icon("pod", x3 + 23, 78, size=13, color="#2f7a3e", fill="#e0f2e1", zorder=6)
    b3_c = d.add_box(x3 + 122, 60, 102, 36, title="Pod C", subtitle="15G Temp",
                     color="p5", lw=1.05, rounding=4, title_size=6.5, sub_size=5.3,
                     text_color="#831843", sub_color="#9d174d", text_x_offset=8, zorder=4)
    d.add_icon("pod", x3 + 135, 78, size=13, color="#be185d", fill="#fdf2f8", zorder=6)
    b3_s = d.add_box(x3 + 30, 128, col_w - 60, 44, title="Named Slab (30G)",
                     color="orange", lw=1.2, title_size=6.4, icon="cylinder_box", zorder=4)
    d.add_edge([(x3 + 61, 96), (x3 + 61, 128)],
               source=b3_b, target=b3_s, color="#2f7a3e", lw=1.2, zorder=5)
    d.add_edge([(x3 + 173, 96), (x3 + 173, 128)],
               source=b3_c, target=b3_s, color="#be185d", lw=1.2, zorder=5)
    d.add_box(x3 + 68, 103, 98, 16, title="RO via PVC", color="card_bg",
              rounded=False, borderless=True, title_size=5.6, title_bold=True,
              text_color="#9a5400", zorder=6)

    x4, cx4 = col_xs[3], col_cxs[3]
    p4 = d.add_box(x4, 28, col_w, 154, title="", color="card_bg", lw=1.0, rounding=6, zorder=2)
    d.add_box(x4, 28, col_w, 23, title="4. Named Slab Deleted", color="stage_hdr",
              lw=1.0, rounding=5, title_size=7.0, text_color="#1e293b", zorder=3)
    b4_c = d.add_box(x4 + 16, 60, col_w - 32, 36, title="Delete PVC",
                     subtitle="CSI DeleteVolume",
                     color="purple", lw=1.05, rounding=4, title_size=6.7, sub_size=5.4, zorder=4)
    b4_r = d.add_box(x4 + 30, 128, col_w - 60, 44, title="Named Slab (Freed)",
                     color="white", dashed=True, lw=1.1, title_size=6.2,
                     text_color="#475569", icon="cylinder_box", zorder=4)
    d.add_edge([(cx4, 96), (cx4, 128)], source=b4_c, target=b4_r,
               color="#6b46c1", lw=1.2, label="Free",
               label_pos=(cx4, 112), fontsize=5.5, label_color="#4a2c6b", zorder=5,
               split_at_label=True, label_half_w=14, label_half_h=5.5)

    d.add_edge([(x1 + col_w, 105), (x2, 105)], source=p1, target=p2, color="#64748b", lw=1.5, zorder=6)
    d.add_edge([(x2 + col_w, 105), (x3, 105)], source=p2, target=p3, color="#64748b", lw=1.5, zorder=6)
    d.add_edge([(x3 + col_w, 105), (x4, 105)], source=p3, target=p4, color="#64748b", lw=1.5, zorder=6)

    for cx in col_cxs:
        d.add_edge([(cx, 182), (cx, 214)], color="#94a3b8", lw=1.1, dashed=True,
                   arrow_end=True, zorder=5)

    d.add_box(12, 214, 1016, 124,
              title="(b) SwapDomain Capacity Accounting (100 GiB Usable)",
              color="slate_bg", dashed=True, lw=0.85,
              title_size=7.4, text_color="#1e293b", align="left", valign="top",
              pad_x=12, pad_y=6, zorder=1)

    bar_y = 242
    bar_h = 46
    bar_xs = [cx - 110 for cx in col_cxs]

    def draw_dra_bracket(bx1, bx2, by, lbl, col="#334155"):
        d.add_edge([(bx1 + 2, by), (bx1 + 2, by + 6), (bx2 - 2, by + 6), (bx2 - 2, by)],
                   color=col, lw=1.05, arrow_end=False, zorder=5)
        d.add_box(bx1 - 36, by + 10, (bx2 - bx1) + 72, 18, title=lbl,
                  color="slate_bg", rounded=False, borderless=True, title_size=6.0, title_bold=True,
                  text_color=col, zorder=5)

    bx = bar_xs[0]
    d.add_box(bx,       bar_y, 66,  bar_h, title="Named\nSlab\n30G", color="orange",
              rounded=False, lw=1.05, title_size=5.5, text_color="#7c3f00", zorder=4)
    d.add_box(bx + 66,  bar_y, 44,  bar_h, title="A\n20G", color="blue",
              rounded=False, lw=1.05, title_size=5.9, text_color="#1e3a5f", zorder=4)
    d.add_box(bx + 110, bar_y, 110, bar_h, title="Free\n50G", color="white",
              rounded=False, lw=1.05, title_size=6.1, text_color="#475569", zorder=4)
    draw_dra_bracket(bx + 66, bx + 220, bar_y + bar_h + 6, "DRA Pool: 70G")

    bx = bar_xs[1]
    d.add_box(bx,      bar_y, 66,  bar_h, title="Named\nSlab\n30G", color="orange",
              rounded=False, lw=1.05, title_size=5.5, text_color="#7c3f00", zorder=4)
    d.add_box(bx + 66, bar_y, 154, bar_h, title="Free\n70G", color="white",
              rounded=False, lw=1.05, title_size=6.1, text_color="#475569", zorder=4)
    draw_dra_bracket(bx + 66, bx + 220, bar_y + bar_h + 6, "DRA Pool: 70G")

    bx = bar_xs[2]
    d.add_box(bx,       bar_y, 66, bar_h, title="Named\nSlab\n30G", color="orange",
              rounded=False, lw=1.05, title_size=5.5, text_color="#7c3f00", zorder=4)
    d.add_box(bx + 66,  bar_y, 44, bar_h, title="B\n20G", color="green",
              rounded=False, lw=1.05, title_size=5.9, text_color="#1b4d27", zorder=4)
    d.add_box(bx + 110, bar_y, 33, bar_h, title="C\n15G", color="p5",
              rounded=False, lw=1.05, title_size=5.8, text_color="#831843", zorder=4)
    d.add_box(bx + 143, bar_y, 77, bar_h, title="Free\n35G", color="white",
              rounded=False, lw=1.05, title_size=6.0, text_color="#475569", zorder=4)
    draw_dra_bracket(bx + 66, bx + 220, bar_y + bar_h + 6, "DRA Pool: 70G (35G Used)")

    bx = bar_xs[3]
    d.add_box(bx, bar_y, 220, bar_h, title="Free: 100 GiB", color="white",
              rounded=False, lw=1.05, title_size=6.6, text_color="#334155", zorder=4)
    draw_dra_bracket(bx, bx + 220, bar_y + bar_h + 6, "DRA Pool: 100G")

    d.render("fig3_named_slabs", fig_width_in=7.1)


def build_fig4_e2_topology():
    """
    2x2 visual story of multi-GPU DRA scheduling:
      (a) Virtual Topology & Link Budgets (all GPU/SSD/Bridge/Uplink/Socket BWs labeled symmetrically)
      (b) Independent Allocation (all 8 GPUs & 16 Domains used; cross-socket paths route through Bridges -> Sockets)
      (c) Compat-Only DRA (all 8 pairs legal but cross NUMA bridges through Sockets, 4 non-overlapping lanes)
      (d) Ours: Topology-Aware DRA (all 8 pairs local within their NUMA PCIe bridges; Socket uplinks idle)
    """
    d = DrawioDiagram("Full-Topology-ABCD", 1080, 848)

    pair_stroke = [
        "#1d4ed8",  # p0 Blue
        "#0f766e",  # p1 Teal
        "#c2410c",  # p2 Orange
        "#b91c1c",  # p3 Red
        "#6d28d9",  # p4 Purple
        "#be185d",  # p5 Pink
        "#15803d",  # p6 Green
        "#a16207",  # p7 Amber
    ]

    dom_color_invalid = [
        "p4", "p4", "p5", "p5",  # D0-D3 (Sock0 Top) -> G4, G5 (Sock1 Top)
        "p6", "p6", "p7", "p7",  # D4-D7 (Sock0 Bot) -> G6, G7 (Sock1 Bot)
        "p0", "p0", "p1", "p1",  # D8-D11 (Sock1 Top) -> G0, G1 (Sock0 Top)
        "p2", "p2", "p3", "p3",  # D12-D15 (Sock1 Bot) -> G2, G3 (Sock0 Bot)
    ]
    dom_color_compat = [
        "p2", "p2", "p3", "p3",
        "p0", "p0", "p1", "p1",
        "p6", "p6", "p7", "p7",
        "p4", "p4", "p5", "p5",
    ]
    dom_color_ours = [
        "p0", "p0", "p1", "p1",
        "p2", "p2", "p3", "p3",
        "p4", "p4", "p5", "p5",
        "p6", "p6", "p7", "p7",
    ]

    def draw_panel(x0, y0, panel_title, mode):
        d.add_box(x0, y0, 524, 404, title=panel_title, color="gray", dashed=True,
                  title_size=7.4, align="center", valign="top", zorder=1)

        mid_y = y0 + 206
        top_br_y = mid_y - 72   # h=24
        bot_br_y = mid_y + 48   # h=24
        top_dev_y = y0 + 36
        bot_dev_y = y0 + 360
        dev_w, dev_h = 34, 24

        s_geom = []
        for sock in range(2):
            sx = x0 + 10 + sock * 256
            scx = sx + 124
            gx_list = [sx + 5, sx + 45]
            dx_list = [sx + 92, sx + 131, sx + 170, sx + 209]
            s_geom.append((sx, scx, gx_list, dx_list))

        for sock in range(2):
            sx, scx, gx_list, dx_list = s_geom[sock]

            sock_sub = "50 GB/s fabric" if mode == "topology" else ""
            d.add_box(scx - 62, mid_y - 17, 124, 34, title=f"Socket {sock}", subtitle=sock_sub,
                      color="white", title_size=6.6, sub_size=5.0, lw=1.2, zorder=7)

            br_sub = "96 GB/s" if mode == "topology" else ""
            d.add_box(sx + 14, top_br_y, 220, 24, title=f"NUMA {sock*2} PCIe Bridge" + (f" ({br_sub})" if br_sub else ""),
                      color="purple" if mode == "topology" else "gray", title_size=5.4, lw=0.9, zorder=7)
            d.add_box(sx + 14, bot_br_y, 220, 24, title=f"NUMA {sock*2+1} PCIe Bridge" + (f" ({br_sub})" if br_sub else ""),
                      color="purple" if mode == "topology" else "gray", title_size=5.4, lw=0.9, zorder=7)

            up_lbl = "25 GB/s" if mode == "topology" else ""
            d.add_edge([(scx, top_br_y + 24), (scx, mid_y - 17)], color="#999999", lw=1.0, dashed=True,
                       arrow_end=False, label=up_lbl, label_pos=(scx, (top_br_y + 24 + mid_y - 17) / 2),
                       fontsize=5.4, zorder=2)
            d.add_edge([(scx, mid_y + 17), (scx, bot_br_y)], color="#999999", lw=1.0, dashed=True,
                       arrow_end=False, label=up_lbl, label_pos=(scx, (mid_y + 17 + bot_br_y) / 2),
                       fontsize=5.4, zorder=2)

            top_numa = sock * 2
            bot_numa = sock * 2 + 1
            top_g_ids = [top_numa * 2, top_numa * 2 + 1]
            bot_g_ids = [bot_numa * 2, bot_numa * 2 + 1]
            top_d_ids = [top_numa * 4 + k for k in range(4)]
            bot_d_ids = [bot_numa * 4 + k for k in range(4)]

            def gpu_col(gid):
                return "green" if mode == "topology" else f"p{gid}"

            def dom_col(did):
                if mode == "topology":
                    return "orange"
                if mode == "invalid":
                    return dom_color_invalid[did]
                return dom_color_compat[did] if mode == "compat" else dom_color_ours[did]

            # Top NUMA devices
            for i, gid in enumerate(top_g_ids):
                gx = gx_list[i]
                d.add_box(gx, top_dev_y - 1, dev_w, dev_h + 2, title=f"G{gid}",
                          color=gpu_col(gid), title_size=6.6, lw=1.5, icon="chip_box", zorder=8)
                d.add_edge([(gx + dev_w/2, top_dev_y + dev_h + 2), (gx + dev_w/2, top_br_y)],
                           color="#cccccc", lw=0.85, arrow_end=False, zorder=2)

            for i, did in enumerate(top_d_ids):
                dx = dx_list[i]
                d.add_box(dx, top_dev_y - 2, dev_w, dev_h + 5, title=f"D{did}",
                          color=dom_col(did), title_size=6.0, lw=1.0, icon="cylinder_box", zorder=8)
                d.add_edge([(dx + dev_w/2, top_dev_y + dev_h + 3), (dx + dev_w/2, top_br_y)],
                           color="#cccccc", lw=0.85, arrow_end=False, zorder=2)

            # Bottom NUMA devices
            for i, gid in enumerate(bot_g_ids):
                gx = gx_list[i]
                d.add_box(gx, bot_dev_y - 1, dev_w, dev_h + 2, title=f"G{gid}",
                          color=gpu_col(gid), title_size=6.6, lw=1.5, icon="chip_box", zorder=8)
                d.add_edge([(gx + dev_w/2, bot_br_y + 24), (gx + dev_w/2, bot_dev_y - 1)],
                           color="#cccccc", lw=0.85, arrow_end=False, zorder=2)

            for i, did in enumerate(bot_d_ids):
                dx = dx_list[i]
                d.add_box(dx, bot_dev_y - 2, dev_w, dev_h + 5, title=f"D{did}",
                          color=dom_col(did), title_size=6.0, lw=1.0, icon="cylinder_box", zorder=8)
                d.add_edge([(dx + dev_w/2, bot_br_y + 24), (dx + dev_w/2, bot_dev_y - 2)],
                           color="#cccccc", lw=0.85, arrow_end=False, zorder=2)

            # (a) Show GPU & SSD port bandwidths symmetrically on ALL 4 NUMA groups!
            if mode == "topology":
                # Top NUMA port BWs
                d.add_box(gx_list[0], top_dev_y + 42, 78, 16, title="50 GB/s/GPU",
                          color="white", title_size=5.1, title_bold=False, lw=0.5, zorder=6)
                d.add_box(dx_list[1] - 4, top_dev_y + 42, 82, 16, title="12 GB/s/SSD",
                          color="white", title_size=5.1, title_bold=False, lw=0.5, zorder=6)
                # Bottom NUMA port BWs
                d.add_box(gx_list[0], bot_dev_y - 36, 78, 16, title="50 GB/s/GPU",
                          color="white", title_size=5.1, title_bold=False, lw=0.5, zorder=6)
                d.add_box(dx_list[1] - 4, bot_dev_y - 36, 82, 16, title="12 GB/s/SSD",
                          color="white", title_size=5.1, title_bold=False, lw=0.5, zorder=6)

            if mode == "ours":
                for local_idx, (gid, d_pair_idx, lane_y) in enumerate([
                    (top_g_ids[0], (0, 1), top_br_y - 16),
                    (top_g_ids[1], (2, 3), top_br_y - 32),
                ]):
                    col = pair_stroke[gid]
                    g_cx = gx_list[local_idx] + dev_w / 2
                    d0_cx = dx_list[d_pair_idx[0]] + dev_w / 2
                    d1_cx = dx_list[d_pair_idx[1]] + dev_w / 2
                    d.add_edge([(d0_cx, top_dev_y + dev_h + 2), (d0_cx, lane_y)], color=col, lw=1.45, arrow_end=False, zorder=5)
                    d.add_edge([(d1_cx, top_dev_y + dev_h + 2), (d1_cx, lane_y), (g_cx, lane_y), (g_cx, top_dev_y + dev_h + 1)],
                               color=col, lw=1.45, arrow_end=True, zorder=5)

                for local_idx, (gid, d_pair_idx, lane_y) in enumerate([
                    (bot_g_ids[0], (0, 1), bot_br_y + 24 + 16),
                    (bot_g_ids[1], (2, 3), bot_br_y + 24 + 32),
                ]):
                    col = pair_stroke[gid]
                    g_cx = gx_list[local_idx] + dev_w / 2
                    d0_cx = dx_list[d_pair_idx[0]] + dev_w / 2
                    d1_cx = dx_list[d_pair_idx[1]] + dev_w / 2
                    d.add_edge([(d0_cx, bot_dev_y - 2), (d0_cx, lane_y)], color=col, lw=1.45, arrow_end=False, zorder=5)
                    d.add_edge([(d1_cx, bot_dev_y - 2), (d1_cx, lane_y), (g_cx, lane_y), (g_cx, bot_dev_y - 1)],
                               color=col, lw=1.45, arrow_end=True, zorder=5)

            elif mode == "compat":
                # Place 4 vertical tracks strictly in open gaps between devices (never colliding with GPU/SSD centers)
                # GPU centers: sx+22, sx+62; SSD centers: sx+109, sx+148, sx+187, sx+226
                tracks = [sx + 78, sx + 94, sx + 128, sx + 168]
                # Top SSDs -> Bottom GPUs
                for target_g_slot, d_pair_idx, tr_x, top_lane, bot_lane in [
                    (0, (0, 1), tracks[2], y0 + 120, y0 + 294),
                    (1, (2, 3), tracks[3], y0 + 104, y0 + 310),
                ]:
                    gid = bot_g_ids[target_g_slot]
                    col = pair_stroke[gid]
                    g_cx = gx_list[target_g_slot] + dev_w / 2
                    d0_cx = dx_list[d_pair_idx[0]] + dev_w / 2
                    d1_cx = dx_list[d_pair_idx[1]] + dev_w / 2
                    # Clean T-junction into tr_x without backtracking over horizontal segment
                    if tr_x < d0_cx:
                        d.add_edge([(d1_cx, top_dev_y + dev_h + 2), (d1_cx, top_lane), (d0_cx, top_lane)],
                                   color=col, lw=1.45, arrow_end=False, zorder=4)
                        d.add_edge([
                            (d0_cx, top_dev_y + dev_h + 2), (d0_cx, top_lane),
                            (tr_x, top_lane), (tr_x, bot_lane),
                            (g_cx, bot_lane), (g_cx, bot_dev_y - 1)
                        ], color=col, lw=1.45, arrow_end=True, zorder=4)
                    else:
                        d.add_edge([(d0_cx, top_dev_y + dev_h + 2), (d0_cx, top_lane), (tr_x, top_lane)],
                                   color=col, lw=1.45, arrow_end=False, zorder=4)
                        d.add_edge([
                            (d1_cx, top_dev_y + dev_h + 2), (d1_cx, top_lane),
                            (tr_x, top_lane), (tr_x, bot_lane),
                            (g_cx, bot_lane), (g_cx, bot_dev_y - 1)
                        ], color=col, lw=1.45, arrow_end=True, zorder=4)

                # Bottom SSDs -> Top GPUs
                for target_g_slot, d_pair_idx, tr_x, bot_lane, top_lane in [
                    (0, (0, 1), tracks[0], y0 + 326, y0 + 88),
                    (1, (2, 3), tracks[1], y0 + 342, y0 + 74),
                ]:
                    gid = top_g_ids[target_g_slot]
                    col = pair_stroke[gid]
                    g_cx = gx_list[target_g_slot] + dev_w / 2
                    d0_cx = dx_list[d_pair_idx[0]] + dev_w / 2
                    d1_cx = dx_list[d_pair_idx[1]] + dev_w / 2
                    d.add_edge([(d1_cx, bot_dev_y - 2), (d1_cx, bot_lane), (d0_cx, bot_lane)],
                               color=col, lw=1.45, arrow_end=False, zorder=4)
                    d.add_edge([
                        (d0_cx, bot_dev_y - 2), (d0_cx, bot_lane),
                        (tr_x, bot_lane), (tr_x, top_lane),
                        (g_cx, top_lane), (g_cx, top_dev_y + dev_h + 1)
                    ], color=col, lw=1.45, arrow_end=True, zorder=4)

        # Panel-wide cross-socket layer for (a) and (b)
        if mode == "topology":
            cx_mid = x0 + 262
            d.add_edge([(s_geom[0][1] + 62, mid_y), (s_geom[1][1] - 62, mid_y)],
                       color="#b91c1c", lw=1.2, dashed=True, arrow_end=False, zorder=5)
            d.add_box(cx_mid - 42, mid_y - 11, 84, 22, title="✗ 0 GB/s",
                      color="red", title_size=5.9, lw=0.9, zorder=8)

        elif mode == "invalid":
            # ALL 8 GPUs & 16 Domains routed physically: SSD -> NUMA Bridge -> Socket -> Cross-Socket -> Socket -> NUMA Bridge -> GPU!
            sx0, scx0, gx0, dx0 = s_geom[0]
            sx1, scx1, gx1, dx1 = s_geom[1]
            cx_mid = x0 + 262

            # 4 vertical tracks per socket strictly in open gaps between devices
            tr0 = [sx0 + 78, sx0 + 94, sx0 + 128, sx0 + 168]
            tr1 = [sx1 + 78, sx1 + 94, sx1 + 128, sx1 + 168]

            # Helper to draw one top-half cross-socket pair routed through BOTH NUMA bridges & Sockets
            def route_top_cross(src_dx, d_pair, src_tr, dst_gx, dst_tr, gid, src_lane, dst_lane, cross_y):
                col = pair_stroke[gid]
                d0_x = src_dx[d_pair[0]] + dev_w / 2
                d1_x = src_dx[d_pair[1]] + dev_w / 2
                g_x = dst_gx + dev_w / 2
                d.add_edge([(d0_x, top_dev_y + dev_h + 2), (d0_x, src_lane), (d1_x, src_lane)],
                           color=col, lw=1.35, dashed=True, arrow_end=False, zorder=4)
                d.add_edge([
                    (d1_x, top_dev_y + dev_h + 2), (d1_x, src_lane),
                    (src_tr, src_lane), (src_tr, cross_y),
                    (dst_tr, cross_y), (dst_tr, dst_lane),
                    (g_x, dst_lane), (g_x, top_dev_y + dev_h + 1)
                ], color=col, lw=1.35, dashed=True, arrow_end=True, zorder=4)

            # Helper to draw one bottom-half cross-socket pair routed through BOTH NUMA bridges & Sockets
            def route_bot_cross(src_dx, d_pair, src_tr, dst_gx, dst_tr, gid, src_lane, dst_lane, cross_y):
                col = pair_stroke[gid]
                d0_x = src_dx[d_pair[0]] + dev_w / 2
                d1_x = src_dx[d_pair[1]] + dev_w / 2
                g_x = dst_gx + dev_w / 2
                d.add_edge([(d0_x, bot_dev_y - 2), (d0_x, src_lane), (d1_x, src_lane)],
                           color=col, lw=1.35, dashed=True, arrow_end=False, zorder=4)
                d.add_edge([
                    (d1_x, bot_dev_y - 2), (d1_x, src_lane),
                    (src_tr, src_lane), (src_tr, cross_y),
                    (dst_tr, cross_y), (dst_tr, dst_lane),
                    (g_x, dst_lane), (g_x, bot_dev_y - 1)
                ], color=col, lw=1.35, dashed=True, arrow_end=True, zorder=4)

            # Top 4 cross-socket pairs (cross_y in upper Socket band: mid_y-14 .. mid_y-2)
            # D8,D9 (Sock1) -> G0 (Sock0, p0); D10,D11 (Sock1) -> G1 (Sock0, p1)
            route_top_cross(dx1, (0, 1), tr1[2], gx0[0], tr0[0], 0, y0 + 120, y0 + 98, mid_y - 14)
            route_top_cross(dx1, (2, 3), tr1[3], gx0[1], tr0[1], 1, y0 + 104, y0 + 82, mid_y - 6)
            # D0,D1 (Sock0) -> G4 (Sock1, p4); D2,D3 (Sock0) -> G5 (Sock1, p5)
            route_top_cross(dx0, (0, 1), tr0[2], gx1[0], tr1[0], 4, y0 + 120, y0 + 98, mid_y - 26)
            route_top_cross(dx0, (2, 3), tr0[3], gx1[1], tr1[1], 5, y0 + 104, y0 + 82, mid_y - 20)

            # Bottom 4 cross-socket pairs (cross_y in lower Socket band: mid_y+6 .. mid_y+26)
            # D12,D13 (Sock1) -> G2 (Sock0, p2); D14,D15 (Sock1) -> G3 (Sock0, p3)
            route_bot_cross(dx1, (0, 1), tr1[2], gx0[0], tr0[0], 2, y0 + 294, y0 + 324, mid_y + 14)
            route_bot_cross(dx1, (2, 3), tr1[3], gx0[1], tr0[1], 3, y0 + 310, y0 + 340, mid_y + 6)
            # D4,D5 (Sock0) -> G6 (Sock1, p6); D6,D7 (Sock0) -> G7 (Sock1, p7)
            route_bot_cross(dx0, (0, 1), tr0[2], gx1[0], tr1[0], 6, y0 + 294, y0 + 324, mid_y + 26)
            route_bot_cross(dx0, (2, 3), tr0[3], gx1[1], tr1[1], 7, y0 + 310, y0 + 340, mid_y + 20)

            # Red cross-socket blocked badge right in the middle between Socket 0 and Socket 1
            d.add_box(cx_mid - 50, mid_y - 12, 100, 24, title="✗ Blocked",
                      color="red", title_size=6.2, lw=1.0, zorder=9)

    draw_panel(8,   8,   "(a) Multi-GPU Topology & Link Budgets", "topology")
    draw_panel(548, 8,   "(b) Independent Allocation (Invalid Cross-Socket)", "invalid")
    draw_panel(8,   420, "(c) Compat-Only DRA (Cross-NUMA)", "compat")
    draw_panel(548, 420, "(d) Ours: Topology-Aware DRA (Local)", "ours")

    d.add_box(8, 828, 1064, 16,
              title="Chips = GPUs (G0–G7); Cylinders = SwapDomains/SSDs (D0–D15).   Matching color & arrows = GPU–SwapDomain data paths.",
              color="white", title_size=6.0, title_bold=False, lw=0.0, rounded=False, zorder=2)

    d.render("fig4_e2_topology", fig_width_in=7.1)


if __name__ == "__main__":
    build_fig1_architecture()
    build_fig2_reconcile_flow()
    build_fig3_named_slabs()
    build_fig4_e2_topology()
    print("All 4 Draw.io diagrams and vector PDFs regenerated.")
