# -*- coding: utf-8 -*-
"""Extra items on the material list: added by hand from the list, on top of
what the order gives, and kept when the list is built again from the order."""
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestMaterialExtra(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        env = cls.env
        cls.metre = env.ref("uom.product_uom_meter")
        cls.partner = env["res.partner"].create({"name": "Klant"})
        cls.project = env["tectora.roof.project"].create({
            "name": "Werf", "partner_id": cls.partner.id,
        })
        Product = env["product.product"]
        cls.sold = Product.create({
            "name": "Dakrol", "type": "consu", "standard_price": 30, "list_price": 50,
        })
        cls.extra = Product.create({
            "name": "Lood", "type": "consu", "uom_id": cls.metre.id, "standard_price": 12.5,
        })
        cls.order = env["sale.order"].create({
            "partner_id": cls.partner.id,
            "roof_project_id": cls.project.id,
            "order_line": [(0, 0, {"product_id": cls.sold.id, "product_uom_qty": 4})],
        })

    def _materials(self):
        return self.env["tectora.roof.material"].search(
            [("project_id", "=", self.project.id)])

    def test_extra_line_from_the_list(self):
        """A line typed in the list of a project: its project from the
        list, the unit and the cost from the product."""
        self.order._tectora_generate_materials()
        generated = self._materials()
        self.assertEqual(generated.product_id, self.sold)
        self.assertFalse(generated.is_extra)

        action = self.project.action_view_materials()
        Material = self.env["tectora.roof.material"].with_context(**action["context"])
        with Form(Material, view="tectora_roof.view_tectora_roof_material_list") as line:
            line.product_id = self.extra
            line.quantity = 3
        extra = line.record
        self.assertEqual(extra.project_id, self.project)
        self.assertTrue(extra.is_extra)
        self.assertEqual(extra.product_uom_id, self.metre)
        self.assertAlmostEqual(extra.cost_subtotal, 37.5)
        self.assertFalse(extra.sale_order_id)

    def test_origin_of_a_material_line(self):
        """The pop-up of the list: the order lines a material comes from,
        and for an extra line that it was added by hand."""
        self.order.write({
            "order_line": [(0, 0, {"product_id": self.sold.id, "product_uom_qty": 2})],
        })
        self.order._tectora_generate_materials()
        generated = self._materials()
        self.assertEqual(generated.quantity, 6)
        origins = self.order._tectora_material_origins(self.sold)
        self.assertEqual([origin["quantity"] for origin in origins], [4, 2])
        self.assertEqual(generated.origin_html.count("<tr>"), 4)
        self.assertIn(self.order.name, generated.origin_html)
        action = generated.action_open_origin()
        self.assertEqual((action["res_id"], action["target"]), (generated.id, "new"))
        extra = self.env["tectora.roof.material"].create({
            "project_id": self.project.id, "product_id": self.extra.id, "quantity": 1,
        })
        self.assertIn("Met de hand toegevoegd", extra.origin_html)

    def test_extra_line_survives_the_order(self):
        """Building the list again replaces the lines of the order and
        leaves the extra ones, also one tied to that order."""
        Material = self.env["tectora.roof.material"]
        self.order._tectora_generate_materials()
        loose = Material.create({
            "project_id": self.project.id, "product_id": self.extra.id, "quantity": 3,
        })
        tied = Material.create({
            "project_id": self.project.id, "product_id": self.extra.id, "quantity": 1,
            "sale_order_id": self.order.id,
        })
        self.assertTrue(loose.is_extra and tied.is_extra)
        self.assertEqual(loose.product_uom_id, self.metre)

        self.order.order_line.product_uom_qty = 6
        self.order._tectora_generate_materials()
        self.assertTrue(loose.exists() and tied.exists())
        generated = self._materials() - loose - tied
        self.assertEqual(len(generated), 1)
        self.assertEqual(generated.quantity, 6)
        self.assertFalse(generated.is_extra)
