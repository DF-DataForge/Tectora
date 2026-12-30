# -*- coding: utf-8 -*-
"""The standard build-up of a flat roof surface (dampscherm, isolatie,
dakbedekking) and the EPDM sheets it takes, from the drawing.

The drawing's product picker offers a "Dakopbouw" tab for a roof surface:
one product per layer, chosen by type, thickness and fixing instead of from a
list of a hundred insulation boards, applied to the surface (and any other
surfaces ticked) at once. The EPDM sheets follow from the surfaces: a surface
stays one section (its products, its quantities), and the seams (naden)
drawn on it divide it into sheets -- the joints between them. Each sheet is
sized on its part of the surface inside the roof edges, plus per side the
upstand (opstand) and the width of the roof edge (dakrand) it runs over, plus
10 cm (the rand rule); a side along a seam gets 15 cm, the overlap with
the next sheet. Both are settings (Instellingen) and can be changed per
calculation.
"""
import math
import re

from odoo import _, api, fields, models

from .roof_project import (
    DEFAULT_SCALE_M_PER_PX,
    _inset_polygon_px,
    _point_in_polygon,
    _polygon_area_px,
)

# The widest EPDM roll in the catalogue (15,25 m): a wider sheet needs a joint.
EPDM_MAX_WIDTH = 15.25

LAYERS = ("vapour", "insulation", "membrane")

# Per layer: the category names (under 04. Opbouwwerken plat dak) and, for
# products not filed yet, the words in their name.
LAYER_CATEGORIES = {
    "vapour": ["Dampscherm"],
    "insulation": ["Isolatie"],
    "membrane": ["Dakbedekking"],
}
LAYER_NAMES = {
    "vapour": ["dampscherm"],
    "insulation": ["isolatie type:"],
    "membrane": ["dakbedekking type:"],
}

FIXINGS = (
    ("verkleef", "verkleefd"),
    ("mechanis", "mechanisch"),
    ("losligg", "losliggend"),
    ("geballast", "geballast"),
)


def _number(text):
    try:
        return float(str(text).replace(",", "."))
    except (TypeError, ValueError):
        return 0.0


def _fixing(name):
    lowered = (name or "").lower()
    for stem, label in FIXINGS:
        if stem in lowered:
            return label
    return ""


def _round_up(value, step=0.05):
    return math.ceil(round(value / step, 6)) * step


def _segment_intersection(a, b, c, d):
    """Where segments a-b and c-d cross: (point, t along a-b, u along c-d),
    or None (mirror of the drawing's segmentIntersection)."""
    rx, ry = b[0] - a[0], b[1] - a[1]
    sx, sy = d[0] - c[0], d[1] - c[1]
    denom = rx * sy - ry * sx
    if abs(denom) < 1e-9:
        return None
    qx, qy = c[0] - a[0], c[1] - a[1]
    t = (qx * sy - qy * sx) / denom
    u = (qx * ry - qy * rx) / denom
    eps = 1e-6
    if t < -eps or t > 1 + eps or u < -eps or u > 1 + eps:
        return None
    return (a[0] + rx * t, a[1] + ry * t), t, u


def split_polygon_by_polyline(polygon, polyline, extend_ends=True):
    """The two parts of ``polygon`` on either side of the open ``polyline``
    (a seam), or None when it does not cross cleanly. Seam ends stopping
    inside the polygon are extended to its outline. Mirror of the drawing's
    splitPolygonByPolyline."""
    n = len(polygon)
    if n < 3 or len(polyline) < 2:
        return None
    xs = [p[0] for p in polygon]
    ys = [p[1] for p in polygon]
    reach = ((max(xs) - min(xs)) + (max(ys) - min(ys))) * 4 + 10
    line = [tuple(p) for p in polyline]

    def extend(start, end):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        return (end[0] + dx / length * reach, end[1] + dy / length * reach)

    if extend_ends and _point_in_polygon(line[0], polygon):
        line[0] = extend(line[1], line[0])
    if extend_ends and _point_in_polygon(line[-1], polygon):
        line[-1] = extend(line[-2], line[-1])
    crossings = []
    for k in range(len(line) - 1):
        for i in range(n):
            hit = _segment_intersection(line[k], line[k + 1], polygon[i], polygon[(i + 1) % n])
            if hit:
                crossings.append({"seg": k, "t": hit[1], "edge": i, "u": hit[2], "point": hit[0]})
    if len(crossings) < 2:
        return None
    crossings.sort(key=lambda c: (c["seg"], c["t"]))
    entry, exit_ = crossings[0], crossings[-1]
    if entry["seg"] == exit_["seg"] and abs(entry["t"] - exit_["t"]) < 1e-6:
        return None
    inside = [line[k] for k in range(entry["seg"] + 1, exit_["seg"] + 1)]

    def walk(from_edge, to_edge, from_u, to_u):
        count = (to_edge - from_edge + n) % n
        if from_edge == to_edge and to_u < from_u:
            count = n
        return [polygon[(from_edge + step) % n] for step in range(1, count + 1)]

    part_a = [entry["point"]] + walk(entry["edge"], exit_["edge"], entry["u"], exit_["u"]) \
        + [exit_["point"]] + list(reversed(inside))
    part_b = [exit_["point"]] + walk(exit_["edge"], entry["edge"], exit_["u"], entry["u"]) \
        + [entry["point"]] + inside

    def clean(part):
        out = []
        for p in part:
            if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.5:
                out.append(p)
        if len(out) > 2 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= 0.5:
            out.pop()
        return out

    a, b = clean(part_a), clean(part_b)
    total = _polygon_area_px(polygon)
    if len(a) < 3 or len(b) < 3:
        return None
    if _polygon_area_px(a) < total * 0.01 or _polygon_area_px(b) < total * 0.01:
        return None
    return a, b


