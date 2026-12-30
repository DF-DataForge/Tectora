# -*- coding: utf-8 -*-
"""The material list follows the order list: per product, where its order
stands (request for quotation, ordered, received) or its delivery from the
warehouse (waiting, reserved, delivered), computed live from the project's
order list, so it is always up to date.

The material list's own purchase status and purchase order (tectora_purchase)
follow the order list too, unless the material list ordered the product
itself: one truth per product, whichever way it was ordered."""
from odoo import api, fields, models
from odoo.exceptions import UserError

# From the least to the most advanced: a product ordered in two goes shows
# the step that is still behind.
ORDER_LIST_STATES = [
    ("none", "Niet op de bestellijst"),
    ("to_order", "Te bestellen"),
    ("rfq", "Prijsaanvraag"),
    ("stock_waiting", "Magazijn: wacht op voorraad"),
    ("ordered", "Besteld"),
    ("stock_reserved", "Magazijn: gereserveerd"),
    ("received", "Ontvangen"),
    ("stock_done", "Geleverd uit magazijn"),
]
STATE_RANK = {key: rank for rank, (key, _label) in enumerate(ORDER_LIST_STATES)}


# How a material reaches the site.
SUPPLY_FLOWS = [
    ("undecided", "Nog te bepalen"),
    ("warehouse", "Besteld — via het magazijn"),
    ("stock", "Uit het magazijn (voorraad)"),
    ("site", "Besteld — rechtstreeks op de werf"),
]

# The purchase states of tectora_purchase, from the least to the most advanced.
PURCHASE_RANK = {"rfq": 0, "ordered": 1, "received": 2}


