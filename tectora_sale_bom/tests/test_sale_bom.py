# -*- coding: utf-8 -*-
from odoo import Command
from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSaleBom(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        env = cls.env
        m2 = env.ref("uom.product_uom_square_meter")
        unit = env.ref("uom.product_uom_unit")
        Product = env["product.product"]
        cls.roofing = Product.create({
            "name": "Dakbedekking EPDM", "type": "service", "uom_id": m2.id,
            "list_price": 50.0,
        })
        cls.epdm = Product.create({
            "name": "EPDM 1,5 mm", "type": "consu", "uom_id": m2.id,
            "standard_price": 10.0,
        })
        cls.glue = Product.create({
            "name": "Lijm", "type": "consu", "uom_id": unit.id, "standard_price": 2.0,
        })
        cls.primer = Product.create({
            "name": "Primer", "type": "consu", "uom_id": unit.id, "standard_price": 5.0,
        })
        cls.container = Product.create({
            "name": "Container", "type": "consu", "uom_id": unit.id,
            "standard_price": 200.0,
        })
        # The shipped demo set: keyed, sequence 0, 10 m2 per BoM.
        cls.demo_bom = env["mrp.bom"].create({
            "product_tmpl_id": cls.roofing.product_tmpl_id.id,
            "product_qty": 10.0,
            "uom_id": m2.id,
            "type": "phantom",
            "sequence": 0,
            "code": "Demo",
            "tectora_bom_key": "demo:TEST",
            "bom_line_ids": [
                Command.create({"product_id": cls.epdm.id, "product_qty": 11.0}),
                Command.create({"product_id": cls.glue.id, "product_qty": 2.0}),
            ],
        })
        cls.partner = env["res.partner"].create({"name": "Klant stuklijst"})
        cls.order = env["sale.order"].create({
            "partner_id": cls.partner.id,
            "order_line": [Command.create({
                "product_id": cls.roofing.id,
                "product_uom_qty": 100.0,
                "price_unit": 50.0,
            })],
        })
        cls.line = cls.order.order_line

    def open_dialog(self, line=None):
        line = line or self.line
        action = line.action_open_tectora_sale_bom()
        Model = self.env["tectora.sale.bom"].with_context(**action.get("context", {}))
        if action.get("res_id"):
            return Form(Model.browse(action["res_id"]), view=action["views"][0][0])
        return Form(Model, view=action["views"][0][0])

    def make_custom(self):
        """Open the dialog, add a primer (0.1 per m2) and a fixed container."""
        with self.open_dialog() as form:
            with form.line_ids.new() as component:
                component.product_id = self.primer
                component.quantity = 0.1
            with form.line_ids.new() as component:
                component.product_id = self.container
                component.quantity = 1.0
                component.fixed_quantity = True
        return self.line.tectora_sale_bom_id

    def materials(self):
        return {
            material.product_id: material.quantity
            for material in self.env["tectora.roof.material"].search(
                [("sale_order_id", "=", self.order.id)]
            )
        }

    def test_dialog_starts_from_default_bom(self):
        form = self.open_dialog()
        self.assertEqual(form.source_bom_id, self.demo_bom)
        self.assertEqual(len(form.line_ids), 2)
        epdm = form.line_ids.edit(0)
        self.assertAlmostEqual(epdm.quantity, 1.1, msg="per m2 of the sold product")
        self.assertAlmostEqual(epdm.total_quantity, 110.0)
        self.assertAlmostEqual(epdm.unit_cost, 10.0)
        epdm.save()
        # 1.1 x 10 + 0.2 x 2 = 11.4 per m2; the margin keeps the line's price.
        self.assertAlmostEqual(form.cost_per_unit, 11.4)
        self.assertAlmostEqual(form.price_computed, 50.0, places=2)
        self.assertFalse(form.price_differs)

    def test_closing_the_dialog_stores_nothing(self):
        self.line.action_open_tectora_sale_bom()
        self.assertFalse(self.env["tectora.sale.bom"].search([("sale_line_id", "=", self.line.id)]))
        self.assertFalse(self.line.tectora_has_sale_bom)

    def test_pieces_are_rounded_up(self):
        """A component counted in pieces is needed in whole ones, also
        without hercalculatie; a measure (m²) stays as it is."""
        self.line.product_uom_qty = 7.0
        self.order.action_confirm()
        materials = self.materials()
        self.assertAlmostEqual(materials[self.epdm], 7.7)
        self.assertEqual(materials[self.glue], 2.0, "1,4 stuks → 2")

    def test_custom_bom_replaces_product_bom_in_material_list(self):
        custom = self.make_custom()
        self.assertTrue(self.line.tectora_has_sale_bom)
        # The fixed container counts once, spread over the 100 m2.
        self.assertAlmostEqual(custom.cost_total, 1140.0 + 50.0 + 200.0)
        self.assertAlmostEqual(custom.cost_per_unit, 11.4 + 0.5 + 2.0)
        self.order.action_confirm()
        materials = self.materials()
        self.assertAlmostEqual(materials[self.epdm], 110.0)
        self.assertAlmostEqual(materials[self.glue], 20.0)
        self.assertAlmostEqual(materials[self.primer], 10.0)
        self.assertAlmostEqual(materials[self.container], 1.0)

    def test_material_list_has_one_line_per_product(self):
        """Several order lines needing the same material, and a credit line
        taking some back, give one material line per product."""
        self.order.write({"order_line": [
            Command.create({"product_id": self.roofing.id, "product_uom_qty": 40.0,
                            "price_unit": 50.0}),
            Command.create({"product_id": self.roofing.id, "product_uom_qty": -10.0,
                            "price_unit": 50.0}),
        ]})
        self.order.action_confirm()
        lines = self.env["tectora.roof.material"].search([("sale_order_id", "=", self.order.id)])
        self.assertEqual(len(lines), 2, "EPDM and glue, once each")
        self.assertEqual(len(lines.product_id), 2)
        materials = self.materials()
        # (100 + 40 - 10) m2 x 1,1 m2 EPDM and x 0,2 glue per m2
        self.assertAlmostEqual(materials[self.epdm], 143.0)
        self.assertAlmostEqual(materials[self.glue], 26.0)
        self.assertFalse(lines.sale_order_line_id, "from several order lines")

    def test_change_after_confirmation_rebuilds_material_list(self):
        self.order.action_confirm()
        self.assertNotIn(self.primer, self.materials())
        self.make_custom()
        self.assertAlmostEqual(self.materials()[self.primer], 10.0)
        self.line.tectora_sale_bom_id.action_reset()
        self.assertFalse(self.line.tectora_has_sale_bom)
        self.assertNotIn(self.primer, self.materials())
        self.assertAlmostEqual(self.materials()[self.epdm], 110.0)

    def test_apply_price(self):
        custom = self.make_custom()
        self.assertTrue(custom.price_differs)
        custom.action_save_apply_price()
        self.assertAlmostEqual(self.line.price_unit, custom.price_computed, places=2)
        self.assertFalse(custom.price_differs)

    def test_save_as_default_goes_ahead_of_shipped_set(self):
        custom = self.make_custom()
        custom.action_save_as_default()
        saved = custom.source_bom_id
        self.assertNotEqual(saved, self.demo_bom, "the keyed demo BoM is not overwritten")
        self.assertFalse(saved.tectora_bom_key)
        self.assertEqual(saved.code, "Op maat")
        self.assertLess(saved.sequence, self.demo_bom.sequence)
        self.assertEqual(len(self.demo_bom.bom_line_ids), 2)
        found = self.order._tectora_find_boms(self.roofing)[self.roofing]
        self.assertEqual(found, saved, "the saved BoM is the default now")
        by_product = {line.product_id: line for line in saved.bom_line_ids}
        self.assertAlmostEqual(by_product[self.epdm].product_qty, 1.1)
        self.assertTrue(by_product[self.container].tectora_fixed_qty)

        # A second save updates the same BoM instead of piling up new ones.
        custom.line_ids.filtered(lambda l: l.product_id == self.primer).quantity = 0.2
        custom.action_save_as_default()
        self.assertEqual(custom.source_bom_id, saved)
        self.assertEqual(
            self.env["mrp.bom"].search_count([("product_tmpl_id", "=", self.roofing.product_tmpl_id.id)]),
            2,
        )
        self.assertAlmostEqual(
            saved.bom_line_ids.filtered(lambda l: l.product_id == self.primer).product_qty, 0.2
        )

    def test_new_quotation_starts_from_saved_default(self):
        self.make_custom().action_save_as_default()
        order = self.env["sale.order"].create({
            "partner_id": self.partner.id,
            "order_line": [Command.create({"product_id": self.roofing.id, "product_uom_qty": 20.0})],
        })
        order.action_confirm()
        materials = {
            m.product_id: m.quantity
            for m in self.env["tectora.roof.material"].search([("sale_order_id", "=", order.id)])
        }
        # Fixed on the product's BoM too: one container, not twenty.
        self.assertAlmostEqual(materials[self.container], 1.0)
        self.assertAlmostEqual(materials[self.primer], 2.0)
        self.assertAlmostEqual(materials[self.epdm], 22.0)

    def test_product_without_bom_starts_empty(self):
        labour = self.env["product.product"].create({"name": "Werfinrichting", "type": "service"})
        line = self.env["sale.order.line"].create({
            "order_id": self.order.id, "product_id": labour.id, "product_uom_qty": 1.0,
        })
        with self.open_dialog(line) as form:
            self.assertFalse(form.source_bom_id)
            self.assertEqual(len(form.line_ids), 0)
            with form.line_ids.new() as component:
                component.product_id = self.container
        self.order.action_confirm()
        self.assertAlmostEqual(self.materials()[self.container], 1.0)

    def test_copy_keeps_custom_bom(self):
        self.make_custom()
        copy = self.order.copy()
        copied = copy.order_line.tectora_sale_bom_id
        self.assertTrue(copied)
        self.assertNotEqual(copied, self.line.tectora_sale_bom_id)
        self.assertEqual(len(copied.line_ids), 4)

    def test_cancelled_order_is_read_only(self):
        custom = self.make_custom()
        self.order._action_cancel()
        with self.assertRaises(UserError):
            custom.line_ids[:1].quantity = 5.0

    def test_recalculation_turns_area_into_pieces(self):
        """A component with hercalculatie is counted in m² on the bill of
        materials and comes out in pieces: 1 m² of board per m² of roof,
        boards of 1 m × 0,5 m, 100 m² sold = 200 boards."""
        board = self.env["product.product"].create({
            "name": "Isolatieplaat 1000x500", "type": "consu",
            "uom_id": self.env.ref("uom.product_uom_unit").id,
            "standard_price": 6.0,
            "tectora_recalc": True, "tectora_recalc_uom": "m2",
            "tectora_length": 1.0, "tectora_width": 0.5,
        })
        self.demo_bom.bom_line_ids = [
            Command.create({"product_id": board.id, "product_qty": 10.0}),
        ]
        template = board.product_tmpl_id
        self.assertAlmostEqual(template.tectora_recalc_size, 0.5)
        self.assertEqual(template._tectora_recalculate(10.0), 20.0)
        self.assertEqual(template._tectora_recalculate(10.1), 21.0, "rounded up")
        # Per metre: a profile of 3 m, 10 m needed = 4 profiles.
        template.write({"tectora_recalc_uom": "m", "tectora_length": 3.0})
        self.assertAlmostEqual(template.tectora_recalc_size, 3.0)
        self.assertEqual(template._tectora_recalculate(10.0), 4.0)
        template.write({"tectora_recalc_uom": "m2", "tectora_length": 1.0})
        # The bill of materials says how the m² become boards.
        bom_line = self.demo_bom.bom_line_ids.filtered(lambda l: l.product_id == board)
        self.assertIn("÷", bom_line.tectora_recalc_info)
        self.assertIn("20", bom_line.tectora_recalc_info)
        self.assertFalse(self.demo_bom.bom_line_ids.filtered(
            lambda l: l.product_id == self.glue).tectora_recalc_info)
        # 100 m² of boards of 0,72 m²: 138,89, so 139 on the material list.
        template.write({"tectora_length": 1.2, "tectora_width": 0.6})
        self.assertEqual(template._tectora_recalculate(100.0), 139.0)
        self.assertIn("139", template._tectora_recalc_explanation(100.0, rounded=True))
        template.write({"tectora_length": 1.0, "tectora_width": 0.5})
        self.order.action_confirm()
        self.assertEqual(self.materials()[board], 200.0)
        # In the dialog: 1 m² per m² of roof, 100 m² = 200 boards of 6 each,
        # no extra margin as the board has no safety margin.
        form = self.open_dialog()
        component = form.line_ids.edit(2)
        self.assertAlmostEqual(component.unit_cost, 6.0, msg="the cost of one board")
        self.assertEqual(component.extra_margin, 0.0)
        self.assertEqual(component.pieces, 200.0)
        self.assertAlmostEqual(component.cost_subtotal, 1200.0, msg="pieces × cost per piece")
        self.assertIn("200 stuks", component.tectora_recalc_info)

    def test_recalculation_unit_and_safety_margin(self):
        """A component with hercalculatie is counted in its Reken-UoM on the
        bill of materials, whatever unit it is bought in, and the safety
        margin is added before the metres become rolls: 1 m per m² of roof,
        rolls of 25 m, 100 m² sold = 100 m = 4 rolls; with 5 % = 105 m = 5
        rolls."""
        metre = self.env.ref("uom.product_uom_meter")
        roll = self.env["product.product"].create({
            "name": "Rol met draad", "type": "consu",
            "uom_id": self.env.ref("uom.product_uom_unit").id,
            "standard_price": 420.0,
            "tectora_recalc": True, "tectora_recalc_uom": "m", "tectora_length_mm": 25000.0,
        })
        self.demo_bom.bom_line_ids = [
            Command.create({"product_id": roll.id, "product_qty": 10.0}),
        ]
        bom_line = self.demo_bom.bom_line_ids.filtered(lambda l: l.product_id == roll)
        self.assertEqual(bom_line.uom_id, metre, "the line is in the Reken-UoM")
        template = roll.product_tmpl_id
        self.assertEqual(template._tectora_recalculate(100.0), 4.0)
        self.assertNotIn("%", bom_line.tectora_recalc_info)

        roll.tectora_recalc_margin = 5.0
        self.assertEqual(template._tectora_recalculate(100.0), 5.0)
        self.assertAlmostEqual(template._tectora_recalc_pieces(100.0), 4.2)
        self.assertIn("5 %", bom_line.tectora_recalc_info)
        self.assertIn("10,50", bom_line.tectora_recalc_info.replace(".", ","))
        self.order.action_confirm()
        self.assertEqual(self.materials()[roll], 5.0)

        # In the dialog: in metres, the extra margin starts at the product's
        # safety margin, 100 m + 5 % = 105 m = 5 rolls of 420.
        form = self.open_dialog()
        component = form.line_ids.edit(2)
        self.assertEqual(component.product_uom_id, metre)
        self.assertAlmostEqual(component.unit_cost, 420.0, msg="the cost of one roll")
        self.assertEqual(component.extra_margin, 5.0)
        self.assertEqual(component.pieces, 5.0)
        self.assertAlmostEqual(component.cost_subtotal, 2100.0)
        # Without the margin on this line: 4 rolls, here and on the
        # material list.
        component.extra_margin = 0.0
        self.assertEqual(component.pieces, 4.0)
        self.assertAlmostEqual(component.cost_subtotal, 1680.0)
        component.save()
        form.save()
        self.assertEqual(self.materials()[roll], 4.0)

        # Another Reken-UoM moves the lines along.
        template.write({"tectora_recalc_uom": "m2", "tectora_width_mm": 1000.0})
        self.assertEqual(bom_line.uom_id, self.env.ref("uom.product_uom_square_meter"))
        with self.assertRaises(ValidationError):
            roll.tectora_recalc_margin = -1.0

    def test_bom_overview_costs_the_pieces(self):
        """The bill of materials overview costs a component with
        hercalculatie per piece it needs: 1 m of a 3 m profile at 46,13 a
        piece is a third of a piece, 15,38 (not 1 m read as 1000 pieces)."""
        metre = self.env.ref("uom.product_uom_meter")
        unit = self.env.ref("uom.product_uom_unit")
        Product = self.env["product.product"]
        edge = Product.create({
            "name": "Leveren en plaatsen kraal", "type": "service", "uom_id": metre.id,
        })
        profile = Product.create({
            "name": "Basisprofiel 3m", "type": "consu", "uom_id": unit.id,
            "standard_price": 46.13,
            "tectora_recalc": True, "tectora_recalc_uom": "m", "tectora_length_mm": 3000.0,
        })
        screw = Product.create({
            "name": "Schroef", "type": "consu", "uom_id": unit.id, "standard_price": 0.02,
        })
        bom = self.env["mrp.bom"].create({
            "product_tmpl_id": edge.product_tmpl_id.id,
            "product_qty": 1.0,
            "uom_id": metre.id,
            "bom_line_ids": [
                Command.create({"product_id": profile.id, "product_qty": 1.0}),
                Command.create({"product_id": screw.id, "product_qty": 4.0}),
            ],
        })
        self.assertEqual(bom.bom_line_ids[0].uom_id, metre)
        Report = self.env["report.mrp.report_bom_structure"]
        lines = Report._get_report_data(bom.id, searchQty=1)["lines"]
        costs = {c["product_id"]: c["bom_cost"] for c in lines["components"]}
        self.assertAlmostEqual(costs[profile.id], 15.38, places=2)
        self.assertAlmostEqual(costs[screw.id], 0.08, places=2)
        self.assertAlmostEqual(lines["bom_cost"], 15.46, places=2)
        # 6 m sold: two pieces; with 5 % safety margin 6,3 m = 2,1 pieces.
        lines = Report._get_report_data(bom.id, searchQty=6)["lines"]
        self.assertAlmostEqual(lines["components"][0]["bom_cost"], 92.26, places=2)
        # "Prijs berekenen uit stuklijst" on the product: the same cost.
        edge.button_bom_cost()
        self.assertAlmostEqual(edge.standard_price, 15.46, places=2)
        # A bill of materials for 10 m: still per metre sold.
        bom.product_qty = 10.0
        bom.bom_line_ids[0].product_qty = 10.0
        bom.bom_line_ids[1].product_qty = 40.0
        edge.button_bom_cost()
        self.assertAlmostEqual(edge.standard_price, 15.46, places=2)
        bom.product_qty = 1.0
        bom.bom_line_ids[0].product_qty = 1.0
        bom.bom_line_ids[1].product_qty = 4.0

        profile.tectora_recalc_margin = 5.0
        lines = Report._get_report_data(bom.id, searchQty=6)["lines"]
        self.assertAlmostEqual(lines["components"][0]["bom_cost"], 96.87, places=2)
        edge.button_bom_cost()
        self.assertAlmostEqual(edge.standard_price, 16.23, places=2)
        # A stocked product with the same bill of materials: the standard
        # lookup, the same cost.
        goods = Product.create({"name": "Kraal als goed", "type": "consu", "uom_id": metre.id})
        bom.copy({"product_tmpl_id": goods.product_tmpl_id.id})
        goods.button_bom_cost()
        self.assertAlmostEqual(goods.standard_price, 16.23, places=2)
