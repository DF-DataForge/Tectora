# -*- coding: utf-8 -*-
from datetime import datetime, time, timedelta

import pytz

from odoo import api, fields, models


class TectoraRoofProject(models.Model):
    _inherit = "tectora.roof.project"

    timer_ids = fields.One2many(
        "tectora.roof.timer", "project_id", string="Urenregistraties"
    )
    running_timer_id = fields.Many2one(
        "tectora.roof.timer", string="Lopende registratie",
        compute="_compute_running_timer_id",
    )
    timer_count = fields.Integer(compute="_compute_portal_totals")
    portal_hours = fields.Float(
        string="Geregistreerde uren", compute="_compute_portal_totals",
        help="Uren geregistreerd op het portaal, alle personen samen.",
    )
    execution_report_ids = fields.One2many(
        "tectora.roof.execution.report", "project_id", string="Uitvoeringsverslagen"
    )
    execution_report_count = fields.Integer(compute="_compute_portal_totals")

    def _tectora_site_photos(self):
        """The photos of the site (Werf tab), for the execution plan:
        [(field, label)] of the ones that are filled in."""
        self.ensure_one()
        return [
            (name, self._fields[name].string)
            for name in ("site_photo_top", "site_photo_facade", "site_photo_transport")
            if self[name]
        ]

    def _tectora_execution_plan(self):
        """The execution plan (uitvoeringsplan) for the crew: the quotation
        as it was made -- its chapters and the works to supply and place,
        with their quantities -- without prices. The general notes (price
        and payment agreements), down payments and conditional items left at
        0 stay out. Rows: {"type": "section" | "subsection" | "line" |
        "note", "name", "detail", "quantity", "uom"}."""
        self.ensure_one()
        order = self.sale_order_id
        rows = []
        for line in order.order_line.sorted(lambda l: (l.sequence, l.id)):
            if line.display_type in ("line_section", "line_subsection"):
                rows.append({
                    "type": "section" if line.display_type == "line_section" else "subsection",
                    "name": line.name or "", "detail": "", "quantity": 0.0, "uom": "",
                })
            elif line.display_type == "line_note":
                if line.tectora_segment != "notes" and (line.name or "").strip():
                    rows.append({"type": "note", "name": line.name, "detail": "",
                                 "quantity": 0.0, "uom": ""})
            elif line.product_id and not line.is_downpayment and line.product_uom_qty:
                # The line's own text first (it may have been reworded on the
                # quotation), the rest of it as detail.
                text = (line.name or line.product_id.display_name or "").strip()
                name, _sep, detail = text.partition("\n")
                rows.append({
                    "type": "line", "name": name, "detail": detail.strip(),
                    "quantity": line.product_uom_qty,
                    "uom": line.product_uom_id.name or "",
                })
        # A chapter without works under it says nothing to the crew.
        result = []
        for index, row in enumerate(rows):
            if row["type"] in ("section", "subsection"):
                following = rows[index + 1:]
                stop = ("section",) if row["type"] == "section" else ("section", "subsection")
                has_work = False
                for other in following:
                    if other["type"] in stop:
                        break
                    if other["type"] == "line":
                        has_work = True
                        break
                if not has_work:
                    continue
            result.append(row)
        return result

    @api.depends("timer_ids.state")
    def _compute_running_timer_id(self):
        for project in self:
            project.running_timer_id = project.timer_ids.filtered(
                lambda timer: timer.state == "running"
            ).sorted("start_datetime")[:1]

    @api.depends("timer_ids.registered_hours", "timer_ids.state", "execution_report_ids")
    def _compute_portal_totals(self):
        for project in self:
            done = project.timer_ids.filtered(lambda timer: timer.state == "done")
            project.timer_count = len(project.timer_ids)
            project.portal_hours = sum(done.mapped("registered_hours"))
            project.execution_report_count = len(project.execution_report_ids)

    # ----------------------------------------------------------------- portal
    @api.model
    def _tectora_portal_domain(self, partner):
        """The sites a person (contact) sees on the portal: every roof
        project they are planned on (a work block with them on it, starting
        within their planning horizon), plus -- for a ploeg member or
        ploegbaas -- the projects assigned to their team."""
        if not partner:
            return [("id", "=", False)]
        block_domain = [("partner_ids", "in", partner.ids)]
        horizon_end = partner._tectora_portal_horizon_end()
        if horizon_end:
            # Only blocks within the person's planning horizon reveal a site.
            block_domain.append(("start_datetime", "<", horizon_end))
        teams = self._tectora_portal_teams_of(partner)
        return [
            "|",
            ("planning_ids", "any", block_domain),
            ("team_id", "in", teams.ids),
        ]

    @api.model
    def _tectora_portal_teams_of(self, partner):
        """The ploegen ``partner`` is in: as a member, as ploegbaas, or --
        for a ploeg still made of employees -- through their employee."""
        Team = self.env["tectora.roof.team"].sudo()
        if not partner:
            return Team
        teams = Team.search([
            "|", ("partner_ids", "in", partner.ids),
            ("leader_partner_id", "in", partner.ids),
        ])
        employees = partner._tectora_employees()
        if employees:
            legacy = Team.search([
                "|", ("employee_ids", "in", employees.ids),
                ("leader_id", "in", employees.ids),
            ])
            teams |= legacy.filtered(lambda team: partner in team.member_partner_ids)
        return teams

    @api.model
    def _tectora_portal_day_bounds(self, moment, tz=None):
        """UTC bounds of the local calendar day ``moment`` falls in."""
        tz = tz or pytz.timezone(
            self.env.user.tz or self.env.company.partner_id.tz or "Europe/Brussels"
        )
        local = pytz.utc.localize(moment).astimezone(tz)
        day_start = tz.localize(datetime.combine(local.date(), time.min))
        day_end = day_start + timedelta(days=1)
        return (
            day_start.astimezone(pytz.utc).replace(tzinfo=None),
            day_end.astimezone(pytz.utc).replace(tzinfo=None),
        )

    def _tectora_portal_blocks_at(self, moment):
        """The work blocks of this project that touch the day of ``moment``."""
        self.ensure_one()
        start, end = self._tectora_portal_day_bounds(moment)
        return self.planning_ids.filtered(
            lambda block: block.start_datetime and block.end_datetime
            and block.start_datetime < end and block.end_datetime > start
        ).sorted("start_datetime")

    def _tectora_portal_block_at(self, moment):
        self.ensure_one()
        return self._tectora_portal_blocks_at(moment)[:1]

    def _tectora_portal_planned_partners(self, moment):
        """Who is planned on the site at ``moment``, as per the planner: the
        persons of that day's work block(s). Without a block that day, those
        of the closest block; without any block, the team."""
        self.ensure_one()
        blocks = self._tectora_portal_blocks_at(moment)
        if not blocks:
            candidates = self.planning_ids.filtered("start_datetime")
            if candidates:
                blocks = candidates.sorted(
                    key=lambda block: abs((block.start_datetime - moment).total_seconds())
                )[:1]
        partners = blocks.partner_ids
        if not partners and self.team_id:
            partners = self.team_id.member_partner_ids
        return partners.filtered("active")

    def _tectora_portal_visible_blocks(self, partner, moment=None):
        """The work blocks of this project shown on ``partner``'s portal:
        all of them, or those starting before the end of their planning
        horizon (1 week, 1 month)."""
        self.ensure_one()
        blocks = self.planning_ids
        horizon_end = partner._tectora_portal_horizon_end(moment) if partner else None
        if horizon_end:
            blocks = blocks.filtered(
                lambda block: block.start_datetime and block.start_datetime < horizon_end
            )
        return blocks.sorted("start_datetime")

    def _tectora_portal_next_block(self, moment=None, partner=None):
        self.ensure_one()
        moment = moment or fields.Datetime.now()
        blocks = (
            self._tectora_portal_visible_blocks(partner, moment)
            if partner else self.planning_ids
        )
        upcoming = blocks.filtered(
            lambda block: block.end_datetime and block.end_datetime >= moment
        ).sorted("start_datetime")
        return upcoming[:1]

    def _tectora_portal_hours_team(self, partner):
        """The ploeg whose hours-logging settings apply to ``partner`` on
        this site: the site's ploeg or that of today's work block when they
        are in it, else another ploeg of theirs, else the ploeg of today's
        block or of the site."""
        self.ensure_one()
        own = self._tectora_portal_teams_of(partner)
        block_team = self._tectora_portal_blocks_at(fields.Datetime.now()).team_id[:1]
        for team in (self.team_id, block_team):
            if team and team in own:
                return team
        return own[:1] or block_team or self.team_id

    def _tectora_portal_hours_policy(self, partner):
        """What ``partner`` may log on this site's portal, per their ploeg:

        * ``team``: register for the whole crew (the ploegleider, or anyone
          when the ploeg has no ploegbaas);
        * ``individual``: register their own hours;
        * ``timer`` / ``manual``: via start – stop and/or entered directly.

        Without a ploeg: start – stop for the crew, as before.
        """
        self.ensure_one()
        team = self._tectora_portal_hours_team(partner)
        if not team:
            return {"team": True, "individual": False, "timer": True, "manual": False,
                    "leader": self.env["res.partner"], "ploeg": team}
        leader = team._tectora_leader_partner()
        is_leader = not leader or leader == partner
        return {
            "team": bool(team.hours_by_leader and is_leader),
            "individual": bool(team.hours_individual),
            "timer": bool(team.hours_timer),
            "manual": bool(team.hours_manual),
            "leader": leader,
            "ploeg": team,
        }

    def _tectora_portal_crew(self):
        """Everyone planned on the site: on its work blocks or in its ploeg."""
        self.ensure_one()
        return (self.planning_ids.partner_ids | self.team_id.member_partner_ids).filtered("active")

    # ---------------------------------------------------------------- buttons
    def action_view_timers(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Urenregistraties",
            "res_model": "tectora.roof.timer",
            "view_mode": "list,form",
            "domain": [("project_id", "=", self.id)],
            "context": {"default_project_id": self.id},
        }

    def action_view_execution_reports(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Uitvoeringsverslagen",
            "res_model": "tectora.roof.execution.report",
            "view_mode": "list,form",
            "domain": [("project_id", "=", self.id)],
            "context": {"default_project_id": self.id},
        }
