# -*- coding: utf-8 -*-
"""Complete the #8 Training -> #28 Time Tracker handoff without reverse dependencies."""
from odoo import models
from .common import internal

class FleetOneDriverTraining(models.Model):
    _inherit = "fleetone.driver.training"

    def _sync_time_tracker_create_or_update(self):
        """Use Payroll Time's owner token after #28 is installed.

        License/Certification still owns the Training workflow; Payroll Time owns the
        target Time Tracker mutation. The process-local token prevents ordinary callers
        from forging this bridge through RPC/context values.
        """
        Time=self.env["fleetone.driver.time"]
        for record in self.filtered(lambda rec: rec.state == "done"):
            # A completed Training record may legitimately carry zero duration.
            # In that case there is no measurable Time Tracker evidence to post.
            if record.duration_hours <= 0:
                continue
            vals=record._prepare_time_tracker_vals()
            time_record=Time.browse(record.time_id).exists() if record.time_id else Time
            # Never rewrite approved/cancelled or closed-period payroll evidence.
            # A later Training correction becomes a fresh Draft Time Tracker row so
            # the historical sign-off remains immutable and reviewable.
            immutable = bool(
                time_record
                and (
                    time_record.state in ("approved", "cancelled")
                    or (time_record.period_id and time_record.period_id.state == "closed")
                )
            )
            if time_record and not immutable:
                internal(time_record).write(vals)
            else:
                time_record=internal(Time).create(vals)
                record.write({"time_id":time_record.id})
        return True

