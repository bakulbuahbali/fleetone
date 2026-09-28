
# -*- coding: utf-8 -*-
"""Safe cron entry points declared by the original FleetOne Vendor XML."""

from odoo import fields, models


class FleetOneVendorCron(models.Model):
    _inherit = "fleetone.vendor"

    def _integration_sync_record(self):
        """Extension hook for a future explicit connector; default is intentionally no-op."""
        return False

    def _cron_sync_integration(self):
        vendors = self.search(
            [
                ("active", "=", True),
                ("integration_backend", "!=", "none"),
                ("sync_state", "in", ("new", "pending", "error")),
            ],
            limit=200,
        )
        for vendor in vendors:
            vendor.with_context(fleetone_integration_internal=True)._integration_sync_record()
        return True


class FleetOneVendorContractCron(models.Model):
    _inherit = "fleetone.vendor.contract"

    def _cron_update_status(self):
        today = fields.Date.context_today(self)
        expired = self.search(
            [
                ("state", "=", "active"),
                ("date_end", "!=", False),
                ("date_end", "<", today),
            ]
        )
        expired.write({"state": "expired"})
        return True


class FleetOneVendorServiceRatingCron(models.Model):
    _inherit = "fleetone.vendor.service.rating"

    def _cron_recompute_scores(self):
        vendors = self.search([("state", "=", "approved")]).mapped("vendor_id")
        if vendors:
            vendors._compute_rating_stats()
        return True


class FleetOneVendorHistoryCron(models.Model):
    _inherit = "fleetone.vendor.history"

    def _cron_housekeeping(self):
        """Original cron contract kept non-destructive; history is archival evidence."""
        return True

