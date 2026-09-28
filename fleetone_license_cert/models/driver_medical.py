# -*- coding: utf-8 -*-
"""Driver medical / fit-for-duty evidence reclaimed from fleetone_driver.

FleetWise treats DOT physicals and drug screens as certification evidence.  The
legacy model identity remains available because downstream integrations may have
stored references to it, while `fleetone.driver.certification` remains the more
general certification register.
"""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetOneDriverMedical(models.Model):
    _name = "fleetone.driver.medical"
    _description = "FleetOne Driver Medical / Screening"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.license.cert.access.mixin"]
    _order = "expiry_date asc, issue_date desc, id desc"
    _rec_name = "display_name"

    driver_id = fields.Many2one(
        "fleetone.driver", required=True, index=True, ondelete="restrict", tracking=True
    )
    employee_id = fields.Many2one(
        "hr.employee", required=True, index=True, ondelete="restrict", tracking=True
    )
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True
    )
    active = fields.Boolean(default=True, index=True, tracking=True)
    medical_kind = fields.Selection(
        [
            ("dot_physical", "DOT Physical"),
            ("drug_screen", "Drug Screen"),
            ("vision", "Vision Test"),
            ("hearing", "Hearing Test"),
            ("fit_for_duty", "Fit for Duty"),
            ("vaccination", "Vaccination"),
            ("other", "Other"),
        ],
        string="Type",
        required=True,
        default="dot_physical",
        index=True,
        tracking=True,
    )
    title = fields.Char(required=True, tracking=True)
    display_name = fields.Char(compute="_compute_display_name", store=True)
    reference = fields.Char(index=True, tracking=True)
    certification_type_id = fields.Many2one(
        "fleetone.certification.type",
        string="Certification Type",
        ondelete="restrict",
        tracking=True,
        help="Optional general certification classification for reporting and policy defaults.",
    )
    issuing_partner_id = fields.Many2one("res.partner", string="Provider / Issuer", tracking=True)
    issue_date = fields.Date(index=True, tracking=True)
    expiry_date = fields.Date(index=True, tracking=True)
    expiring_threshold_days = fields.Integer(default=30, tracking=True)
    expiry_days = fields.Integer(compute="_compute_expiry", store=True)
    validity_state = fields.Selection(
        [
            ("no_expiry", "No Expiry"),
            ("valid", "Valid"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
        ],
        compute="_compute_expiry",
        store=True,
        index=True,
        tracking=True,
    )
    result_state = fields.Selection(
        [
            ("pending", "Pending"),
            ("fit", "Fit"),
            ("restricted", "Fit with Restriction"),
            ("unfit", "Unfit"),
            ("inconclusive", "Inconclusive"),
        ],
        default="pending",
        required=True,
        index=True,
        tracking=True,
    )
    attachment_id = fields.Many2one(
        "ir.attachment",
        string="Primary Attachment",
        ondelete="set null",
        help="Primary scan/result. Additional files may be attached through chatter.",
    )
    documents_document_id = fields.Integer(
        string="Documents Record ID",
        copy=False,
        help="Compatibility handoff ID for addon #10 fleetone_documents. It is intentionally not a Many2one here to avoid a reverse dependency.",
    )
    notes = fields.Text()

    @api.depends("title", "reference", "driver_id")
    def _compute_display_name(self):
        for record in self:
            parts = [record.title or "", record.driver_id.name or "", record.reference or ""]
            record.display_name = " - ".join(part for part in parts if part) or _("Driver Medical")

    @api.depends("expiry_date", "expiring_threshold_days")
    def _compute_expiry(self):
        today = fields.Date.context_today(self)
        for record in self:
            if not record.expiry_date:
                record.expiry_days = 0
                record.validity_state = "no_expiry"
                continue
            days = (record.expiry_date - today).days
            record.expiry_days = days
            if days < 0:
                record.validity_state = "expired"
            elif days <= max(record.expiring_threshold_days or 0, 0):
                record.validity_state = "expiring"
            else:
                record.validity_state = "valid"

    @api.constrains("issue_date", "expiry_date")
    def _check_dates(self):
        for record in self:
            if record.issue_date and record.expiry_date and record.expiry_date < record.issue_date:
                raise ValidationError(_("Medical Expiry Date cannot be earlier than Issue Date."))

    @api.constrains("expiring_threshold_days")
    def _check_expiring_threshold_days(self):
        for record in self:
            if record.expiring_threshold_days < 0:
                raise ValidationError(_("Expiring Threshold Days cannot be negative."))

    @api.constrains("driver_id", "employee_id", "company_id")
    def _check_driver_company(self):
        for record in self:
            if record.driver_id.company_id != record.company_id:
                raise ValidationError(_("Driver Medical and Driver Profile must belong to the same company."))
            if record.driver_id.employee_id != record.employee_id:
                raise ValidationError(_("Employee does not match the selected FleetOne Driver Profile."))

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for record in self:
            if record.driver_id:
                record.employee_id = record.driver_id.employee_id
                record.company_id = record.driver_id.company_id

    @api.onchange("certification_type_id")
    def _onchange_certification_type_id(self):
        for record in self:
            if record.certification_type_id:
                record.expiring_threshold_days = record.certification_type_id.default_reminder_days
                record.issuing_partner_id = record.certification_type_id.provider_partner_id or record.certification_type_id.issuer_partner_id

    @api.model_create_multi
    def create(self, vals_list):
        Driver = self.env["fleetone.driver"]
        for vals in vals_list:
            driver = Driver.browse(vals.get("driver_id")) if vals.get("driver_id") else Driver
            if not driver and vals.get("employee_id"):
                driver = Driver.search([("employee_id", "=", vals["employee_id"])], limit=1)
            if not driver:
                raise ValidationError(_("A FleetOne Driver Profile is required for medical evidence."))
            vals["driver_id"] = driver.id
            vals["employee_id"] = driver.employee_id.id
            vals["company_id"] = driver.company_id.id
            if not vals.get("title"):
                label = dict(self._fields["medical_kind"].selection).get(vals.get("medical_kind", "dot_physical"))
                vals["title"] = label or _("Medical / Screening")
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if "result_state" in vals and not self._lc_has_internal_lifecycle_token():
            raise UserError(_("Medical Result is action-controlled. Use the result buttons."))
        if "driver_id" in vals:
            driver = self.env["fleetone.driver"].browse(vals["driver_id"])
            vals["employee_id"] = driver.employee_id.id
            vals["company_id"] = driver.company_id.id
        if "active" in vals and not self._lc_has_internal_lifecycle_token():
            self._lc_require_manager()
        return super().write(vals)

    def unlink(self):
        self._lc_require_manager()
        raise UserError(_("Driver medical evidence is historical. Archive it instead of deleting it."))

    def action_mark_pending(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_state": "pending"})
        return True

    def action_mark_fit(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_state": "fit"})
        return True

    def action_mark_restricted(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_state": "restricted"})
        return True

    def action_mark_unfit(self):
        self._lc_require_officer()
        self._lc_internal().write({"result_state": "unfit"})
        return True

    def action_open_primary_attachment(self):
        self.ensure_one()
        if not self.attachment_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Primary Medical Attachment"),
            "res_model": "ir.attachment",
            "res_id": self.attachment_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_driver(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.display_name,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model
    def _cron_refresh_driver_medical_expiry(self):
        records = self.sudo().search([("active", "=", True)])
        if records:
            records._compute_expiry()
        return True

    def name_get(self):
        return [(record.id, record.display_name) for record in self]

