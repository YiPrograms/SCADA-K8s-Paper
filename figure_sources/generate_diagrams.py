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
                icon=None, text_x_offset=0.0):
        bid = self.next_id()
        self.boxes.append(dict(
            id=bid, x=x, y=y, w=w, h=h, title=title, subtitle=subtitle,
            color=color, dashed=dashed, title_size=title_size, sub_size=sub_size,
            title_bold=title_bold, rounded=rounded, align=align, valign=valign,
            lw=lw, zorder=zorder, icon=icon, text_x_offset=text_x_offset
        ))
        return bid

    def add_icon(self, kind, cx, cy, size=18, color=None, fill=None, zorder=6):
        self.icons.append(dict(kind=kind, cx=cx, cy=cy, size=size, color=color, fill=fill, zorder=zorder))

    def add_edge(self, points, source=None, target=None, color="#333333", dashed=False,
                 label="", label_pos=None, lw=1.15, arrow_end=True, arrow_start=False,
                 fontsize=6.4, zorder=5):
        eid = self.next_id()
        self.edges.append(dict(
            id=eid, points=points, source=source, target=target, color=color, dashed=dashed,
            label=label, label_pos=label_pos, lw=lw, arrow_end=arrow_end,
            arrow_start=arrow_start, fontsize=fontsize, zorder=zorder
        ))
        return eid

    def _format_drawio_html(self, b):
        t_px = int(round(b["title_size"] * 1.45))
        s_px = int(round(b["sub_size"] * 1.45))
        parts = []
        if b["title"]:
            t_esc = html.escape(b["title"]).replace("\n", "<br>")
            if b["title_bold"]:
                parts.append(f'<b style="font-size:{t_px}px">{t_esc}</b>')
            else:
                parts.append(f'<span style="font-size:{t_px}px">{t_esc}</span>')
        if b["subtitle"]:
            s_esc = html.escape(b["subtitle"]).replace("\n", "<br>")
            parts.append(f'<font style="font-size:{s_px}px;color:#333333">{s_esc}</font>')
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
            style_parts = [
                f"rounded={'1' if b['rounded'] else '0'}",
                "whiteSpace=wrap", "html=1",
                f"fillColor={fill}", f"strokeColor={stroke}",
                "fontFamily=Helvetica",
                f"align={b['align']}",
                f"verticalAlign={b['valign']}",
            ]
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
                                facecolor=fill, edgecolor=stroke, lw=b["lw"], zorder=b["zorder"])
                rect_b = Rectangle((b["x"], body_y), b["w"], body_h,
                                   facecolor=fill, edgecolor="none", zorder=b["zorder"] + 0.05)
                ax.add_patch(bot_e)
                ax.add_patch(rect_b)
                ax.plot([b["x"], b["x"]], [body_y, body_y + body_h], color=stroke, lw=b["lw"], zorder=b["zorder"] + 0.1)
                ax.plot([b["x"] + b["w"], b["x"] + b["w"]], [body_y, body_y + body_h], color=stroke, lw=b["lw"], zorder=b["zorder"] + 0.1)
                top_e = Ellipse((cx_b, body_y), b["w"], ry * 2,
                                facecolor="#ffffff", edgecolor=stroke, lw=b["lw"], zorder=b["zorder"] + 0.15)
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
                patch = FancyBboxPatch(
                    (b["x"], b["y"]), b["w"], b["h"],
                    boxstyle="round,pad=0,rounding_size=6",
                    facecolor=fill, edgecolor=stroke, linewidth=b["lw"],
                    linestyle=ls, zorder=b["zorder"]
                )
                ax.add_patch(patch)
            else:
                patch = patches.Rectangle(
                    (b["x"], b["y"]), b["w"], b["h"],
                    facecolor=fill, edgecolor=stroke, linewidth=b["lw"],
                    linestyle=ls, zorder=b["zorder"]
                )
                ax.add_patch(patch)

            if b["align"] == "left":
                tx = b["x"] + 10 + b["text_x_offset"]
                ha = "left"
            elif b["align"] == "right":
                tx = b["x"] + b["w"] - 10 + b["text_x_offset"]
                ha = "right"
            else:
                tx = b["x"] + b["w"] / 2.0 + b["text_x_offset"]
                ha = "center"

            has_t = bool(b["title"])
            has_s = bool(b["subtitle"])

            if has_t and not has_s:
                if b.get("icon") == "cylinder_box":
                    ty, va = b["y"] + b["h"] * 0.65, "center"
                elif b["valign"] == "top":
                    ty, va = b["y"] + 8, "top"
                elif b["valign"] == "bottom":
                    ty, va = b["y"] + b["h"] - 7, "bottom"
                else:
                    ty, va = b["y"] + b["h"] / 2.0, "center"
                ax.text(
                    tx, ty, b["title"], ha=ha, va=va,
                    fontsize=b["title_size"],
                    fontweight="bold" if b["title_bold"] else "normal",
                    fontfamily="DejaVu Sans", color="#1a1a1a",
                    zorder=b["zorder"] + 0.5, linespacing=1.18
                )
            elif has_t and has_s:
                t_lines = b["title"].count("\n") + 1
                s_lines = b["subtitle"].count("\n") + 1
                t_h = t_lines * b["title_size"] * 1.18 * pt_to_data
                s_h = s_lines * b["sub_size"] * 1.20 * pt_to_data
                gap = max(2.6, b["sub_size"] * 0.40 * pt_to_data)
                total_h = t_h + gap + s_h
                if b["valign"] == "top":
                    top_y = b["y"] + 8
                else:
                    top_y = b["y"] + (b["h"] - total_h) / 2.0
                t_cy = top_y + t_h / 2.0
                s_cy = top_y + t_h + gap + s_h / 2.0
                ax.text(
                    tx, t_cy, b["title"], ha=ha, va="center",
                    fontsize=b["title_size"],
                    fontweight="bold" if b["title_bold"] else "normal",
                    fontfamily="DejaVu Sans", color="#111111",
                    zorder=b["zorder"] + 0.5, linespacing=1.15
                )
                ax.text(
                    tx, s_cy, b["subtitle"], ha=ha, va="center",
                    fontsize=b["sub_size"], fontweight="normal",
                    fontfamily="DejaVu Sans", color="#333333",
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

        for e in self.edges:
            pts = e["points"]
            ls = "--" if e["dashed"] else "-"
            if len(pts) > 2:
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                # Draw the full path continuously (with solid_capstyle='round' or 'projecting' so corners never gap)
                ax.plot(xs, ys, color=e["color"], linewidth=e["lw"], linestyle=ls,
                        solid_joinstyle="miter", zorder=e["zorder"])
                seg_start, seg_end = pts[-2], pts[-1]
            else:
                seg_start, seg_end = pts[0], pts[1]

            if e["arrow_end"] and e["arrow_start"]:
                arrowstyle = "<|-|>"
            elif e["arrow_end"]:
                arrowstyle = "-|>"
            elif e["arrow_start"]:
                arrowstyle = "<|-"
            else:
                arrowstyle = "-"

            if arrowstyle == "-":
                if len(pts) == 2:
                    ax.plot([seg_start[0], seg_end[0]], [seg_start[1], seg_end[1]],
                            color=e["color"], linewidth=e["lw"], linestyle=ls, zorder=e["zorder"])
            else:
                if len(pts) > 2:
                    # Only draw the arrowhead on the final segment (full dashed/solid line already drawn above)
                    dx_a = seg_end[0] - seg_start[0]
                    dy_a = seg_end[1] - seg_start[1]
                    L_a = max((dx_a**2 + dy_a**2)**0.5, 1e-6)
                    head_start = (seg_end[0] - dx_a / L_a * min(6.0, L_a),
                                  seg_end[1] - dy_a / L_a * min(6.0, L_a))
                    arr = FancyArrowPatch(
                        head_start, seg_end,
                        arrowstyle="-|>", mutation_scale=8.5,
                        color=e["color"], linewidth=0.0, linestyle="-",
                        shrinkA=0, shrinkB=0, zorder=e["zorder"] + 0.1
                    )
                    ax.add_patch(arr)
                else:
                    arr = FancyArrowPatch(
                        seg_start, seg_end,
                        arrowstyle=arrowstyle, mutation_scale=8.5,
                        color=e["color"], linewidth=e["lw"], linestyle=ls,
                        shrinkA=0, shrinkB=0, zorder=e["zorder"]
                    )
                    ax.add_patch(arr)

            if e["label"]:
                if e["label_pos"] is not None:
                    lx, ly = e["label_pos"]
                else:
                    mid = len(pts) // 2
                    lx = (pts[mid - 1][0] + pts[mid][0]) / 2.0
                    ly = (pts[mid - 1][1] + pts[mid][1]) / 2.0
                ax.text(
                    lx, ly, e["label"], ha="center", va="center",
                    fontsize=e["fontsize"], fontfamily="DejaVu Sans",
                    color="#222222",
                    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.95),
                    zorder=e["zorder"] + 1
                )

        pdf_path = os.path.join(FIG_DIR, f"{stem}.pdf")
        fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.03)
        plt.close(fig)
        print(f"Generated {drawio_path} -> {pdf_path}")


