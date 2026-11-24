

# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class ResPartner(models.Model):
    """Contact bridge for Odoo Fleet's native driver_id."""

    _inherit = "res.partner"

    is_fleetone_driver = fields.Boolean(
        string="FleetOne Driver",
        default=False,
        tracking=True,
    )
    fleetone_driver_profile_ids = fields.One2many(
        "fleetone.driver", "partner_id", string="FleetOne Driver Profiles", readonly=True,
    )
    fleetone_driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver Record",
        compute="_compute_fleetone_driver_id",
        inverse="_inverse_fleetone_driver_id",
        store=False,
        readonly=False,
        compute_sudo=True,
    )
    fleetone_driver_code = fields.Char(
        related="fleetone_driver_id.code",
        string="Driver Code",
        readonly=True,
        depends=["is_fleetone_driver", "company_id", "fleetone_driver_profile_ids", "fleetone_driver_profile_ids.company_id", "fleetone_driver_profile_ids.code", "fleetone_driver_profile_ids.active"],
    )
    fleetone_driver_active = fields.Boolean(
        related="fleetone_driver_id.active",
        string="Driver Active",
        readonly=True,
        depends=["is_fleetone_driver", "company_id", "fleetone_driver_profile_ids", "fleetone_driver_profile_ids.company_id", "fleetone_driver_profile_ids.code", "fleetone_driver_profile_ids.active"],
    )

    @api.depends("is_fleetone_driver", "company_id", "fleetone_driver_profile_ids", "fleetone_driver_profile_ids.company_id", "fleetone_driver_profile_ids.code", "fleetone_driver_profile_ids.active")
    def _compute_fleetone_driver_id(self):
        Driver = self.env["fleetone.driver"]
        for partner in self:
            domain = [("partner_id", "=", partner.id)]
            if partner.company_id:
                domain.append(("company_id", "=", partner.company_id.id))
            driver = Driver.with_context(active_test=False).search(domain, limit=1)
            partner.fleetone_driver_id = driver

    def _inverse_fleetone_driver_id(self):
        for partner in self:
            driver = partner.fleetone_driver_id
            if not driver:
                continue
            if not (
                self.env.su
                or self.env.user.has_group("fleetone_driver.group_driver_manager")
                or self.env.user.has_group("base.group_system")
            ):
                raise AccessError(_("Only a Driver Manager may rebind a Driver Contact."))
            if driver.partner_id != partner:
                driver.with_context(fleetone_driver_internal_sync=True).write(
                    {"partner_id": partner.id}
                )

    def _fleetone_create_driver_record(self):
        """Preserved helper used by explicit Driver-profile creation."""
        self.ensure_one()
        if not (
            self.env.su
            or self.env.user.has_group("fleetone_driver.group_driver_manager")
            or self.env.user.has_group("base.group_system")
        ):
            raise AccessError(_("Only a Driver Manager may create a Driver Profile from a Contact."))
        company = self.company_id or self.env.company
        return self.env["fleetone.driver"].create(
            {
                "name": self.name or _("New Driver"),
                "partner_id": self.id,
                "company_id": company.id,
                "is_driver": True,
            }
        )

    def _fleetone_archive_driver_record(self):
        """Preserved helper: archive linked profiles without deleting history."""
        self.ensure_one()
        drivers = self.env["fleetone.driver"].with_context(active_test=False).search(
            [("partner_id", "=", self.id), ("active", "=", True)]
        )
        if drivers:
            drivers.write({"active": False})
        return True

    def _fleetone_unarchive_driver_record(self):
        """Preserved helper: restore archived linked profiles."""
        self.ensure_one()
        drivers = self.env["fleetone.driver"].with_context(active_test=False).search(
            [("partner_id", "=", self.id), ("active", "=", False)]
        )
        if drivers:
            drivers.write({"active": True})
        return True

    @api.model_create_multi
    def create(self, vals_list):
        partners = super().create(vals_list)
        # Creation of a Driver identity is explicit; a contact flag alone is not a security bypass.
        return partners

    def write(self, vals):
        return super().write(vals)

    def action_open_fleetone_driver(self):
        self.ensure_one()
        driver = self.env["fleetone.driver"].with_context(active_test=False).search(
            [("partner_id", "=", self.id)],
            limit=1,
        )
        if not driver:
            if not self.is_fleetone_driver:
                return {
                    "type": "ir.actions.client",
                    "tag": "display_notification",
                    "params": {
                        "title": _("FleetOne Driver"),
                        "message": _("This Contact is not marked as a FleetOne Driver."),
                        "type": "warning",
                        "sticky": False,
                    },
                }
            driver = self._fleetone_create_driver_record()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": driver.id,
            "view_mode": "form",
            "target": "current",
        }