SEAM_JOIN_PX = 1.5


def _distance_to_segment(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2)) if length2 else 0.0
    return math.hypot(p[0] - (a[0] + dx * t), p[1] - (a[1] + dy * t))


def _on_polyline(p, line):
    return any(
        _distance_to_segment(p, line[i], line[i + 1]) <= SEAM_JOIN_PX
        for i in range(len(line) - 1)
    )


def effective_seam(seam, polygon, others):
    """A seam as it divides ``polygon``: an end left loose inside the
    surface is drawn on to the first outline or other seam it meets; an end
    on another seam stays there (a T-joint: the seam only divides the sheet
    on its side). Mirror of the drawing's effectiveSeam."""
    line = [tuple(p) for p in seam]
    xs = [p[0] for p in polygon]
    ys = [p[1] for p in polygon]
    reach = ((max(xs) - min(xs)) + (max(ys) - min(ys))) * 4 + 10
    segments = [(polygon[i], polygon[(i + 1) % len(polygon)]) for i in range(len(polygon))]
    for other in others:
        segments += [(other[i], other[i + 1]) for i in range(len(other) - 1)]

    def extend_end(start, end):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        far = (end[0] + dx / length * reach, end[1] + dy / length * reach)
        best = None
        for a, b in segments:
            hit = _segment_intersection(end, far, a, b)
            if hit and hit[1] > 1e-6 and (best is None or hit[1] < best[1]):
                best = hit
        return best[0] if best else end

    outline = list(polygon) + [polygon[0]]

    def loose(end):
        # An end on the outline (a corner too: the inside test is unreliable
        # there) or on another seam is not loose.
        return (
            _point_in_polygon(end, polygon)
            and not _on_polyline(end, outline)
            and not any(_on_polyline(end, o) for o in others)
        )

    if len(line) >= 2 and loose(line[0]):
        line[0] = extend_end(line[1], line[0])
    if len(line) >= 2 and loose(line[-1]):
        line[-1] = extend_end(line[-2], line[-1])

    # Every end runs on a little: an end on another seam or on the outline
    # (stored rounded, a hair beside it) then surely crosses it.
    def overshoot(start, end):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        return (end[0] + dx / length * SEAM_JOIN_PX * 2, end[1] + dy / length * SEAM_JOIN_PX * 2)

    if len(line) >= 2:
        line[0] = overshoot(line[1], line[0])
        line[-1] = overshoot(line[-2], line[-1])
    return line


def split_by_seams(polygon, seams):
    """``polygon`` cut by every seam (open polylines) that crosses it: the
    EPDM sheets of one roof surface. A seam may end on another seam,
    dividing only the sheet on its side."""
    seams = [list(seam) for seam in seams]
    lines = [
        effective_seam(seam, polygon, seams[:i] + seams[i + 1:])
        for i, seam in enumerate(seams)
    ]
    pieces = [list(polygon)]
    # A seam ending on another one only cuts once that one has.
    pending = lines
    progress = True
    while pending and progress:
        progress = False
        left = []
        for line in pending:
            cut = False
            result = []
            for piece in pieces:
                parts = split_polygon_by_polyline(piece, line, extend_ends=False)
                if parts:
                    cut = True
                    result.extend(parts)
                else:
                    result.append(piece)
            pieces = result
            if cut:
                progress = True
            else:
                left.append(line)
        pending = left
    return pieces


