# -*- coding: utf-8 -*-
"""The general notes (Algemene nota's) of a quotation, in blocks.

The blocks are kept centrally (Verkoop -> Configuratie -> Algemene nota's):
price agreements, execution, payment terms, warranty. On the Offerte tab of a
roof project each block is picked, then changed for that project; a block of
one's own can be added too. Together they are the last segment of the
quotation.
"""
from odoo import api, fields, models


class TectoraQuoteNote(models.Model):
    _name = "tectora.quote.note"
    _description = "Algemene nota (blok)"
    _order = "sequence, id"

    name = fields.Char(string="Titel", required=True)
    body = fields.Text(string="Tekst")
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    is_default = fields.Boolean(
        string="Standaard",
        help="Staat op elk nieuw dakproject; op de Offerte-tab te wijzigen "
        "of weg te halen.",
    )


class TectoraRoofProjectNote(models.Model):
    _name = "tectora.roof.project.note"
    _description = "Algemene nota van een dakproject (blok)"
    _order = "sequence, id"

    project_id = fields.Many2one(
        "tectora.roof.project", string="Dakproject", required=True,
        ondelete="cascade", index=True,
    )
    sequence = fields.Integer(default=10)
    template_id = fields.Many2one(
        "tectora.quote.note", string="Uit blok", ondelete="set null",
        help="Het centrale blok waaruit dit blok komt; leeg voor een eigen blok.",
    )
    name = fields.Char(string="Titel")
    body = fields.Text(string="Tekst")

    @api.model_create_multi
    def create(self, vals_list):
        notes = super().create(vals_list)
        notes._tectora_mirror()
        return notes

    def write(self, vals):
        result = super().write(vals)
        if {"name", "body", "sequence", "project_id"} & set(vals):
            self._tectora_mirror()
        return result

    def unlink(self):
        projects = self.project_id
        result = super().unlink()
        if not self.env.context.get("tectora_sync"):
            projects.exists()._tectora_mirror_to_order()
        return result

    def _tectora_mirror(self):
        """The open quotation follows the notes."""
        if not self.env.context.get("tectora_sync"):
            self.project_id._tectora_mirror_to_order()


class TectoraRoofProject(models.Model):
    _inherit = "tectora.roof.project"

    quote_note_ids = fields.One2many(
        "tectora.roof.project.note", "project_id", string="Algemene nota's (blokken)",
    )

    def _tectora_notes_text(self):
        """The blocks as one text: per block its title and text, a blank
        line between the blocks."""
        self.ensure_one()
        parts = []
        for note in self.quote_note_ids.sorted(lambda n: (n.sequence, n.id)):
            text = "\n".join(filter(None, [(note.name or "").strip(), (note.body or "").strip()]))
            if text:
                parts.append(text)
        return "\n\n".join(parts)

    @api.depends("quote_note_ids.sequence", "quote_note_ids.name", "quote_note_ids.body")
    def _compute_quote_notes(self):
        for project in self:
            project.quote_notes = project._tectora_notes_text() or False

    def _inverse_quote_notes(self):
        """A text written as a whole becomes one block of its own."""
        for project in self:
            text = (project.quote_notes or "").strip()
            if text == project._tectora_notes_text():
                continue
            project.quote_note_ids.unlink()
            if text:
                self.env["tectora.roof.project.note"].create({
                    "project_id": project.id, "body": text,
                })

    def _tectora_add_default_notes(self):
        """A new project starts with the central blocks marked Standaard."""
        defaults = self.env["tectora.quote.note"].search([("is_default", "=", True)])
        for project in self:
            if defaults and not project.quote_note_ids:
                project.tectora_builder_add_notes(defaults.ids)

    def tectora_builder_add_notes(self, template_ids):
        """Put the central blocks ``template_ids`` on the project, after the
        ones it has; a block it has already is not added twice."""
        self.ensure_one()
        have = self.quote_note_ids.template_id
        last = max(self.quote_note_ids.mapped("sequence") or [0])
        values = []
        for template in self.env["tectora.quote.note"].browse(template_ids).exists():
            if template in have:
                continue
            last += 10
            values.append({
                "project_id": self.id, "template_id": template.id, "sequence": last,
                "name": template.name, "body": template.body,
            })
        return self.env["tectora.roof.project.note"].create(values).ids

    def tectora_builder_add_own_note(self):
        """An empty block of the project's own, at the end."""
        self.ensure_one()
        last = max(self.quote_note_ids.mapped("sequence") or [0])
        return self.env["tectora.roof.project.note"].create({
            "project_id": self.id, "sequence": last + 10,
        }).id

    def _tectora_note_blocks(self):
        """For the Offerte tab: the project's blocks and the central ones
        that can still be added."""
        self.ensure_one()
        used = self.quote_note_ids.template_id
        return {
            "note_blocks": [
                {"id": note.id, "name": note.name or "", "body": note.body or "",
                 "own": not note.template_id}
                for note in self.quote_note_ids.sorted(lambda n: (n.sequence, n.id))
            ],
            "note_library": [
                {"id": template.id, "name": template.name}
                for template in self.env["tectora.quote.note"].search([])
                if template not in used
            ],
        }
