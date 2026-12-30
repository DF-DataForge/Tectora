# -*- coding: utf-8 -*-
from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestOrderList(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Start from an empty configuration, as the module ships it.
        cls.env["tectora.order.list.template"].search([]).action_archive()
        cls.env["tectora.task.template"].search([]).action_archive()
        cls.env["tectora.project.phase"].search([]).action_archive()
        cls.supplier = cls.env["res.partner"].create({"name": "Dakmaterialen NV"})
        cls.other_supplier = cls.env["res.partner"].create({"name": "Isolatie BV"})
        Template = cls.env["tectora.order.list.template"]
        cls.part_order = Template.create({
            "name": "Dakbedekking", "sequence": 1, "order_action": "order",
            "partner_ids": [(6, 0, (cls.supplier | cls.other_supplier).ids)],
            "supplier_note": "Levertijd 2 weken",
        })
        cls.part_stock = Template.create({
            "name": "Isolatie", "sequence": 2, "order_action": "stock_first",
        })
        phase = cls.env["tectora.project.phase"].create({"name": "Voorbereiding"})
        cls.task_template = cls.env["tectora.task.template"].create({
            "name": "Alles besteld volgens de bestellijst",
            "phase_id": phase.id, "order_list_auto": True,
        })
        cls.product = cls.env["product.product"].create({
            "name": "EPDM", "is_storable": True, "purchase_ok": True,
        })

    def _project(self):
        return self.env["project.project"].create({"name": "Werf"})

    def test_new_project_gets_order_list(self):
        project = self._project()
        lines = project.tectora_order_line_ids
        self.assertEqual(lines.mapped("name"), ["Dakbedekking", "Isolatie"])
        first = lines[0]
        self.assertEqual(first.partner_id, self.supplier, "first suggested supplier by default")
        self.assertEqual(first.supplier_note, "Levertijd 2 weken")
        self.assertEqual(first.status, "todo")
        self.assertEqual(project.tectora_order_progress, 0)

    def test_order_list_task_follows_the_list(self):
        project = self._project()
        task = self.env["project.task"].search([
            ("project_id", "=", project.id), ("tectora_template_id", "=", self.task_template.id),
        ])
        lines = project.tectora_order_line_ids
        lines[0].checked = True
        self.assertNotEqual(task.state, "1_done")
        lines[1].checked = True
        self.assertEqual(task.state, "1_done")
        self.assertTrue(task.milestone_id.is_reached)
        lines[1].action_tectora_toggle_checked()
        self.assertNotEqual(task.state, "1_done")
        data = project._tectora_task_data(task)
        self.assertEqual(data["link"]["method"], "action_tectora_open_order_board")

    def test_purchase_from_line(self):
        project = self._project()
        line = project.tectora_order_line_ids[0]
        self.env["tectora.project.order.product"].create({
            "order_line_id": line.id, "product_id": self.product.id, "quantity": 5,
        })
        action = line.action_tectora_create_purchase()
        order = self.env["purchase.order"].browse(action["res_id"])
        self.assertEqual(order.project_id, project)
        self.assertEqual(order.partner_ref, "Werf", "the site's reference for the vendor")
        roof = self.env["tectora.roof.project"].create({"name": "Werf Heule", "project_id": project.id})
        self.assertEqual(roof._tectora_vendor_reference(), f"{roof.code} · Werf Heule")
        self.assertEqual(order.tectora_order_line_id, line)
        self.assertEqual(order.order_line.product_qty, 5)
        self.assertEqual(line.status, "rfq")
        self.assertTrue(line.order_date)
        order.button_confirm()
        line.invalidate_recordset(["status"])
        self.assertEqual(line.status, "ordered")

    def test_stock_first_orders_only_the_shortage(self):
        project = self._project()
        line = project.tectora_order_line_ids[1]
        line.partner_id = self.supplier
        self.env["stock.quant"]._update_available_quantity(
            self.product, self.env.ref("stock.stock_location_stock"), 3
        )
        self.env["tectora.project.order.product"].create({
            "order_line_id": line.id, "product_id": self.product.id, "quantity": 5,
        })
        self.assertEqual(line.product_line_ids.shortage_qty, 2)
        action = line.action_tectora_create_purchase()
        order = self.env["purchase.order"].browse(action["res_id"])
        self.assertEqual(order.order_line.product_qty, 2)

        line.product_line_ids.quantity = 2
        self.assertEqual(line.status, "rfq")
        order.button_cancel()
        line.invalidate_recordset(["status"])
        self.assertEqual(line.status, "stock")
        with self.assertRaises(UserError):
            line.action_tectora_create_purchase()

    def test_supplier_products_and_purchase_of_the_selection(self):
        project = self._project()
        line = project.tectora_order_line_ids[0]  # Dakmaterialen NV chosen
        Product = self.env["product.product"]
        membrane = Product.create({
            "name": "Dakmembraan", "purchase_ok": True,
            "seller_ids": [(0, 0, {"partner_id": self.supplier.id, "product_code": "DM-1"})],
        })
        gutter = Product.create({
            "name": "Dakgoot", "purchase_ok": True,
            "seller_ids": [(0, 0, {"partner_id": self.supplier.id})],
        })
        wool = Product.create({
            "name": "Rotswol", "purchase_ok": True,
            "seller_ids": [(0, 0, {"partner_id": self.other_supplier.id})],
        })
        self.env["tectora.project.order.product"].create({
            "order_line_id": line.id, "product_id": self.product.id, "quantity": 4,
        })
        # The project's material list: membrane twice (two order lines) and
        # the wool; not the gutter.
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        self.env["tectora.roof.material"].create([
            {"project_id": roof.id, "product_id": membrane.id, "quantity": 30.0},
            {"project_id": roof.id, "product_id": membrane.id, "quantity": 12.5},
            {"project_id": roof.id, "product_id": wool.id, "quantity": 8.0},
        ])

        items = {item["name"]: item for item in line.tectora_get_supplier_products()}
        self.assertEqual(set(items), {"EPDM", "Dakmembraan"},
                         "the supplier's products on the material list, and those on the part")
        self.assertTrue(items["EPDM"]["selected"])
        self.assertEqual(items["EPDM"]["quantity"], 4)
        self.assertFalse(items["Dakmembraan"]["selected"])
        self.assertEqual(items["Dakmembraan"]["code"], "DM-1")
        self.assertEqual(items["Dakmembraan"]["quantity"], 42.5, "what the material list needs")
        self.assertEqual(items["Dakmembraan"]["needed"], 42.5)

        action = line.action_tectora_create_purchase(products=[
            {"product_id": membrane.id, "quantity": 12},
            {"product_id": self.product.id, "quantity": 6},
        ])
        order = self.env["purchase.order"].browse(action["res_id"])
        self.assertEqual(
            {(pl.product_id, pl.product_qty) for pl in order.order_line},
            {(membrane, 12), (self.product, 6)},
            "the request for quotation holds the selected products only",
        )
        self.assertEqual(
            {(pl.product_id, pl.quantity) for pl in line.product_line_ids},
            {(membrane, 12), (self.product, 6)},
        )
        self.assertNotIn(gutter, line.product_line_ids.product_id)
        with self.assertRaises(UserError):
            line.action_tectora_create_purchase(products=[])

        # Beyond the material list: any purchasable product, the supplier's first.
        extra = line.tectora_search_extra_products("Dak")
        self.assertEqual(
            [item["name"] for item in extra][:2], ["Dakgoot", "Dakmembraan"],
            "the supplier's products first",
        )
        self.assertTrue(all(item["from_supplier"] for item in extra[:2]))
        action = line.action_tectora_create_purchase(products=[{"product_id": gutter.id, "quantity": 3}])
        order = self.env["purchase.order"].browse(action["res_id"])
        self.assertIn(gutter, order.order_line.product_id, "a product off the list can be ordered")

        # Without a chosen supplier: the products of the suggested ones.
        line.partner_id = False
        names = {item["name"] for item in line.tectora_get_supplier_products()}
        self.assertIn("Rotswol", names)

    def test_material_purchase_status_follows_order_list(self):
        """The material list's own purchase status and purchase order agree
        with what the order list ordered or delivers from the warehouse."""
        project = self._project()
        line = project.tectora_order_line_ids[0]
        screws = self.env["product.product"].create({
            "name": "Schroeven", "is_storable": True, "purchase_ok": True,
        })
        self.env["stock.quant"]._update_available_quantity(
            screws, self.env.ref("stock.stock_location_stock"), 10
        )
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        epdm_need, screws_need = self.env["tectora.roof.material"].create([
            {"project_id": roof.id, "product_id": self.product.id, "quantity": 5.0},
            {"project_id": roof.id, "product_id": screws.id, "quantity": 4.0},
        ])
        self.assertEqual(epdm_need.purchase_state, "to_order")
        self.assertFalse(epdm_need.purchase_order_id)

        action = line.action_tectora_create_purchase(
            products=[{"product_id": self.product.id, "quantity": 5}]
        )
        purchase = self.env["purchase.order"].browse(action["res_id"])
        line.action_tectora_deliver_from_stock([{"product_id": screws.id, "quantity": 4}])
        self.assertEqual(epdm_need.purchase_state, "rfq")
        self.assertEqual(epdm_need.purchase_order_id, purchase)
        self.assertEqual(screws_need.purchase_state, "stock")
        self.assertFalse(screws_need.purchase_order_id)
        self.assertFalse(
            (epdm_need | screws_need)._lines_to_order(),
            "the material list does not order a second time",
        )

        purchase.button_confirm()
        self.assertEqual(epdm_need.purchase_state, "ordered")
        receipt = purchase.picking_ids
        receipt.move_ids.quantity = 5
        receipt.button_validate()
        self.assertEqual(epdm_need.purchase_state, "received")

        # A purchase order of the material list itself goes first.
        own = self.env["purchase.order"].create({
            "partner_id": self.supplier.id,
            "order_line": [(0, 0, {"product_id": screws.id, "product_qty": 4})],
        })
        screws_need.purchase_line_id = own.order_line
        self.assertEqual(screws_need.purchase_state, "rfq")
        self.assertEqual(screws_need.purchase_order_id, own)

    def test_ordered_and_stock_products_are_set_apart(self):
        project = self._project()
        line = project.tectora_order_line_ids[0]  # Dakmaterialen NV chosen
        screws = self.env["product.product"].create({
            "name": "Schroeven", "is_storable": True, "purchase_ok": True,
        })
        stock = self.env.ref("stock.stock_location_stock")
        self.env["stock.quant"]._update_available_quantity(screws, stock, 10)
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        Material = self.env["tectora.roof.material"]
        epdm_need, screws_need = Material.create([
            {"project_id": roof.id, "product_id": self.product.id, "quantity": 5.0},
            {"project_id": roof.id, "product_id": screws.id, "quantity": 10.0},
        ])
        self.assertEqual(epdm_need.order_list_state, "none")

        # Ordered: set apart under its purchase order.
        action = line.action_tectora_create_purchase(
            products=[{"product_id": self.product.id, "quantity": 5}]
        )
        purchase = self.env["purchase.order"].browse(action["res_id"])
        data = line.tectora_get_supplier_products()
        self.assertNotIn(self.product.id, [item["id"] for item in data["items"]])
        self.assertEqual(len(data["ordered"]), 1)
        self.assertIn("Dakmaterialen NV", data["ordered"][0]["title"])
        self.assertEqual(data["ordered"][0]["reference"], purchase.name)
        self.assertEqual(data["ordered"][0]["lines"][0]["quantity"], 5)

        # From the warehouse: on an outgoing delivery that reserves the stock.
        line.action_tectora_deliver_from_stock([{"product_id": screws.id, "quantity": 4}])
        data = line.tectora_get_supplier_products()
        self.assertEqual(len(data["stock"]), 1)
        group = data["stock"][0]
        picking = self.env["stock.picking"].browse(group["id"])
        self.assertEqual(picking.picking_type_id.code, "outgoing")
        move = picking.move_ids
        self.assertEqual(move.product_id, screws)
        self.assertEqual(move.product_uom_qty, 4)
        self.assertEqual(move.state, "assigned", "the stock is reserved")
        self.assertEqual(screws.with_company(self.env.company).free_qty, 6)
        # A second delivery from stock goes on the same open delivery.
        line.action_tectora_deliver_from_stock([{"product_id": screws.id, "quantity": 2}])
        self.assertEqual(len(picking.move_ids), 2)

        # The material list follows the order list, per product.
        (epdm_need | screws_need).invalidate_recordset()
        self.assertEqual(epdm_need.order_list_state, "rfq")
        self.assertIn(purchase.name, epdm_need.order_list_info)
        self.assertEqual(screws_need.order_list_state, "stock_reserved")
        self.assertEqual(screws_need.order_list_covered_qty, 6.0)
        self.assertIn("deels: 6", screws_need.order_list_info)
        self.assertIn(picking.name, screws_need.order_list_info)
        purchase.button_confirm()
        epdm_need.invalidate_recordset()
        self.assertEqual(epdm_need.order_list_state, "ordered")
        service = self.env["product.product"].create({
            "name": "Kraanhuur", "type": "service", "purchase_ok": True,
        })
        with self.assertRaises(UserError, msg="only stocked products come from the warehouse"):
            line.action_tectora_deliver_from_stock([{"product_id": service.id, "quantity": 1}])

        # A cancelled order puts its products back on top.
        purchase.button_cancel()
        line.product_line_ids.invalidate_recordset(["source"])
        data = line.tectora_get_supplier_products()
        self.assertIn(self.product.id, [item["id"] for item in data["items"]])
        self.assertFalse(data["ordered"])

    def test_one_purchase_order_per_vendor_and_project(self):
        project = self._project()
        roofing, insulation = project.tectora_order_line_ids[:2]
        insulation.partner_id = self.supplier
        board = self.env["product.product"].create({"name": "Isolatieplaat", "purchase_ok": True})

        first = roofing.action_tectora_create_purchase(
            products=[{"product_id": self.product.id, "quantity": 5}]
        )
        second = insulation.action_tectora_create_purchase(
            products=[{"product_id": board.id, "quantity": 8}]
        )
        self.assertEqual(first["res_id"], second["res_id"], "one order for the vendor")
        order = self.env["purchase.order"].browse(first["res_id"])
        self.assertEqual(set(order.order_line.product_id.ids), {self.product.id, board.id})
        self.assertIn(insulation.name, order.origin)
        self.assertEqual(roofing.tectora_purchase_ids, order)
        self.assertEqual(insulation.tectora_purchase_ids, order)
        self.assertEqual(insulation.status, "rfq")

        # The same product again, on the request for quotation: added up.
        roofing.action_tectora_create_purchase(
            products=[{"product_id": self.product.id, "quantity": 2}]
        )
        epdm = order.order_line.filtered(lambda line: line.product_id == self.product)
        self.assertEqual(len(epdm), 1)
        self.assertEqual(epdm.product_qty, 7)

        # Confirmed: a line of its own, still on the same order.
        order.button_confirm()
        roofing.action_tectora_create_purchase(
            products=[{"product_id": self.product.id, "quantity": 1}]
        )
        self.assertEqual(len(order.order_line.filtered(lambda l: l.product_id == self.product)), 2)
        self.assertEqual(
            self.env["purchase.order"].search_count([("project_id", "=", project.id)]), 1
        )
        # Another vendor: an order of its own.
        insulation.partner_id = self.other_supplier
        other = insulation.action_tectora_create_purchase(
            products=[{"product_id": board.id, "quantity": 1}]
        )
        self.assertNotEqual(other["res_id"], order.id)

    def test_board_data_and_empty_configuration(self):
        project = self._project()
        data = project.tectora_get_order_list_data()
        self.assertEqual(data["total"], 2)
        self.assertEqual(
            [s["name"] for s in data["lines"][0]["suppliers"]], ["Dakmaterialen NV", "Isolatie BV"]
        )
        self.env["tectora.order.list.template"].search([]).action_archive()
        empty = self._project()
        data = empty.tectora_get_order_list_data()
        self.assertEqual(data["total"], 0)
        self.assertFalse(data["project"]["can_create"])

    def test_material_list_is_the_order_list(self):
        """Without parts set up, the block shows the material list per
        vendor of the product, with where its lines stand."""
        self.env["tectora.order.list.template"].search([]).action_archive()
        project = self._project()
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        Product = self.env["product.product"]
        membrane = Product.create({
            "name": "Membraan", "type": "consu",
            "seller_ids": [(0, 0, {"partner_id": self.supplier.id, "price": 5})],
        })
        loose = Product.create({"name": "Los", "type": "consu"})
        self.env["tectora.roof.material"].create([
            {"project_id": roof.id, "product_id": membrane.id, "quantity": 3},
            {"project_id": roof.id, "product_id": loose.id, "quantity": 1},
        ])
        data = project.tectora_get_order_list_data()
        self.assertEqual(data["total"], 0)
        materials = data["materials"]
        self.assertEqual(materials["total"], 2)
        self.assertEqual(materials["done"], 0)
        self.assertEqual(
            [(v["name"], v["count"]) for v in materials["vendors"]],
            [("Geen leverancier", 1), ("Dakmaterialen NV", 1)],
        )
        self.assertEqual(materials["vendors"][1]["states"][0]["key"], "to_order")

    def test_material_list_shows_every_product_once(self):
        """A product on several material lines is listed once, with the
        total quantity and the status that is still behind."""
        project = self._project()
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        membrane = self.env["product.product"].create({
            "name": "Membraan", "type": "consu",
            "seller_ids": [(0, 0, {"partner_id": self.supplier.id, "price": 5})],
        })
        self.env["tectora.roof.material"].create([
            {"project_id": roof.id, "product_id": membrane.id, "quantity": 3},
            {"project_id": roof.id, "product_id": membrane.id, "quantity": 2},
        ])
        materials = project.tectora_get_order_list_data()["materials"]
        self.assertEqual(materials["total"], 1)
        vendor, = materials["vendors"]
        self.assertEqual(vendor["name"], "Dakmaterialen NV")
        product, = vendor["products"]
        self.assertEqual(
            (product["id"], product["quantity"], product["state"]),
            (membrane.id, 5.0, "to_order"),
        )
        # "Openen": the same, one row per product.
        self.env.flush_all()
        action = project.action_tectora_open_order_products()
        row = self.env[action["res_model"]].search(action["domain"])
        self.assertEqual(len(row), 1)
        self.assertEqual(
            (row.product_id, row.vendor_id, row.quantity, row.purchase_state, row.line_count),
            (membrane, self.supplier, 5.0, "to_order", 2),
        )

    def test_order_products_at_another_vendor(self):
        """"Acties › Bij andere leverancier bestellen": the selected product
        is ordered at the chosen vendor and stands under it from then on."""
        project = self._project()
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        membrane = self.env["product.product"].create({
            "name": "Membraan", "type": "consu",
            "seller_ids": [(0, 0, {"partner_id": self.supplier.id, "price": 5})],
        })
        material = self.env["tectora.roof.material"].create({
            "project_id": roof.id, "product_id": membrane.id, "quantity": 3,
        })
        self.env.flush_all()
        Overview = self.env["tectora.order.product.overview"]
        row = Overview.search([("roof_project_id", "=", roof.id)])
        self.assertEqual(row.vendor_id, self.supplier)
        self.assertEqual(row.action_open_product()["res_id"], membrane.id)
        action = row.action_order_at_other_vendor()
        self.assertTrue(action["context"]["tectora_other_vendor"])
        wizard = self.env[action["res_model"]].with_context(**action["context"]).create({
            "vendor_id": self.other_supplier.id,
        })
        wizard.action_create_purchase_orders()
        self.assertEqual(material.purchase_order_id.partner_id, self.other_supplier)
        self.assertEqual(material.vendor_id, self.other_supplier)
        self.env.flush_all()
        Overview.invalidate_model()
        row = Overview.search([("roof_project_id", "=", roof.id)])
        self.assertEqual((row.vendor_id, row.purchase_state), (self.other_supplier, "rfq"))

    def test_products_straight_from_the_warehouse(self):
        """"Leveren vanuit magazijn" on the selected products: an outgoing
        delivery to the site, and the products are no longer to order."""
        project = self._project()
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        screws = self.env["product.product"].create({
            "name": "Schroeven", "is_storable": True,
            "seller_ids": [(0, 0, {"partner_id": self.supplier.id, "price": 1})],
        })
        self.env["stock.quant"]._update_available_quantity(
            screws, self.env.ref("stock.stock_location_stock"), 10
        )
        material = self.env["tectora.roof.material"].create({
            "project_id": roof.id, "product_id": screws.id, "quantity": 4,
        })
        self.env.flush_all()
        Overview = self.env["tectora.order.product.overview"]
        row = Overview.search([("roof_project_id", "=", roof.id)])
        self.assertEqual((row.supply_flow, row.logistics_state), ("undecided", "to_decide"))
        action = row.action_deliver_from_warehouse()
        picking = self.env["stock.picking"].browse(action["res_id"])
        self.assertEqual(picking.picking_type_code, "outgoing")
        self.assertEqual(picking.tectora_roof_project_id, roof)
        move = material.tectora_stock_move_id
        self.assertEqual((move.picking_id, move.product_uom_qty), (picking, 4))
        self.assertEqual(move.state, "assigned", "the stock is reserved")
        self.assertEqual((material.purchase_state, material.supply_flow), ("stock", "stock"))
        self.assertFalse(material._lines_to_order(), "not ordered any more")
        self.env.flush_all()
        Overview.invalidate_model()
        row = Overview.search([("roof_project_id", "=", roof.id)])
        self.assertEqual(
            (row.supply_flow, row.site_qty, row.logistics_state), ("stock", 4.0, "prepared")
        )
        with self.assertRaises(UserError, msg="already on a delivery"):
            row.action_deliver_from_warehouse()

    def test_warehouse_order_is_received_then_forwarded(self):
        """An order delivered to the warehouse: its delivery to the site can
        be prepared when ordering, and waits for the receipt."""
        project = self._project()
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        membrane = self.env["product.product"].create({
            "name": "Membraan", "is_storable": True, "purchase_ok": True,
        })
        order = self.env["purchase.order"].create({
            "partner_id": self.supplier.id, "project_id": project.id,
            "order_line": [(0, 0, {"product_id": membrane.id, "product_qty": 6})],
        })
        self.assertEqual(order.tectora_delivery_flow, "warehouse")
        self.assertFalse(order.tectora_to_forward, "not ordered yet")
        with self.assertRaises(UserError):
            order.action_tectora_deliver_to_site()
        order.button_confirm()
        order.invalidate_recordset()
        self.assertTrue(order.tectora_to_forward, "ordered: the delivery can be prepared")
        action = order.action_tectora_deliver_to_site()
        waiting = self.env["stock.picking"].browse(action["res_id"]).move_ids
        self.assertEqual(waiting.product_uom_qty, 6)
        self.assertNotEqual(waiting.state, "assigned", "waits for the receipt")
        order.picking_ids.button_validate()
        order.invalidate_recordset()
        self.assertEqual(order.order_line.qty_received, 6)
        self.assertFalse(order.tectora_to_forward, "already on its delivery")
        waiting._action_assign()
        picking = self.env["stock.picking"].browse(action["res_id"])
        move = picking.move_ids
        self.assertEqual(picking.picking_type_code, "outgoing")
        self.assertEqual(picking.tectora_roof_project_id, roof)
        self.assertEqual(
            (move.tectora_purchase_line_id, move.product_uom_qty, move.state),
            (order.order_line, 6, "assigned"),
        )
        with self.assertRaises(UserError, msg="nothing left to put on a delivery"):
            order.action_tectora_deliver_to_site()
        order.invalidate_recordset()
        self.assertFalse(order.tectora_to_forward, "everything received is on its way")
        self.assertEqual(order.tectora_site_picking_ids, picking)

    def test_add_products_to_the_order_list(self):
        """"Product toevoegen": the products are extra material lines and
        stand on the order list per product."""
        project = self._project()
        roof = self.env["tectora.roof.project"].create({"name": "Werf", "project_id": project.id})
        action = project.action_tectora_open_order_products()
        Overview = self.env[action["res_model"]].with_context(**action["context"])
        add = Overview.action_add_products()
        self.assertEqual(add["context"]["default_roof_project_id"], roof.id)
        wizard = self.env[add["res_model"]].with_context(**add["context"]).create({
            "line_ids": [(0, 0, {"product_id": self.product.id, "quantity": 7})],
        })
        wizard.action_add()
        material = roof.material_line_ids
        self.assertEqual((material.product_id, material.quantity, material.is_extra),
                         (self.product, 7, True))
        self.env.flush_all()
        row = Overview.search(action["domain"])
        self.assertEqual((row.product_id, row.quantity), (self.product, 7.0))

    def test_copy_does_not_build_a_second_list(self):
        project = self._project()
        copy = project.copy()
        self.assertFalse(copy.tectora_order_line_ids)
        copy.action_tectora_create_order_list()
        self.assertEqual(len(copy.tectora_order_line_ids), 2)
        copy.action_tectora_create_order_list()
        self.assertEqual(len(copy.tectora_order_line_ids), 2)