def build_fig1_architecture():
    """
    Fig 1: Clean, direct-routing architecture diagram (no Provider Policy box, varied sizes/shapes,
    zero convoluted detours — every control-plane component sits directly above its worker-node target).
    """
    d = DrawioDiagram("SCADA-for-Kubernetes-Architecture", 1020, 440)

    # Top: Tenant Entry (compact pill centered over SCADA Controllers)
    b_req = d.add_box(335, 8, 350, 36, title="Tenant ScadaRequests*",
                      subtitle="GPU/MIG, swap quota, shared/dedicated, Named Slab",
                      color="blue", title_size=7.4, sub_size=5.5)

    # Middle: Kubernetes Control Plane (3 naturally sized components aligned with Worker Node below!)
    d.add_box(16, 66, 988, 122, title="Kubernetes Control Plane  (* = Our Extensions)",
              color="blue", dashed=True, title_size=7.4, align="left", valign="top", zorder=1)

    # Left-aligned with DRA/CSI Node Plugins below
    b_dra = d.add_box(36, 96, 260, 74, title="K8s Scheduler & DRA",
                      subtitle="Joint GPU + SwapDomain allocation\n(reads ResourceSlices*)",
                      color="purple", title_size=7.8, sub_size=5.8)

    # Center hero component directly below ScadaRequests
    b_ctrl = d.add_box(364, 92, 292, 82, title="SCADA Controllers*",
                       subtitle="Reconcile requests, manage SwapDomains,\nbuild compound claims & static PV/PVC",
                       color="green", title_size=8.2, sub_size=5.8)

    # Right-aligned compact CSI component (off the data path)
    b_csi = d.add_box(734, 102, 248, 62, title="SCADA CSI*",
                      subtitle="Named Slab PV/PVC & reclamation\n(off I/O data path)",
                      color="orange", title_size=7.5, sub_size=5.7)

    # Bottom: Worker Node (aligned directly beneath Control Plane — straight vertical arrows, zero detours!)
    d.add_box(16, 224, 988, 206, title="Worker Node",
              color="gray", dashed=True, title_size=7.4, align="left", valign="top", zorder=1)

    # Left: DRA & CSI Plugins (directly under K8s Scheduler & DRA!) + MPS/MIG below
    b_np = d.add_box(36, 256, 244, 58, title="DRA & CSI Plugins*",
                     subtitle="CDI grants + device MPS", color="purple", title_size=7.5, sub_size=5.8)
    b_mps = d.add_box(36, 348, 244, 62, title="Shared MPS / MIG",
                      subtitle="Cross-claim GPU sharing", color="yellow", title_size=7.5, sub_size=5.8)

    # Center: Application Pods (directly under SCADA Controllers / beside Plugins)
    b_app = d.add_box(352, 252, 276, 66, title="Application Pods",
                      subtitle="CUDA client & portal cache", color="blue",
                      title_size=8.0, sub_size=5.9, text_x_offset=12)
    d.add_icon("pod", 378, 285, size=19, color="#3b6ea5", fill="#e3f0ff")

    # Right: SCADA Server Pod (hero component)
    b_srv = d.add_box(704, 252, 280, 66, title="SCADA Server Pod",
                      subtitle="SwapDomain + Slab registry*", color="green",
                      title_size=8.0, sub_size=5.9, text_x_offset=12)
    d.add_icon("pod", 730, 285, size=19, color="#2f6b3a", fill="#e0f2e1")

    # Bottom Hardware Row (aligned directly beneath Pods!)
    b_gpu = d.add_box(352, 348, 276, 62, title="NVIDIA GPU",
                      subtitle="Portal & IPC queues", color="green",
                      title_size=8.0, sub_size=5.9, text_x_offset=14)
    d.add_icon("gpu", 382, 379, size=20, color="#2f6b3a", fill="#c8e6c9")

    b_ssd = d.add_box(704, 348, 280, 62, title="NVMe SSDs (unvme)",
                      subtitle="Exclusive whole-SSD pool", color="orange",
                      title_size=8.0, sub_size=5.9, text_x_offset=14, icon="ssd")
    d.add_icon("ssd", 736, 379, size=18, color="#b86b00", fill="#ffe0b2")

    # Clean, short, direct edges (ZERO long detours!)
    # Top -> Control Plane
    d.add_edge([(510, 44), (510, 92)], source=b_req, target=b_ctrl, color="#444444", lw=1.2)

    # Inside Control Plane (short horizontal arrows)
    d.add_edge([(364, 133), (296, 133)], source=b_ctrl, target=b_dra, color="#444444", lw=1.2,
               label="Claims", label_pos=(330, 121), fontsize=6.0)
    d.add_edge([(656, 133), (734, 133)], source=b_ctrl, target=b_csi, color="#d79b00", lw=1.15, dashed=True,
               label="PV / PVC", label_pos=(695, 121), fontsize=6.0)

    # Control Plane -> Worker Node (3 clean, non-crossing downward flows!)
    # 1) DRA -> Node Plugins (straight down!)
    d.add_edge([(158, 170), (158, 256)], source=b_dra, target=b_np, color="#6b46c1", lw=1.25,
               label="NodePrepare", label_pos=(158, 206), fontsize=6.1)
    # 2) Controllers -> Server Pod (clean short elbow to the right)
    d.add_edge([(560, 174), (560, 206), (800, 206), (800, 252)], source=b_ctrl, target=b_srv,
               color="#444444", lw=1.1, dashed=True, label="Server Lifecycle", label_pos=(675, 206), fontsize=6.1)
    # 3) CSI -> Server Pod / Node (straight down into Server Slab Registry for auth grants)
    d.add_edge([(888, 164), (888, 252)], source=b_csi, target=b_srv, color="#d79b00", lw=1.15, dashed=True,
               label="CSI Auth Grant", label_pos=(888, 206), fontsize=6.0)

    # Node Plugins -> Pods & MPS
    d.add_edge([(280, 285), (352, 285)], source=b_np, target=b_app, color="#6b46c1", lw=1.2,
               label="CDI", label_pos=(316, 273), fontsize=6.0)
    d.add_edge([(158, 314), (158, 348)], source=b_np, target=b_mps, color="#6b46c1", lw=1.2)
    d.add_edge([(280, 379), (352, 379)], source=b_mps, target=b_gpu, color="#d6b656", lw=1.2)

    # SCADA GPU-Initiated I/O Data Path (bold red, clean rectangle)
    d.add_edge([(628, 285), (704, 285)], source=b_app, target=b_srv, color="#b85450", lw=2.1,
               arrow_start=True, arrow_end=True, label="GPU IPC", label_pos=(666, 270), fontsize=6.1)
    d.add_edge([(490, 318), (490, 348)], source=b_app, target=b_gpu, color="#b85450", lw=2.1,
               arrow_start=True, arrow_end=True)
    d.add_edge([(628, 379), (704, 379)], source=b_gpu, target=b_ssd, color="#b85450", lw=2.1,
               arrow_start=True, arrow_end=True, label="PCIe DMA", label_pos=(666, 396), fontsize=6.1)
    d.add_edge([(844, 318), (844, 348)], source=b_srv, target=b_ssd, color="#b85450", lw=2.1,
               arrow_start=True, arrow_end=True)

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
    """Simplified Named Slab lifecycle + NamedSlabs Capacity Accounting bar (plain English)."""
    d = DrawioDiagram("Named-Slabs-and-Accounting", 990, 320)

    d.add_box(12, 8, 966, 174, title="(a) Temporary Swap Slab vs. Named Slab Lifecycle  (* = Our Extension)",
              color="gray", dashed=True, title_size=7.6, align="left", valign="top", zorder=1)

    # Row 1: Temporary swap slab (super crisp 3 steps)
    t0 = d.add_box(28, 36, 148, 48, title="Temporary Slab", subtitle="Original SCADA",
                   color="gray", title_size=7.5, sub_size=6.0)
    t1 = d.add_box(208, 36, 224, 48, title="1. Client Starts", subtitle="Allocate temporary space",
                   color="blue", title_size=7.4, sub_size=6.1)
    t2 = d.add_box(464, 36, 224, 48, title="2. Client Exits", subtitle="Space freed immediately",
                   color="red", title_size=7.4, sub_size=6.1)
    t3 = d.add_box(720, 36, 240, 48, title="3. Next Pod", subtitle="Must rebuild data",
                   color="white", dashed=True, title_size=7.4, sub_size=6.1)

    d.add_edge([(176, 60), (208, 60)], source=t0, target=t1, color="#555555", lw=1.2)
    d.add_edge([(432, 60), (464, 60)], source=t1, target=t2, color="#555555", lw=1.2)
    d.add_edge([(688, 60), (720, 60)], source=t2, target=t3, color="#b85450", lw=1.2, dashed=True)

    # Row 2: Named Slab (ultra-clean 4 steps on one crisp row!)
    n0 = d.add_box(28, 108, 148, 56, title="Named Slab*", subtitle="Our Framework",
                   color="green", title_size=7.6, sub_size=6.1)
    n1 = d.add_box(208, 108, 166, 56, title="1. Writer Pod", subtitle="Create, write & sync\nslab (static PV/PVC)",
                   color="blue", title_size=7.3, sub_size=5.9)
    n2 = d.add_box(402, 108, 166, 56, title="2. Writer Exits", subtitle="Temp space freed;\nslab kept on domain",
                   color="green", title_size=7.3, sub_size=5.9)
    n3 = d.add_box(596, 108, 166, 56, title="3. Reader Pods", subtitle="Reopen shared slab\nconcurrently via PVC",
                   color="orange", title_size=7.3, sub_size=5.9)
    n4 = d.add_box(790, 108, 170, 56, title="4. Delete PVC", subtitle="Reclaim slab &\nrestore domain space",
                   color="purple", title_size=7.3, sub_size=5.9)

    d.add_edge([(176, 136), (208, 136)], source=n0, target=n1, color="#444444", lw=1.2)
    d.add_edge([(374, 136), (402, 136)], source=n1, target=n2, color="#444444", lw=1.2)
    d.add_edge([(568, 136), (596, 136)], source=n2, target=n3, color="#d79b00", lw=1.35)
    d.add_edge([(762, 136), (790, 136)], source=n3, target=n4, color="#9673a6", lw=1.2)

    # Bottom panel: Capacity Accounting bar using "Named Slabs" instead of "Retained"
    d.add_box(12, 196, 966, 116, title="(b) SwapDomain Capacity Accounting Example (100 GiB Usable Capacity)",
              color="gray", dashed=True, title_size=7.6, align="left", valign="top", zorder=1)

    d.add_box(40, 224, 270, 48, title="Named Slabs (30 GiB)",
              subtitle="Charged once (shared by all Readers)", color="orange",
              title_size=7.2, sub_size=5.9, rounded=False)
    d.add_box(310, 224, 180, 48, title="Pod A Temp", subtitle="20 GiB DRA claim",
              color="blue", title_size=7.2, sub_size=5.9, rounded=False)
    d.add_box(490, 224, 135, 48, title="Pod B Temp", subtitle="15 GiB DRA claim",
              color="green", title_size=7.2, sub_size=5.9, rounded=False)
    d.add_box(625, 224, 325, 48, title="Free Capacity (35 GiB)",
              subtitle="Available for new DRA claims", color="white",
              title_size=7.2, sub_size=5.9, rounded=False)

    d.add_edge([(310, 294), (950, 294)], color="#333333", lw=1.15, arrow_start=True, arrow_end=True,
               label="Advertised to DRA: 70 GiB (Usable minus Named Slabs)  |  DRA tracks active temp claims (35 GiB)",
               label_pos=(630, 294), fontsize=6.4)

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