class TectoraRoofMaterial(models.Model):
    _inherit = "tectora.roof.material"

    order_list_product_ids = fields.Many2many(
        "tectora.project.order.product",
        "tectora_roof_material_order_product_rel",
        "material_id",
        "order_product_id",
        string="Bestellijstproducten",
        compute="_compute_order_list_product_ids",
        store=True,
        help="De producten op de bestellijst van het project voor dit product.",
    )
    purchase_order_id = fields.Many2one(
        "purchase.order",
        related=None,
        compute="_compute_purchase_order_id",
        store=True,
        index=True,
        help="De aankooporder van dit materiaal: die van de materiaallijst "
        "zelf, anders die van de bestellijst.",
    )

    tectora_stock_move_id = fields.Many2one(
        "stock.move",
        string="Levering uit magazijn",
        ondelete="set null",
        copy=False,
        index="btree_not_null",
        help="De beweging op de uitgaande levering waarmee dit materiaal uit "
        "de voorraad van het magazijn naar de werf gaat (Bestellijst › "
        "Leveren vanuit magazijn).",
    )
    supply_flow = fields.Selection(
        SUPPLY_FLOWS,
        string="Aanlevering",
        compute="_compute_supply_flow",
        store=True,
        help="Hoe dit materiaal op de werf komt: de leverancier levert het "
        "rechtstreeks op de werf, de leverancier levert aan het magazijn en "
        "het magazijn levert door, of het komt uit de voorraad van het "
        "magazijn.",
    )

    order_list_state = fields.Selection(
        ORDER_LIST_STATES,
        string="Bestellijst",
        compute="_compute_order_list_state",
        help="Waar dit product staat volgens de bestellijst van het project: "
        "besteld (prijsaanvraag, besteld, ontvangen) of uit het magazijn "
        "(wacht op voorraad, gereserveerd, geleverd). Bij twee bestellingen "
        "de stap die nog het verst achter staat.",
    )
    order_list_covered_qty = fields.Float(
        string="Voorzien via bestellijst",
        compute="_compute_order_list_state",
        digits="Product Unit",
        help="Besteld of uit het magazijn, in de eenheid van de materiaallijn.",
    )
    order_list_info = fields.Char(
        string="Bestellijst (detail)",
        compute="_compute_order_list_state",
        help="Bij welke leverancier en op welke aankooporder of levering.",
    )

    @api.depends(
        "product_id",
        "project_id.project_id.tectora_order_line_ids.product_line_ids.product_id",
    )
    def _compute_order_list_product_ids(self):
        for material in self:
            material.order_list_product_ids = (
                material.project_id.project_id.tectora_order_line_ids.product_line_ids.filtered(
                    lambda pl: material.product_id and pl.product_id == material.product_id
                )
            )

    @api.depends("order_list_product_ids", "quantity", "product_uom_id")
    def _compute_order_list_state(self):
        for material in self:
            state, covered, details = material._order_list_status(material.order_list_product_ids)
            material.order_list_state = state
            material.order_list_covered_qty = covered
            material.order_list_info = details

    def _tectora_live_stock_move(self):
        """The (not cancelled) move that takes this material from stock."""
        self.ensure_one()
        move = self.tectora_stock_move_id
        return move if move and move.state != "cancel" else move.browse()

    @api.depends(
        "purchase_order_id.picking_type_id.code", "purchase_order_id.state",
        "purchase_state", "tectora_stock_move_id.state",
    )
    def _compute_supply_flow(self):
        for material in self:
            order = material.purchase_order_id
            if order and order.state != "cancel":
                # The operation of the order says where the vendor ships to.
                flow = "site" if order.picking_type_id.code == "dropship" else "warehouse"
            elif material.purchase_state == "stock":
                flow = "stock"
            else:
                flow = "undecided"
            material.supply_flow = flow

    def _lines_from_warehouse_stock(self):
        """The lines that can still be taken from the warehouse stock: goods
        with a quantity that are neither ordered nor on a delivery yet."""
        return self.filtered(
            lambda line: line.product_id
            and line.product_id.type == "consu"
            and line.quantity > 0
            and line.purchase_state in ("to_order", "stock")
            and not line._tectora_live_stock_move()
            and not line._order_list_covers()
        )

    def action_deliver_from_warehouse(self):
        """The selected materials come straight from the warehouse stock: per
        roof project they are put on its open outgoing delivery to the site
        (a new one when there is none), one move per product for what the
        lines need. The delivery is confirmed and reserves the stock; the
        lines are no longer to order."""
        lines = self._lines_from_warehouse_stock()
        if not lines:
            raise UserError(self.env._(
                "Niets om uit het magazijn te leveren: de gekozen producten "
                "zijn al besteld of staan al op een levering."
            ))
        not_stocked = lines.product_id.filtered(lambda p: not p.is_storable)
        if not_stocked:
            raise UserError(self.env._(
                "Enkel producten met voorraad kunnen uit het magazijn komen: %s.",
                ", ".join(not_stocked.mapped("display_name")),
            ))
        Picking = self.env["stock.picking"]
        Move = self.env["stock.move"]
        Route = self.env["tectora.logistics.route"]
        pickings = Picking
        for roof in lines.project_id:
            roof_lines = lines.filtered(lambda line: line.project_id == roof)
            picking = Picking._tectora_site_picking(roof=roof)
            pickings |= picking
            # Shown under "Uit voorraad" on the purchase board from now on.
            route = Route.search([
                ("delivery_type", "=", "stock"),
                ("company_id", "in", (False, picking.company_id.id)),
            ], limit=1)
            moves = Move
            for product in roof_lines.product_id.sorted(lambda p: p.display_name or ""):
                product_lines = roof_lines.filtered(lambda line: line.product_id == product)
                move = Move.create({
                    "picking_id": picking.id,
                    "product_id": product.id,
                    "product_uom_qty": product.uom_id.round(
                        sum(line._quantity_in_product_uom() for line in product_lines)
                    ),
                    "uom_id": product.uom_id.id,
                    "location_id": picking.location_id.id,
                    "location_dest_id": picking.location_dest_id.id,
                    "company_id": picking.company_id.id,
                })
                values = {"tectora_stock_move_id": move.id}
                if route:
                    values["logistics_route_id"] = route.id
                product_lines.write(values)
                moves |= move
            # Confirmed, so the warehouse sees it, and reserved from the
            # stock; not merged, so every material keeps its own move.
            moves._action_confirm(merge=False)
            moves._action_assign()
            roof.message_post(body=self.env._(
                "%(count)s product(en) uit het magazijn op levering %(picking)s.",
                count=len(moves), picking=picking._get_html_link(),
            ))
        return pickings._tectora_site_action()

    def _order_list_status(self, lines):
        """(state, quantity covered in this line's unit, detail text) of the
        order list's product lines for this material."""
        self.ensure_one()
        unit = self.product_uom_id or self.product_id.uom_id
        states, covered, details = [], 0.0, []
        for line in lines:
            if line.source == "ordered":
                purchase_line = line.purchase_line_id
                order = purchase_line.order_id
                if order.state in ("draft", "sent", "to approve"):
                    state = "rfq"
                elif purchase_line.uom_id.compare(purchase_line.qty_received, purchase_line.product_qty) >= 0:
                    state = "received"
                else:
                    state = "ordered"
                quantity, uom = line.quantity, line.uom_id
                detail = "%s (%s)" % (order.name, order.partner_id.display_name)
            elif line.source == "stock":
                move = line.move_id
                state = {
                    "done": "stock_done",
                    "assigned": "stock_reserved",
                }.get(move.state, "stock_waiting")
                quantity, uom = move.product_uom_qty, move.uom_id
                detail = move.picking_id.name or ""
            else:
                continue
            if uom and unit and uom != unit and uom._has_common_reference(unit):
                quantity = uom._compute_quantity(quantity, unit, round=False)
            states.append(state)
            covered += quantity
            if detail and detail not in details:
                details.append(detail)
        if states:
            state = min(states, key=STATE_RANK.get)
        elif lines:
            state = "to_order"
        else:
            state = "none"
        if states and unit and unit.compare(covered, self.quantity) < 0:
            details.insert(0, self.env._(
                "deels: %(covered)s van %(needed)s",
                covered=round(covered, 2), needed=round(self.quantity, 2),
            ))
        return state, covered, " · ".join(details)

    def _order_list_covers(self):
        """Whether the order list provides this material already (ordered or
        from the warehouse), whatever is still missing."""
        self.ensure_one()
        return self.order_list_state not in ("none", "to_order")

    # ------------------------------------------------- tectora_purchase status
    def _own_purchase_line(self):
        """The material list's own live purchase order line, if any."""
        self.ensure_one()
        line = self.purchase_line_id
        return line if line and line.state != "cancel" else line.browse()

    def _order_list_purchase_lines(self):
        """The live purchase order lines the order list made for this product."""
        self.ensure_one()
        return self.order_list_product_ids.filtered(
            lambda pl: pl.source == "ordered"
        ).purchase_line_id.sorted("id")

    @api.depends("purchase_line_id.order_id", "order_list_product_ids.purchase_line_id.order_id.state")
    def _compute_purchase_order_id(self):
        for material in self:
            material.purchase_order_id = (
                material._own_purchase_line() or material._order_list_purchase_lines()[:1]
            ).order_id

    @api.depends(
        "order_list_product_ids.purchase_line_id.order_id.state",
        "order_list_product_ids.purchase_line_id.product_qty",
        "order_list_product_ids.purchase_line_id.qty_received",
        "order_list_product_ids.move_id.state",
        "tectora_stock_move_id.state",
    )
    def _compute_purchase_state(self):
        super()._compute_purchase_state()
        for material in self:
            if material._own_purchase_line():
                continue
            states = []
            for line in material._order_list_purchase_lines():
                if line.order_id.state in ("draft", "sent", "to approve"):
                    states.append("rfq")
                elif line.uom_id.compare(line.qty_received, line.product_qty) >= 0:
                    states.append("received")
                else:
                    states.append("ordered")
            if states:
                # Ordered in two goes: the step that is still behind.
                material.purchase_state = min(states, key=PURCHASE_RANK.get)
            elif (
                any(pl.source == "stock" for pl in material.order_list_product_ids)
                or material._tectora_live_stock_move()
            ):
                material.purchase_state = "stock"
