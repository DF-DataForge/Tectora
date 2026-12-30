# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError

DELIVERY_FLOWS = [
    ("site", "Rechtstreeks op de werf"),
    ("warehouse", "Levering aan magazijn"),
]


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    tectora_order_line_id = fields.Many2one(
        "tectora.project.order.line", string="Bestellijst-onderdeel",
        index="btree_not_null", copy=False,
        domain="[('project_id', '=', project_id)]",
    )

    # --- where the vendor ships to ------------------------------------------
    tectora_delivery_flow = fields.Selection(
        DELIVERY_FLOWS,
        string="Levering",
        compute="_compute_tectora_delivery_flow",
        store=True,
        index=True,
        help="Rechtstreeks op de werf: de leverancier levert op de werf "
        "(dropship), er komt niets in het magazijn. Levering aan magazijn: "
        "de order wordt in het magazijn ontvangen en gaat daarna met een "
        "uitgaande levering naar de werf.",
    )
    tectora_to_forward = fields.Boolean(
        string="Nog naar de werf klaar te zetten",
        compute="_compute_tectora_forwarding",
        search="_search_tectora_to_forward",
        help="Er is materiaal van een project besteld (of al ontvangen) in "
        "het magazijn dat nog niet op een uitgaande levering naar de werf "
        "staat.",
    )
    tectora_site_picking_ids = fields.Many2many(
        "stock.picking", string="Leveringen naar de werf",
        compute="_compute_tectora_forwarding",
    )
    tectora_site_picking_count = fields.Integer(
        string="# Leveringen naar de werf", compute="_compute_tectora_forwarding"
    )

    @api.depends("picking_type_id.code")
    def _compute_tectora_delivery_flow(self):
        for order in self:
            order.tectora_delivery_flow = (
                "site" if order.picking_type_id.code == "dropship" else "warehouse"
            )

    def _tectora_site_moves(self):
        """The outgoing moves that forward what these orders received to the
        site (returns of such a delivery are not outgoing)."""
        if not self.order_line.ids:
            return self.env["stock.move"]
        return self.env["stock.move"].search([
            ("tectora_purchase_line_id", "in", self.order_line.ids),
            ("state", "!=", "cancel"),
        ]).filtered(lambda move: move.picking_type_id.code == "outgoing")

    def _tectora_lines_to_forward(self):
        """``[(purchase line, roof project, quantity)]``: what was ordered
        to the warehouse for a project (received or not) and is not on an
        outgoing delivery to its site yet, in the product's unit. Lines
        without a project stay in the warehouse."""
        result = []
        for order in self:
            if order.tectora_delivery_flow != "warehouse" or order.state not in ("purchase", "done"):
                continue
            moves = order._tectora_site_moves()
            for line in order.order_line:
                product = line.product_id
                if line.display_type or not product or product.type != "consu":
                    continue
                roof = line.tectora_roof_project_id or order.project_id.roof_project_id
                if not roof:
                    continue
                unit = product.uom_id
                # The delivery can be prepared when ordering: it then waits
                # for the receipt. Received beyond the order goes along too.
                received = line.uom_id._compute_quantity(
                    max(line.product_qty, line.qty_received), unit
                )
                forwarded = sum(
                    move.uom_id._compute_quantity(move.product_uom_qty, unit)
                    for move in moves if move.tectora_purchase_line_id == line
                )
                rest = unit.round(received - forwarded)
                if unit.compare(rest, 0.0) > 0:
                    result.append((line, roof, rest))
        return result

    @api.depends("order_line.qty_received", "order_line.product_qty", "state", "picking_type_id")
    def _compute_tectora_forwarding(self):
        for order in self:
            pickings = order._tectora_site_moves().picking_id
            order.tectora_site_picking_ids = pickings
            order.tectora_site_picking_count = len(pickings)
            order.tectora_to_forward = bool(order._tectora_lines_to_forward())

    def _search_tectora_to_forward(self, operator, value):
        if operator not in ("=", "!=", "in", "not in"):
            raise UserError(self.env._("Deze zoekbewerking wordt niet ondersteund."))
        values = value if isinstance(value, (list, tuple, set)) else [value]
        positive = any(values)
        if operator in ("!=", "not in"):
            positive = not positive
        orders = self.search([
            ("tectora_delivery_flow", "=", "warehouse"),
            ("state", "in", ("purchase", "done")),
        ]).filtered("tectora_to_forward")
        return [("id", "in" if positive else "not in", orders.ids)]

    def action_tectora_deliver_to_site(self):
        """What these orders bring to the warehouse goes on to the site: per
        roof project it is put on the project's open outgoing delivery (a new
        one when there is none), from the warehouse that receives it. Before
        the receipt the delivery waits for the stock; a second click takes
        only what was added to the order since."""
        to_forward = self._tectora_lines_to_forward()
        if not to_forward:
            raise UserError(self.env._(
                "Er is niets om naar de werf te leveren: van een bevestigde "
                "order met levering aan het magazijn gaat mee wat voor een "
                "project besteld is en nog niet op een uitgaande levering staat."
            ))
        Picking = self.env["stock.picking"]
        Move = self.env["stock.move"]
        pickings = {}
        moves = Move
        for line, roof, quantity in to_forward:
            order = line.order_id
            warehouse = order.picking_type_id.warehouse_id
            key = (roof, warehouse)
            if key not in pickings:
                pickings[key] = Picking._tectora_site_picking(
                    roof=roof, company=order.company_id, warehouse=warehouse
                )
            picking = pickings[key]
            moves |= Move.create({
                "picking_id": picking.id,
                "product_id": line.product_id.id,
                "product_uom_qty": quantity,
                "uom_id": line.product_id.uom_id.id,
                "location_id": picking.location_id.id,
                "location_dest_id": picking.location_dest_id.id,
                "company_id": picking.company_id.id,
                "tectora_purchase_line_id": line.id,
            })
        # Confirmed and reserved; not merged, so every order line keeps its
        # own move and a later receipt is forwarded for what is new only.
        moves._action_confirm(merge=False)
        moves._action_assign()
        for order in moves.tectora_purchase_line_id.order_id:
            order_pickings = moves.filtered(
                lambda move: move.tectora_purchase_line_id.order_id == order
            ).picking_id
            order.message_post(body=self.env._(
                "Materiaal van deze order op levering naar de werf: %s.",
                ", ".join(order_pickings.mapped("name")),
            ))
        return moves.picking_id._tectora_site_action()

    def action_tectora_view_site_pickings(self):
        self.ensure_one()
        return self.tectora_site_picking_ids._tectora_site_action()

    def _tectora_add_order_list_lines(self, values_list):
        """Adds products of an order list part to this order and returns
        their order lines: on a request for quotation a product already on it
        gets the extra quantity, on a confirmed order a line of its own (so
        its receipt follows)."""
        self.ensure_one()
        PurchaseLine = self.env["purchase.order.line"]
        lines = PurchaseLine
        for values in values_list:
            line = PurchaseLine
            if self.state in ("draft", "sent", "to approve"):
                line = self.order_line.filtered(
                    lambda pl: not pl.display_type
                    and pl.product_id.id == values["product_id"]
                    and pl.uom_id.id == values.get("uom_id")
                )[:1]
            if line:
                line.product_qty += values["product_qty"]
            else:
                line = PurchaseLine.create(dict(values, order_id=self.id))
            lines |= line
        return lines

