# -*- coding: utf-8 -*-
"""The general notes in blocks: kept centrally, picked per block on a roof
project, changed there, with blocks of one's own."""
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestQuoteNotes(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        Template = cls.env["tectora.quote.note"]
        Template.search([]).write({"is_default": False})
        cls.payment = Template.create({
            "name": "Betaling", "body": "30% voorschot bij bestelling.", "is_default": True,
        })
        cls.warranty = Template.create({"name": "Garantie", "body": "10 jaar op de dichting."})
        cls.project = cls.env["tectora.roof.project"].create({
            "name": "Nota's", "partner_id": cls.env["res.partner"].create({"name": "Klant"}).id,
        })

    def test_blocks(self):
        project = self.project
        # A new project starts with the blocks marked Standaard.
        self.assertEqual(project.quote_note_ids.template_id, self.payment)
        self.assertEqual(project.quote_notes, "Betaling\n30% voorschot bij bestelling.")
        data = project.tectora_get_quote_builder()
        self.assertEqual([b["name"] for b in data["note_blocks"]], ["Betaling"])
        self.assertEqual([t["id"] for t in data["note_library"]], [self.warranty.id])
        # Another block is picked (once), changed for this project only.
        project.tectora_builder_add_notes([self.warranty.id, self.payment.id])
        self.assertEqual(len(project.quote_note_ids), 2)
        block = project.quote_note_ids.filtered(lambda n: n.template_id == self.warranty)
        block.body = "20 jaar op de dichting."
        self.assertEqual(self.warranty.body, "10 jaar op de dichting.")
        # A block of one's own.
        own = self.env["tectora.roof.project.note"].browse(project.tectora_builder_add_own_note())
        own.write({"name": "Werfafspraken", "body": "Toegang via de tuin."})
        self.assertEqual(
            project.quote_notes,
            "Betaling\n30% voorschot bij bestelling.\n\n"
            "Garantie\n20 jaar op de dichting.\n\n"
            "Werfafspraken\nToegang via de tuin.",
        )
        self.assertTrue(project.tectora_get_quote_builder()["note_blocks"][-1]["own"])
        # A text written as a whole becomes one block of its own.
        project.quote_notes = "Alles in één tekst."
        self.assertEqual(project.quote_note_ids.mapped("body"), ["Alles in één tekst."])
        project.quote_note_ids.unlink()
        self.assertFalse(project.quote_notes)
