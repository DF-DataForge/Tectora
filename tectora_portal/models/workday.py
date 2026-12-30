# -*- coding: utf-8 -*-
"""The working day of a person, logged from the portal.

A person taps what happens during the day -- start of the day, leaving for a
site, arriving, a break, leaving for the warehouse, end of the day -- and
every tap is a log with its time and, when the device gives it, its position.
The day is a small state machine: the portal only offers the taps that make
sense in the state the day is in. The logs stand apart from the hour
registration (``tectora.roof.timer``): they book no hours.
"""
from datetime import timedelta

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import UserError

EVENTS = [
    ("start_day", "Start werkdag"),
    ("depart_site", "Vertrek naar werf"),
    ("arrive_site", "Aankomst werf"),
    ("break_start", "Start pauze"),
    ("break_stop", "Stop pauze"),
    ("leave_site", "Vertrek werf"),
    ("depart_warehouse", "Vertrek naar magazijn"),
    ("arrive_warehouse", "Aankomst magazijn"),
    ("end_day", "Einde werkdag"),
]
STATES = [
    ("started", "Werkdag gestart"),
    ("to_site", "Onderweg naar werf"),
    ("on_site", "Op de werf"),
    ("left_site", "Werf verlaten"),
    ("to_warehouse", "Onderweg naar magazijn"),
    ("break", "Pauze"),
    ("closed", "Afgesloten"),
]
# The state an event leads to (a break returns to the state before it).
EVENT_STATE = {
    "start_day": "started",
    "depart_site": "to_site",
    "arrive_site": "on_site",
    "break_start": "break",
    "leave_site": "left_site",
    "depart_warehouse": "to_warehouse",
    "arrive_warehouse": "started",
    "end_day": "closed",
}
# What can be tapped in each state, in the order of the buttons. Without a
# day only "start_day"; during a break only its stop; an arrival only after
# a departure.
ALLOWED_EVENTS = {
    "started": ["depart_site", "break_start", "end_day"],
    "to_site": ["arrive_site"],
    "on_site": ["break_start", "leave_site", "depart_warehouse"],
    "left_site": ["depart_site", "depart_warehouse", "break_start", "end_day"],
    "to_warehouse": ["arrive_warehouse"],
    "break": ["break_stop"],
    "closed": [],
}
# What the time in a state counts as.
STATE_KIND = {
    "to_site": "travel",
    "to_warehouse": "travel",
    "on_site": "site",
    "break": "break",
}
# An open day is closed by the cron after this many hours.
MAX_DAY_HOURS = 16


