
# -*- coding: utf-8 -*-
"""Time-bounded Unit coverage for a Contract."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_contract_operation, require_contract_manager, require_contract_user, require_contract_viewer


class FleetOneContractVehicle(models.Model):
    _name = "fleetone.contract.vehicle"
    _description = "FleetOne Contract Unit Coverage"
    _order = "date_start desc, id desc"

    contract_id = fields.Many2one("fleetone.contract", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", related="contract_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit", required=True, ondelete="restrict", index=True, domain="[('company_id', '=', company_id)]")
    date_start = fields.Date(required=True, default=fields.Date.context_today, index=True)
    date_end = fields.Date(index=True)
    active = fields.Boolean(default=True)
    is_primary = fields.Boolean(string="Primary Contract for Unit", default=False)
    allocation_role = fields.Selection(
        [("covered", "Covered"), ("rented", "Rented"), ("leased", "Leased"), ("service", "Service Coverage"), ("postal", "Postal/Mail Contract"), ("other", "Other")],
        default="covered",
        required=True,
    )
    note = fields.Text()

    _uniq_contract_vehicle_period = models.Constraint(
        "UNIQUE(contract_id, vehicle_id, date_start)",
        "A Unit can only have one Contract Coverage row with the same start date inside a Contract.",
    )

    @api.constrains("date_start", "date_end")
    def _check_dates(self):
        for row in self:
            if row.date_end and row.date_end < row.date_start:
                raise ValidationError(_("Coverage End Date cannot precede Start Date."))

    @api.constrains("contract_id", "vehicle_id", "date_start", "date_end", "is_primary", "active")
    def _validate_coverage(self):
        for row in self:
            if row.vehicle_id.company_id != row.company_id:
                raise ValidationError(_("Unit and Contract Coverage must belong to the same company."))
            if row.date_start < row.contract_id.date_start:
                raise ValidationError(_("Unit Coverage cannot start before the Contract."))
            if row.contract_id.date_end and (not row.date_end or row.date_end > row.contract_id.date_end):
                raise ValidationError(_("Unit Coverage cannot extend beyond the Contract End Date."))
            if row.is_primary and row.active:
                domain = [
                    ("id", "!=", row.id), ("vehicle_id", "=", row.vehicle_id.id),
                    ("is_primary", "=", True), ("active", "=", True),
                ]
                if row.date_end:
                    domain.append(("date_start", "<=", row.date_end))
                domain.extend(["|", ("date_end", "=", False), ("date_end", ">=", row.date_start)])
                conflict = self.search(domain, limit=1)
                if conflict:
                    raise ValidationError(_("Unit %(unit)s already has an overlapping Primary Contract: %(contract)s.", unit=row.vehicle_id.display_name, contract=conflict.contract_id.display_name))
        return True

    def _is_effective_on(self, check_date):
        self.ensure_one()
        return bool(self.active and self.date_start <= check_date and (not self.date_end or check_date <= self.date_end))

    @api.model_create_multi
    def create(self, vals_list):
        require_contract_user(self.env)
        records = super().create(vals_list)
        records._validate_coverage()
        for row in records:
            row.contract_id._create_event("unit_added", _("Unit added to Contract coverage: %s") % row.vehicle_id.display_name, vehicle=row.vehicle_id)
        return records

    def write(self, vals):
        if not is_internal_contract_operation(self.env):
            require_contract_user(self.env)
            if any(row.contract_id.state in ("closed", "cancelled") for row in self):
                raise AccessError(_("Unit Coverage on Closed/Cancelled Contracts is locked."))
        result = super().write(vals)
        self._validate_coverage()
        return result

    def unlink(self):
        require_contract_manager(self.env)
        for row in self:
            if row.contract_id.state != "draft":
                raise UserError(_("Unit Coverage can only be deleted while the Contract is Draft. Close the coverage instead."))
        return super().unlink()

    def _close_open_coverage(self, close_date, reason):
        for row in self.filtered(lambda item: item.active and (not item.date_end or item.date_end > close_date)):
            row.with_context(**internal_context()).write({"date_end": close_date, "active": False, "note": ((row.note or "") + "\n" + reason).strip()})
        return True

    def action_make_primary(self):
        require_contract_manager(self.env)
        for row in self:
            domain = [
                ("id", "!=", row.id),
                ("vehicle_id", "=", row.vehicle_id.id),
                ("is_primary", "=", True),
                ("active", "=", True),
            ]
            if row.date_end:
                domain.append(("date_start", "<=", row.date_end))
            domain.extend(["|", ("date_end", "=", False), ("date_end", ">=", row.date_start)])
            others = self.search(domain)
            if others:
                others.write({"is_primary": False})
            row.write({"is_primary": True})
            row.contract_id._create_event("primary_changed", _("Unit marked Primary under Contract: %s") % row.vehicle_id.display_name, vehicle=row.vehicle_id)
        return True

    def action_close_coverage(self):
        require_contract_manager(self.env)
        today = fields.Date.context_today(self)
        for row in self:
            if not row.active:
                continue
            row.write({"date_end": row.date_end or today, "active": False})
            row.contract_id._create_event("unit_closed", _("Unit coverage closed: %s") % row.vehicle_id.display_name, vehicle=row.vehicle_id)
        return True

    def action_open_vehicle(self):
        self.ensure_one(); require_contract_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Unit"), "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form", "target": "current"}

    def action_open_contract(self):
        self.ensure_one(); require_contract_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}