def _on_segment(point, a, b, tolerance):
    """Whether ``point`` lies on segment a-b (within ``tolerance``)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return math.hypot(point[0] - a[0], point[1] - a[1]) <= tolerance
    t = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (length * length)
    if t < -tolerance / length or t > 1 + tolerance / length:
        return False
    distance = abs((point[0] - a[0]) * dy - (point[1] - a[1]) * dx) / length
    return distance <= tolerance


def piece_sources(piece, outline, tolerance=1.0):
    """Per side of ``piece`` (a part of ``outline``): the index of the
    outline side it lies on, or None for a side along a seam."""
    n = len(outline)
    result = []
    for i in range(len(piece)):
        p, q = piece[i], piece[(i + 1) % len(piece)]
        source = None
        for j in range(n):
            a, b = outline[j], outline[(j + 1) % n]
            if _on_segment(p, a, b, tolerance) and _on_segment(q, a, b, tolerance):
                source = j
                break
        result.append(source)
    return result


def piece_extensions(piece, outline, extensions, tolerance=1.0):
    """Per side of ``piece``: the extension of the outline side it lies on,
    or 0 for a side along a seam (the overlap with the next sheet)."""
    return [
        extensions[j] if j is not None else 0.0
        for j in piece_sources(piece, outline, tolerance)
    ]


def sheet_layout(points, extensions):
    """How the sheet covering polygon ``points`` (m) is laid out: the
    smallest rectangle around it (aligned with one of its sides, so a roof
    drawn at an angle gets an angled sheet), each of its four sides moved out
    to the furthest reach (the largest development) of the polygon sides
    facing that way: where the side lies plus its ``extensions``. A side
    across a dimension never sets it; a side lying back from the rectangle
    adds only what reaches beyond it.

    Returns two dimensions, longest first, each {"base": extent of the
    surface, "ends": [polygon side index or None, same], "adds": [what each
    end adds beyond the surface], "size": total}."""
    n = len(points)
    if n < 3:
        return []
    best = None
    for i in range(n):
        ax, ay = points[i]
        bx, by = points[(i + 1) % n]
        size = math.hypot(bx - ax, by - ay)
        if size < 1e-9:
            continue
        ux, uy = (bx - ax) / size, (by - ay) / size
        us = [x * ux + y * uy for x, y in points]
        vs = [-x * uy + y * ux for x, y in points]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0] - 1e-9:
            best = (area, us, vs, ux, uy)
    if best is None:
        return []
    _area, us, vs, ux, uy = best
    # The outward normal of every side, along the rectangle's two axes.
    signed = sum(
        points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1]
        for i in range(n)
    )
    turn = 1.0 if signed >= 0 else -1.0
    normals_u, normals_v = [], []
    for i in range(n):
        ax, ay = points[i]
        bx, by = points[(i + 1) % n]
        size = math.hypot(bx - ax, by - ay)
        if size < 1e-9:
            normals_u.append(0.0)
            normals_v.append(0.0)
            continue
        nx, ny = turn * (by - ay) / size, -turn * (bx - ax) / size
        normals_u.append(nx * ux + ny * uy)
        normals_v.append(-nx * uy + ny * ux)

    def end(values, normals, sign):
        """(side, what it adds) at the low (-1) or high (+1) end: the side
        facing that way whose extension reaches furthest."""
        target = max(sign * value for value in values)
        chosen, reach = None, target
        for i in range(n):
            facing = sign * normals[i]
            if facing <= 1e-6:
                continue  # across this dimension, or facing the other way
            position = max(sign * values[i], sign * values[(i + 1) % n])
            side_reach = position + extensions[i] * facing
            if chosen is None or side_reach > reach + 1e-9:
                chosen, reach = i, max(side_reach, target)
        return chosen, reach - target

    dimensions = []
    for values, normals in ((us, normals_u), (vs, normals_v)):
        low, high = end(values, normals, -1.0), end(values, normals, 1.0)
        base = max(values) - min(values)
        dimensions.append({
            "base": base,
            "ends": [low[0], high[0]],
            "adds": [low[1], high[1]],
            "size": base + low[1] + high[1],
        })
    dimensions.sort(key=lambda d: -d["size"])
    return dimensions


def epdm_sheet_size(points, extensions):
    """Length and width (m) of the sheet covering polygon ``points`` (m),
    with ``extensions[i]`` (m) added beyond side i (see sheet_layout).
    Returns (length, width), length the longer."""
    layout = sheet_layout(points, extensions)
    if not layout:
        return 0.0, 0.0
    return layout[0]["size"], layout[1]["size"]


class ResConfigSettings(models.TransientModel):
    """The default build-up, as system parameters: no column on the company,
    which every request reads."""
    _inherit = "res.config.settings"

    tectora_buildup_vapour_id = fields.Many2one(
        "product.product", string="Standaard dampscherm",
        config_parameter="tectora_roof.buildup_vapour_id",
        help="Voorgesteld in de dakopbouw van een nieuw dakvlak.",
    )
    tectora_buildup_insulation_id = fields.Many2one(
        "product.product", string="Standaard isolatie",
        config_parameter="tectora_roof.buildup_insulation_id",
    )
    tectora_buildup_membrane_id = fields.Many2one(
        "product.product", string="Standaard dakbedekking",
        config_parameter="tectora_roof.buildup_membrane_id",
    )
    tectora_quote_notes = fields.Char(
        string="Standaard algemene nota's",
        config_parameter="tectora_roof.quote_notes",
        help="De tekst waarmee de Algemene nota's van een nieuw dakproject "
        "beginnen (laatste segment van de offerte).",
    )
    tectora_epdm_margin = fields.Float(
        string="EPDM-doek: marge langs een rand (m)", digits=(16, 2),
        config_parameter="tectora_roof.epdm_margin", default=0.10,
        help="Komt op elke zijde langs een rand bij, bovenop de opstand en "
        "de breedte van de dakrand: om over de rand te plooien en vast te "
        "zetten. Standaard 10 cm.",
    )
    tectora_epdm_seam_overlap = fields.Float(
        string="EPDM-doek: overlap langs een naad (m)", digits=(16, 2),
        config_parameter="tectora_roof.epdm_seam_overlap", default=0.15,
        help="Komt op elke zijde langs een naad bij: de overlap met het "
        "volgende doek. Standaard 15 cm.",
    )


class TectoraRoofEpdmSheet(models.Model):
    _inherit = "tectora.roof.epdm.sheet"

    section_id = fields.Many2one(
        "tectora.roof.section", string="Dakvlak", ondelete="cascade", index=True,
        help="Het dakvlak waarvoor het doek berekend werd; een herberekening "
        "vervangt het. Doeken zonder dakvlak zijn met de hand ingegeven.",
    )


class TectoraRoofProject(models.Model):
    _inherit = "tectora.roof.project"

    buildup_vapour_id = fields.Many2one(
        "product.product", string="Dampscherm", copy=False,
        help="Laatst toegepast in de dakopbouw; voorgesteld voor de volgende vlakken.",
    )
    buildup_insulation_id = fields.Many2one("product.product", string="Isolatie", copy=False)
    buildup_membrane_id = fields.Many2one("product.product", string="Dakbedekking", copy=False)

    @api.model
    def _tectora_buildup_defaults(self):
        """The company's default build-up (Instellingen, system parameters)."""
        params = self.env["ir.config_parameter"].sudo()
        Product = self.env["product.product"]

        def param(key):
            # Odoo 20 reads parameters with get_str (get_param is gone).
            getter = getattr(params, "get_str", None) or getattr(params, "get_param")
            return getter("tectora_roof.%s" % key) or ""

        def product(key):
            try:
                product_id = int(param(key) or 0)
            except (TypeError, ValueError):
                return False
            return Product.browse(product_id).exists().id or False

        def amount(key, default):
            raw = param(key)
            try:
                return max(float(raw), 0.0) if raw != "" else default
            except (TypeError, ValueError):
                return default

        margin = amount("epdm_margin", 0.10)
        seam_overlap = amount("epdm_seam_overlap", 0.15)
        return {
            "seam_overlap": seam_overlap,
            "vapour": product("buildup_vapour_id"),
            "insulation": product("buildup_insulation_id"),
            "membrane": product("buildup_membrane_id"),
            "margin": max(margin, 0.0),
        }

    # ------------------------------------------------------------- products
    @api.model
    def _tectora_is_area_uom(self, uom):
        if not uom:
            return False
        square = self.env.ref("uom.product_uom_square_meter", raise_if_not_found=False)
        name = (uom.name or "").lower().replace(" ", "")
        return uom == square or name in ("m²", "m2")

    @api.model
    def _tectora_layer_products(self, layer):
        """The products of a build-up layer: sold per m², in the layer's
        category (or named so, until the products are filed)."""
        Category = self.env["product.category"]
        categories = Category.search([("name", "in", LAYER_CATEGORIES[layer])]).filtered(
            lambda c: "afbraak" not in (c.complete_name or "").lower()
        )
        domain = [("sale_ok", "=", True)]
        alternatives = [[("name", "ilike", word)] for word in LAYER_NAMES[layer]]
        if categories:
            alternatives.append([("categ_id", "child_of", categories.ids)])
        domain += ["|"] * (len(alternatives) - 1) + [term for alt in alternatives for term in alt]
        products = self.env["product.product"].search(domain)
        return products.filtered(
            lambda p: self._tectora_is_area_uom(p.uom_id)
            and not re.search(r"verwijder|afbraak", (p.name or "").lower())
        )

    @api.model
    def _tectora_layer_info(self, layer, product):
        """What the dialog chooses a product by: its type, thickness and
        fixing, read from the catalogue's names ("Leveren en plaatsen isolatie
        type: Unilin Utherm Roof PIR dikte: 10cm (600x1200) verkleefd")."""
        name = product.name or ""
        info = {
            "id": product.id,
            "name": product.display_name,
            "code": product.default_code or "",
            "price": product.lst_price,
            "uom": product.uom_id.name or "",
            "category": product.categ_id.name or "",
            "fixing": _fixing(name),
            "type": "",
            "thickness": 0.0,
            "thickness_label": "",
            "variant": "",
        }
        typed = re.search(r"type:\s*(.+)$", name, re.IGNORECASE)
        rest = typed.group(1) if typed else name
        if layer == "insulation":
            match = re.search(r"type:\s*(.+?)\s+dikte:\s*([\d.,]+)\s*(mm|cm)", name, re.IGNORECASE)
            if match:
                info["type"] = match.group(1).strip()
                value = _number(match.group(2))
                info["thickness"] = value * 10 if match.group(3).lower() == "cm" else value
                info["thickness_label"] = "%s %s" % (match.group(2), match.group(3).lower())
            variant = re.search(r"\(([^)]*)\)", name)
            if variant:
                info["variant"] = variant.group(1).strip()
        elif layer == "membrane":
            thickness = re.search(r"([\d]+[.,]?\d*)\s*mm", rest, re.IGNORECASE)
            if thickness:
                info["thickness"] = _number(thickness.group(1))
                info["thickness_label"] = "%s mm" % thickness.group(1)
                rest = rest[:thickness.start()]
            info["type"] = re.sub(r"\s+", " ", rest).strip(" ,-") or name
        else:
            klass = re.search(r"klasse\s+(E\d)", name, re.IGNORECASE)
            info["type"] = rest.strip()
            info["variant"] = klass.group(1).upper() if klass else ""
        if not info["type"]:
            info["type"] = product.categ_id.name or name
        return info

    def tectora_get_buildup_options(self):
        """The products per layer for the "Dakopbouw" dialog, with the
        build-up last applied on this project (else the company's) chosen."""
        self.ensure_one()
        defaults = self._tectora_buildup_defaults()
        options = {}
        for layer in LAYERS:
            infos = [self._tectora_layer_info(layer, p) for p in self._tectora_layer_products(layer)]
            infos.sort(key=lambda i: (i["type"].lower(), i["thickness"], i["variant"], i["fixing"], i["name"]))
            options[layer] = infos
        current = {
            "vapour": self.buildup_vapour_id.id or defaults["vapour"],
            "insulation": self.buildup_insulation_id.id or defaults["insulation"],
            "membrane": self.buildup_membrane_id.id or defaults["membrane"],
        }
        kimfix = self._tectora_kimfix_product()
        return {
            "kimfix": {
                "id": kimfix.id, "name": kimfix.display_name, "price": kimfix.lst_price,
                "uom": kimfix.uom_id.name or "",
            } if kimfix else False,
            "options": options,
            "current": current,
            "margin": defaults["margin"],
            "seam_overlap": defaults["seam_overlap"],
            "max_width": EPDM_MAX_WIDTH,
        }

    @api.model
    def _tectora_kimfix_product(self):
        """The kimfixatie product (per m), if the catalogue has one."""
        from .roof_section import is_kimfix
        products = self.env["product.product"].search(
            [("sale_ok", "=", True), ("name", "ilike", "kimfix")]
        )
        Line = self.env["tectora.roof.section.product"]
        products = products.filtered(lambda p: is_kimfix(p) and Line._coverage_from_product(p) == "edges")
        return products[:1]

    # ---------------------------------------------------------------- apply
    def _tectora_buildup_sections(self, section_ids):
        return self.env["tectora.roof.section"].browse(section_ids or []).exists().filtered(
            lambda s: s.project_id == self
        )

    def tectora_apply_buildup(self, section_ids, vapour_id=False, insulation_id=False,
                              membrane_id=False, sheets=False, margin=None, seam_overlap=None,
                              kimfix=None):
        """Put the build-up on the surfaces: per layer chosen, the surface's
        product of that layer is replaced by the chosen one (a layer left
        empty is not touched). With ``sheets`` the EPDM sheets of those
        surfaces are calculated as well. Remembers the choice for the next
        surface."""
        self.ensure_one()
        sections = self._tectora_buildup_sections(section_ids)
        Line = self.env["tectora.roof.section.product"]
        chosen = {"vapour": vapour_id, "insulation": insulation_id, "membrane": membrane_id}
        created = 0
        for layer, product_id in chosen.items():
            if not product_id:
                continue
            layer_products = self._tectora_layer_products(layer)
            for section in sections:
                lines = section.product_line_ids.filtered(
                    lambda l: l.coverage == "surface" and not l.edge_index
                )
                stale = lines.filtered(
                    lambda l: l.product_id in layer_products and l.product_id.id != product_id
                )
                # The lines that stay: a removed one cannot be read any more.
                lines -= stale
                stale.unlink()
                if not lines.filtered(lambda l: l.product_id.id == product_id):
                    Line.create({
                        "section_id": section.id,
                        "product_id": product_id,
                        "coverage": "surface",
                        "edge_index": 0,
                    })
                    created += 1
        # The kimfixatie: on (every side and around chimneys and domes) or
        # off; None leaves it as it is.
        if kimfix is not None:
            product = self._tectora_kimfix_product()
            from .roof_section import is_kimfix
            for section in sections:
                lines = section.product_line_ids.filtered(
                    lambda l: l.coverage == "edges" and not l.edge_index and is_kimfix(l.product_id)
                )
                if kimfix and product and not lines:
                    Line.create({
                        "section_id": section.id, "product_id": product.id,
                        "coverage": "edges", "edge_index": 0,
                    })
                    created += 1
                elif not kimfix and lines:
                    lines.unlink()
        values = {
            "buildup_%s_id" % layer: product_id
            for layer, product_id in chosen.items() if product_id
        }
        if values:
            self.write(values)
        result = {"lines": created, "sheets": []}
        if sheets:
            result["sheets"] = self.tectora_compute_epdm_sheets(
                section_ids, margin=margin, seam_overlap=seam_overlap
            )
            if membrane_id:
                info = self._tectora_layer_info("membrane", self.env["product.product"].browse(membrane_id))
                if info["thickness"] and "epdm" in info["name"].lower():
                    self.epdm_thickness = info["thickness"]
        return result

    def tectora_get_3d_data(self):
        """For the 3D view of the drawing: per surface (canvas id) the
        insulation's thickness (m), per roof object its height (m)."""
        self.ensure_one()
        sections = {}
        for section in self.section_ids.filtered("canvas_ref"):
            # Its EPDM sheets, in the order the seams divide it.
            sheets = [
                {"name": sheet["name"], "length": sheet["length"], "width": sheet["width"],
                 "surface": sheet["surface"]}
                for sheet in self._tectora_epdm_sheet_values(section.ids)
            ]
            sections[section.canvas_ref] = {
                "thickness": section._tectora_insulation_thickness(),
                "sheets": sheets,
            }
        objects = {
            obj.canvas_ref: {"height": obj.height}
            for obj in self.roof_object_ids.filtered("canvas_ref")
        }
        return {"sections": sections, "objects": objects}

    def tectora_preview_vapour(self, section_ids, insulation_id=False):
        """The vapour barrier the surfaces take (m²), with the figures per
        surface: inner surface less the roof objects, plus up the upstands
        and around the objects the insulation's thickness + 5 cm. With
        ``insulation_id`` that insulation's thickness, else the one on the
        surface."""
        self.ensure_one()
        from .roof_section import insulation_thickness
        product = self.env["product.product"].browse(insulation_id or 0).exists()
        thickness = insulation_thickness(product) if product else None
        rows = []
        for section in self._tectora_buildup_sections(section_ids):
            figures = section._tectora_vapour_quantity(thickness)
            figures["name"] = section.name or ""
            figures["insulation"] = section._tectora_insulation_quantity()
            figures["kimfix"] = section._tectora_kimfix_quantity()
            figures["membrane"] = section._tectora_membrane_quantity()
            figures["area"] = round(section.area, 2)
            figures["upstand_area"] = round(section.upstand_area, 2)
            figures["sides"] = round(section.inner_perimeter or section.perimeter, 2)
            figures["kimfix_objects"] = round(section.kimfix_object_perimeter, 2)
            rows.append(figures)
        return {
            "quantity": round(sum(r["quantity"] for r in rows), 2),
            "insulation_quantity": round(sum(r["insulation"] for r in rows), 2),
            "kimfix_quantity": round(sum(r["kimfix"] for r in rows), 2),
            "membrane_quantity": round(sum(r["membrane"] for r in rows), 2),
            "sections": rows,
        }

    # ----------------------------------------------------------- EPDM sheets
    def _tectora_section_shape(self, section, cache):
        """The sheets of a surface, from the plan of its roof: per part
        between the seams, (points in m, per-side extension in m without
        margin)."""
        source = self
        if section.roof_id and section.roof_id != self.active_roof_id:
            source = section.roof_id
        key = (source._name, source.id)
        if key not in cache:
            shapes = self._parse_canvas_shapes(source.canvas_data or "")
            cache[key] = (
                {shape["id"]: shape for shape in shapes},
                source.scale_m_per_px or DEFAULT_SCALE_M_PER_PX,
            )
        shapes, scale = cache[key]
        seams = [s["points"] for s in shapes.values() if s["kind"] == "seam"]
        shape = shapes.get(section.canvas_ref or "")
        if not shape or shape["kind"] != "section" or len(shape["points"]) < 3:
            return None
        points = shape["points"]
        n = len(points)
        widths = [max(shape["edge_widths"].get(i, 0.0), 0.0) for i in range(n)]
        upstands = [max(shape["edge_upstands"].get(i, 0.0), 0.0) for i in range(n)]
        # The sheet lies on the surface inside the roof edges, then runs up
        # the upstand and over the edge's width.
        # The drawn outline includes the roof edges (the surface itself is
        # the outline less their widths): the sheet covers the surface, runs
        # up the upstand and over the edge's width -- the outline plus the
        # upstand. When the inset degenerates, the outline is all there is.
        inner = _inset_polygon_px(points, [w / scale for w in widths]) if any(widths) else None
        if inner:
            polygon = inner
            extensions = [upstands[i] + widths[i] for i in range(n)]
        else:
            polygon = [tuple(p) for p in points]
            extensions = list(upstands)
        # The seams on the surface are the joints between its sheets: one
        # sheet per part; a side along a seam only gets the margin (overlap).
        # Per side of a part: what it adds beyond the surface.
        sheets = []
        for piece in split_by_seams(polygon, seams):
            sides = []
            for j in piece_sources(piece, polygon):
                if j is None:
                    sides.append({"label": _("naad"), "seam": True, "upstand": 0.0, "width": 0.0})
                else:
                    sides.append({
                        "label": "Z%s" % (j + 1),
                        "seam": False,
                        "upstand": upstands[j],
                        "width": widths[j] if inner else 0.0,
                    })
            sheets.append(([(x * scale, y * scale) for x, y in piece], sides))
        return sheets

    def _tectora_epdm_sheet_values(self, section_ids, margin=None, seam_overlap=None):
        """The sheets of the surfaces. Per side beyond the surface: along a
        rand the upstand + the roof edge's width + ``margin`` (10 cm), along
        a seam ``seam_overlap`` (15 cm), the overlap with the next sheet."""
        self.ensure_one()
        defaults = self._tectora_buildup_defaults()
        if margin is None or margin is False:
            margin = defaults["margin"]
        if seam_overlap is None or seam_overlap is False:
            seam_overlap = defaults["seam_overlap"]
        margin = max(float(margin or 0.0), 0.0)
        seam_overlap = max(float(seam_overlap or 0.0), 0.0)
        several_roofs = len(self.roof_ids) > 1
        cache = {}
        result = []
        for section in self._tectora_buildup_sections(section_ids).sorted(lambda s: (s.roof_id.id or 0, s.name or "", s.id)):
            sheets = self._tectora_section_shape(section, cache)
            if not sheets:
                continue
            name = section.name or _("Dakvlak")
            if several_roofs and section.roof_id:
                name = "%s · %s" % (section.roof_id.name, name)
            for index, (polygon, sides) in enumerate(sheets, start=1):
                extensions = [
                    seam_overlap if side["seam"] else side["upstand"] + side["width"] + margin
                    for side in sides
                ]
                layout = sheet_layout(polygon, extensions)
                if not layout:
                    continue
                dimensions = []
                for label, dimension in zip((_("Lengte"), _("Breedte")), layout):
                    ends = []
                    for side_index, add in zip(dimension["ends"], dimension["adds"]):
                        if side_index is None:
                            continue
                        side = sides[side_index]
                        ends.append({
                            # What the side adds to the sheet, and how far
                            # it lies back from the edge of the surface's
                            # rectangle (its development less that).
                            "add": round(add, 2),
                            "setback": round(max(extensions[side_index] - add, 0.0), 2),
                            "label": side["label"],
                            "seam": side["seam"],
                            "upstand": round(side["upstand"], 2),
                            "width": round(side["width"], 2),
                            "margin": round(seam_overlap if side["seam"] else margin, 2),
                            "total": round(extensions[side_index], 2),
                        })
                    dimensions.append({
                        "label": label,
                        "base": round(dimension["base"], 2),
                        "ends": ends,
                        "raw": round(dimension["size"], 2),
                        "size": round(_round_up(dimension["size"]), 2),
                    })
                length, width = dimensions[0]["size"], dimensions[1]["size"]
                surface = _polygon_area_px(polygon)
                # What the sheet is needed for: the surface, up the upstands
                # and over the roof edges (per side its length x (upstand +
                # edge width)) and the overlap on the seams. The rest is cut
                # off: the margin, the corners, the rounding, the recesses.
                count = len(polygon)
                edge_area = overlap_area = 0.0
                for i, side in enumerate(sides):
                    (ax, ay), (bx, by) = polygon[i], polygon[(i + 1) % count]
                    side_length = math.hypot(bx - ax, by - ay)
                    if side["seam"]:
                        overlap_area += side_length * seam_overlap
                    else:
                        edge_area += side_length * (side["upstand"] + side["width"])
                waste = max(length * width - surface - edge_area - overlap_area, 0.0)
                notes = [self._tectora_dimension_text(d) for d in dimensions]
                notes.append(_("vlak %(surface)s m² + opstanden en dakrand %(edges)s m² + "
                               "naadoverlap %(overlap)s m² + snijverlies %(waste)s m² = "
                               "doek %(sheet)s m²",
                               surface="%.2f" % surface, edges="%.2f" % edge_area,
                               overlap="%.2f" % overlap_area, waste="%.2f" % waste,
                               sheet="%.2f" % (length * width)))
                if width > EPDM_MAX_WIDTH:
                    notes.append(_("breder dan %s m: met een naad uit twee rollen") % EPDM_MAX_WIDTH)
                result.append({
                    "dimensions": dimensions,
                    "surface": round(surface, 2),
                    "edge_area": round(edge_area, 2),
                    "overlap_area": round(overlap_area, 2),
                    "waste": round(waste, 2),
                    "waste_pct": round(waste / (length * width) * 100) if length * width else 0,
                    "margin": round(margin, 2),
                    "seam_overlap": round(seam_overlap, 2),
                    "key": "%s-%s" % (section.id, index),
                    "section_id": section.id,
                    "name": (_("EPDM-doek %(name)s · %(index)s", name=name, index=index)
                             if len(sheets) > 1 else _("EPDM-doek %s") % name),
                    "length": round(length, 2),
                    "width": round(width, 2),
                    "area": round(length * width, 2),
                    "note": "; ".join(notes),
                })
        return result

    @api.model
    def _tectora_dimension_text(self, dimension):
        """'Lengte: 5,90 vlak + Z2 0,60 (opstand 0,20 + dakrand 0,30 + marge
        0,10) + naad 0,10 (overlap) = 7,30 → 7,35 m'"""
        def number(value):
            return ("%.2f" % value).replace(".", ",")

        parts = [_("%s vlak") % number(dimension["base"])]
        for end in dimension["ends"]:
            # A side lying back from the edge of the rectangle adds less
            # than its development.
            back = (_(" − %s terugliggend = %s") % (number(end["setback"]), number(end["add"]))
                    if end.get("setback") else "")
            if end["seam"]:
                parts.append(_("naad %s (overlap)") % number(end["total"]) + back)
                continue
            detail = []
            if end["upstand"]:
                detail.append(_("opstand %s") % number(end["upstand"]))
            if end["width"]:
                detail.append(_("dakrand %s") % number(end["width"]))
            detail.append(_("marge %s") % number(end["margin"]))
            parts.append("%s %s (%s)%s" % (
                end["label"], number(end["total"]), " + ".join(detail), back))
        text = "%s: %s = %s" % (dimension["label"], " + ".join(parts), number(dimension["raw"]))
        if abs(dimension["size"] - dimension["raw"]) > 0.001:
            text += " → %s" % number(dimension["size"])
        return text + " m"

    def tectora_preview_epdm_sheets(self, section_ids, margin=None, seam_overlap=None):
        """The sheets the surfaces take, without saving them."""
        self.ensure_one()
        return self._tectora_epdm_sheet_values(section_ids, margin, seam_overlap)

    def tectora_compute_epdm_sheets(self, section_ids, margin=None, seam_overlap=None):
        """(Re)calculate the EPDM sheets of the surfaces: the sheets
        calculated for them before are replaced, sheets entered by hand stay."""
        self.ensure_one()
        values = self._tectora_epdm_sheet_values(section_ids, margin, seam_overlap)
        Sheet = self.env["tectora.roof.epdm.sheet"]
        Sheet.search([
            ("project_id", "=", self.id),
            ("section_id", "in", self._tectora_buildup_sections(section_ids).ids),
        ]).unlink()
        last = max(self.epdm_sheet_ids.mapped("sequence") or [0])
        for index, sheet in enumerate(values, start=1):
            Sheet.create({
                "project_id": self.id,
                "section_id": sheet["section_id"],
                "sequence": last + index,
                "name": sheet["name"],
                "length": sheet["length"],
                "width": sheet["width"],
                "note": sheet["note"],
            })
        return values