class TectoraPortalWorkday(models.Model):
    _name = "tectora.portal.workday"
    _description = "Werkdag (portaal)"
    _order = "date desc, start_datetime desc, id desc"

    partner_id = fields.Many2one(
        "res.partner", string="Persoon", required=True, index=True, ondelete="cascade"
    )
    date = fields.Date(string="Datum", required=True, index=True)
    log_ids = fields.One2many("tectora.portal.workday.log", "workday_id", string="Logs")
    state = fields.Selection(
        STATES, string="Status", compute="_compute_state", store=True, default="started"
    )
    current_project_id = fields.Many2one(
        "tectora.roof.project", string="Huidige werf", compute="_compute_state", store=True,
        help="De werf waar de persoon naartoe rijdt of is.",
    )
    start_datetime = fields.Datetime(string="Start", compute="_compute_state", store=True)
    end_datetime = fields.Datetime(string="Einde", compute="_compute_state", store=True)
    last_log_datetime = fields.Datetime(
        string="Laatste log", compute="_compute_state", store=True
    )
    total_hours = fields.Float(string="Werkdag", compute="_compute_state", store=True)
    travel_hours = fields.Float(string="Rijtijd", compute="_compute_state", store=True)
    site_hours = fields.Float(string="Op de werf", compute="_compute_state", store=True)
    break_hours = fields.Float(string="Pauze", compute="_compute_state", store=True)
    auto_closed = fields.Boolean(
        string="Automatisch afgesloten", readonly=True,
        help="Niemand tikte Einde werkdag: de dag is automatisch afgesloten "
        "op het tijdstip van de laatste log.",
    )
    project_ids = fields.Many2many(
        "tectora.roof.project", string="Werven", compute="_compute_project_ids"
    )

    def _compute_display_name(self):
        for day in self:
            day.display_name = "%s · %s" % (
                day.partner_id.display_name or "", fields.Date.to_string(day.date) if day.date else ""
            )

    @api.depends("log_ids.project_id")
    def _compute_project_ids(self):
        for day in self:
            day.project_ids = day.log_ids.project_id

    def _tectora_walk(self):
        """Replays the logs: ``(state, current site, {kind: hours})``."""
        self.ensure_one()
        state, previous, project = False, False, self.env["tectora.roof.project"]
        hours = {"travel": 0.0, "site": 0.0, "break": 0.0}
        last = False
        for log in self.log_ids.sorted(lambda log: (log.timestamp, log.id)):
            kind = STATE_KIND.get(state)
            if kind and last:
                hours[kind] += (log.timestamp - last).total_seconds() / 3600.0
            if log.event == "break_start":
                previous, state = state, "break"
            elif log.event == "break_stop":
                state = previous or state
            else:
                state = EVENT_STATE.get(log.event, state)
            if log.event == "depart_site":
                project = log.project_id
            elif log.event in ("leave_site", "depart_warehouse", "end_day"):
                project = project.browse()
            last = log.timestamp
        return state, project, hours

    @api.depends("log_ids.event", "log_ids.timestamp", "log_ids.project_id")
    def _compute_state(self):
        for day in self:
            logs = day.log_ids.sorted(lambda log: (log.timestamp, log.id))
            state, project, hours = day._tectora_walk()
            day.state = state or "started"
            day.current_project_id = project
            day.start_datetime = logs[:1].timestamp
            day.last_log_datetime = logs[-1:].timestamp
            day.end_datetime = logs[-1:].timestamp if state == "closed" else False
            day.travel_hours = hours["travel"]
            day.site_hours = hours["site"]
            day.break_hours = hours["break"]
            day.total_hours = (
                (logs[-1].timestamp - logs[0].timestamp).total_seconds() / 3600.0
                if len(logs) > 1 else 0.0
            )

    # ------------------------------------------------------------------ portal
    @api.model
    def _tectora_open_day(self, partner):
        """The day of ``partner`` that is not closed yet."""
        return self.search(
            [("partner_id", "=", partner.id), ("state", "!=", "closed")], limit=1
        )

    @api.model
    def _tectora_allowed_events(self, day):
        """The events that make sense now: for no open day, its start."""
        if not day:
            return ["start_day"]
        return list(ALLOWED_EVENTS.get(day.state, []))

    @api.model
    def _tectora_local_date(self, moment):
        tz = pytz.timezone(self.env.user.tz or self.env.company.partner_id.tz or "Europe/Brussels")
        return pytz.utc.localize(moment).astimezone(tz).date()

    @api.model
    def _tectora_log(self, partner, event, project=None, latitude=None, longitude=None,
                     accuracy=None):
        """Log ``event`` for ``partner`` now, when the state of the day
        allows it. Returns the log."""
        labels = dict(EVENTS)
        if event not in labels:
            raise UserError(_("Onbekende log."))
        day = self._tectora_open_day(partner)
        if event not in self._tectora_allowed_events(day):
            raise UserError(_(
                "'%(event)s' kan nu niet: %(state)s.",
                event=labels[event],
                state=dict(STATES).get(day.state, "") if day else _("de werkdag is niet gestart"),
            ))
        now = fields.Datetime.now()
        if not day:
            day = self.create({"partner_id": partner.id, "date": self._tectora_local_date(now)})
        if event == "depart_site":
            if not project:
                raise UserError(_("Kies de werf waar je naartoe vertrekt."))
        else:
            # Arrival, break and departure belong to the site of the trip.
            project = day.current_project_id
        values = {
            "workday_id": day.id,
            "event": event,
            "timestamp": now,
            "project_id": project.id if project else False,
        }
        if latitude is not None and longitude is not None:
            values.update(latitude=latitude, longitude=longitude, accuracy=accuracy or 0.0)
        return self.env["tectora.portal.workday.log"].create(values)

    @api.model
    def _cron_close_forgotten_days(self):
        """A day nobody ended is closed at its last log, so it never runs
        into the next one."""
        limit = fields.Datetime.now() - timedelta(hours=MAX_DAY_HOURS)
        days = self.search([("state", "!=", "closed"), ("start_datetime", "<", limit)])
        for day in days:
            moment = day.last_log_datetime or day.start_datetime
            self.env["tectora.portal.workday.log"].create({
                "workday_id": day.id, "event": "end_day", "timestamp": moment,
                "automatic": True,
            })
            day.auto_closed = True
        return True


class TectoraPortalWorkdayLog(models.Model):
    _name = "tectora.portal.workday.log"
    _description = "Werkdag: log"
    _order = "timestamp, id"

    workday_id = fields.Many2one(
        "tectora.portal.workday", string="Werkdag", required=True, ondelete="cascade", index=True
    )
    partner_id = fields.Many2one(related="workday_id.partner_id", store=True, index=True)
    date = fields.Date(related="workday_id.date", store=True)
    event = fields.Selection(EVENTS, string="Log", required=True)
    timestamp = fields.Datetime(
        string="Tijdstip", required=True, default=fields.Datetime.now, index=True
    )
    project_id = fields.Many2one(
        "tectora.roof.project", string="Werf", index="btree_not_null", ondelete="set null"
    )
    latitude = fields.Float(string="Breedtegraad", digits=(10, 7))
    longitude = fields.Float(string="Lengtegraad", digits=(10, 7))
    accuracy = fields.Float(string="Nauwkeurigheid (m)", digits=(10, 0))
    has_location = fields.Boolean(compute="_compute_location", string="Locatie gekend")
    maps_url = fields.Char(compute="_compute_location", string="Kaart")
    automatic = fields.Boolean(string="Automatisch", readonly=True)
    original_timestamp = fields.Datetime(
        string="Oorspronkelijk tijdstip", readonly=True,
        help="Het tijdstip van de tik op het portaal, als het bureau het daarna verbeterde.",
    )

    @api.depends("latitude", "longitude")
    def _compute_location(self):
        for log in self:
            log.has_location = bool(log.latitude or log.longitude)
            log.maps_url = (
                "https://www.google.com/maps/search/?api=1&query=%.7f,%.7f"
                % (log.latitude, log.longitude)
                if log.has_location else False
            )

    def write(self, vals):
        # A corrected time keeps the one that was tapped.
        if "timestamp" in vals:
            for log in self:
                if not log.original_timestamp and log.timestamp:
                    super(TectoraPortalWorkdayLog, log).write(
                        {"original_timestamp": log.timestamp}
                    )
        return super().write(vals)

    def action_open_map(self):
        self.ensure_one()
        if not self.maps_url:
            return False
        return {"type": "ir.actions.act_url", "url": self.maps_url, "target": "new"}
