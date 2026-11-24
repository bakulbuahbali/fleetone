# -*- coding: utf-8 -*-
"""Read-only compatibility index for the old #9 Employee License identity.

Employee/Driver licensing is canonically owned by fleetone_license_cert (#8).
This SQL view preserves the published `fleetone.employee.license` read/search
identity without creating a second employee compliance engine.
"""

from odoo import _, api, fields, models, tools
from odoo.exceptions import UserError


class FleetoneEmployeeLicense(models.Model):
    _name = "fleetone.employee.license"
    _description = "FleetOne Employee License Compatibility Register"
    _auto = False
    _rec_name = "name"
    _order = "expiry_date asc, employee_id, id desc"

    source_model = fields.Selection(
        [
            ("fleetone.driver.license", "Driver License"),
            ("fleetone.driver.certification", "Driver Certification"),
            ("fleetone.driver.medical", "Medical / Screening"),
            ("fleetone.driver.training", "Training"),
        ],
        readonly=True,
    )
    source_id = fields.Integer(readonly=True, string="Source Record ID")
    employee_id = fields.Many2one("hr.employee", readonly=True, index=True)
    company_id = fields.Many2one("res.company", readonly=True, index=True)
    license_type_id = fields.Many2one("fleetone.license.type", readonly=True, index=True)
    permit_type_id = fields.Many2one("fleetone.permit.type", readonly=True)
    document_type = fields.Selection(
        [
            ("license", "License"),
            ("certification", "Certification"),
            ("medical", "Medical / Screening"),
            ("training", "Training"),
        ],
        readonly=True,
        index=True,
    )
    name = fields.Char(readonly=True)
    code = fields.Char(readonly=True)
    license_number = fields.Char(readonly=True)
    issue_date = fields.Date(readonly=True)
    expiry_date = fields.Date(readonly=True, index=True)
    active = fields.Boolean(readonly=True)
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
            ("suspended", "Suspended"),
            ("cancelled", "Cancelled"),
            ("archived", "Archived"),
        ],
        readonly=True,
        index=True,
    )

    # Original #9 compatibility fields. These are computed from the canonical
    # #8 source record and are intentionally not independently writable.
    department_id = fields.Many2one("hr.department", compute="_compute_compat_fields")
    manager_id = fields.Many2one("hr.employee", compute="_compute_compat_fields")
    work_contact_id = fields.Many2one("res.partner", compute="_compute_compat_fields")
    responsible_user_id = fields.Many2one("res.users", compute="_compute_compat_fields")
    type_name = fields.Char(compute="_compute_compat_fields")
    type_code = fields.Char(compute="_compute_compat_fields")
    type_scope = fields.Selection(
        [("unit", "Unit / Vehicle"), ("employee", "Employee"), ("vendor", "Vendor / Partner"), ("mixed", "Mixed / Shared")],
        compute="_compute_compat_fields",
    )
    compliance_level = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")],
        compute="_compute_compat_fields",
    )
    document_category = fields.Selection(
        [("license", "License"), ("certification", "Certification"), ("permit", "Permit"), ("medical", "Medical"), ("training", "Training"), ("other", "Other")],
        compute="_compute_compat_fields",
    )
    source = fields.Selection(
        [("manual", "Manual Entry"), ("import", "Import"), ("integration", "Integration"), ("renewal", "Renewal")],
        compute="_compute_compat_fields",
    )
    priority = fields.Selection(
        [("0", "Low"), ("1", "Normal"), ("2", "High"), ("3", "Critical")],
        compute="_compute_compat_fields",
    )
    related_vehicle_id = fields.Many2one("fleet.vehicle", compute="_compute_compat_fields")
    vendor_id = fields.Many2one("res.partner", compute="_compute_compat_fields")
    certificate_grade = fields.Char(compute="_compute_compat_fields")
    batch_number = fields.Char(compute="_compute_compat_fields")
    score = fields.Float(compute="_compute_compat_fields")
    renewal_required = fields.Boolean(compute="_compute_compat_fields")
    attachment_required = fields.Boolean(compute="_compute_compat_fields")
    missing_attachment = fields.Boolean(compute="_compute_compat_fields")
    overdue_severity = fields.Selection(
        [("none", "None"), ("warning", "Warning"), ("critical", "Critical")],
        compute="_compute_compat_fields",
    )
    is_mandatory_document = fields.Boolean(compute="_compute_compat_fields")
    auto_renewable = fields.Boolean(compute="_compute_compat_fields")
    last_reminder_date = fields.Date(compute="_compute_compat_fields")
    next_reminder_date = fields.Date(compute="_compute_compat_fields")
    issue_country_id = fields.Many2one("res.country", compute="_compute_compat_fields")
    issue_state_id = fields.Many2one("res.country.state", compute="_compute_compat_fields")
    amount = fields.Monetary(currency_field="currency_id", compute="_compute_compat_fields")
    currency_id = fields.Many2one("res.currency", compute="_compute_compat_fields")
    cost_date = fields.Date(compute="_compute_compat_fields")
    active_alert = fields.Boolean(compute="_compute_compat_fields")
    alert_message = fields.Char(compute="_compute_compat_fields")
    attachment_count = fields.Integer(compute="_compute_compat_fields")
    activity_count = fields.Integer(compute="_compute_compat_fields")

    # Fields inherited by the original employee model from fleetone.license.mixin.
    renewal_date = fields.Date(compute="_compute_compat_fields")
    issued_by = fields.Char(compute="_compute_compat_fields")
    issuing_location = fields.Char(compute="_compute_compat_fields")
    is_suspended = fields.Boolean(compute="_compute_compat_fields")
    is_cancelled = fields.Boolean(compute="_compute_compat_fields")
    is_expired = fields.Boolean(compute="_compute_compat_fields")
    is_expiring_soon = fields.Boolean(compute="_compute_compat_fields")
    days_to_expiry = fields.Integer(compute="_compute_compat_fields")
    expiry_alert_date = fields.Date(compute="_compute_compat_fields")
    last_status_check_date = fields.Date(compute="_compute_compat_fields")
    notes = fields.Text(compute="_compute_compat_fields")

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            """
            CREATE OR REPLACE VIEW fleetone_employee_license AS (
                SELECT
                    dl.id * 10 + 1 AS id,
                    'fleetone.driver.license'::varchar AS source_model,
                    dl.id AS source_id,
                    dl.employee_id,
                    dl.company_id,
                    dl.license_type_id,
                    NULL::integer AS permit_type_id,
                    'license'::varchar AS document_type,
                    dl.name,
                    dl.code,
                    COALESCE(dl.reference, dl.serial_number, dl.code) AS license_number,
                    dl.issue_date,
                    dl.expiry_date,
                    dl.active,
                    CASE
                        WHEN NOT dl.active THEN 'archived'
                        WHEN dl.state = 'cancel' THEN 'cancelled'
                        WHEN dl.state = 'suspended' THEN 'suspended'
                        WHEN dl.expiry_status = 'expired' OR dl.state = 'expired' THEN 'expired'
                        WHEN dl.expiry_status = 'expiring' THEN 'expiring'
                        WHEN dl.state = 'draft' THEN 'draft'
                        ELSE 'active'
                    END::varchar AS status
                FROM fleetone_driver_license dl

                UNION ALL

                SELECT
                    dc.id * 10 + 2,
                    'fleetone.driver.certification'::varchar,
                    dc.id,
                    dc.employee_id,
                    dc.company_id,
                    NULL::integer,
                    NULL::integer,
                    'certification'::varchar,
                    dc.name,
                    dc.code,
                    COALESCE(dc.reference, dc.serial_number, dc.code),
                    dc.issue_date,
                    dc.expiry_date,
                    dc.active,
                    CASE
                        WHEN NOT dc.active THEN 'archived'
                        WHEN dc.state = 'cancel' THEN 'cancelled'
                        WHEN dc.state = 'suspended' THEN 'suspended'
                        WHEN dc.expiry_status = 'expired' OR dc.state = 'expired' THEN 'expired'
                        WHEN dc.expiry_status = 'expiring' THEN 'expiring'
                        WHEN dc.state = 'draft' THEN 'draft'
                        ELSE 'active'
                    END::varchar
                FROM fleetone_driver_certification dc

                UNION ALL

                SELECT
                    dm.id * 10 + 3,
                    'fleetone.driver.medical'::varchar,
                    dm.id,
                    dm.employee_id,
                    dm.company_id,
                    NULL::integer,
                    NULL::integer,
                    'medical'::varchar,
                    dm.title,
                    COALESCE(dm.reference, 'MED-' || dm.id::varchar),
                    COALESCE(dm.reference, 'MED-' || dm.id::varchar),
                    dm.issue_date,
                    dm.expiry_date,
                    dm.active,
                    CASE
                        WHEN NOT dm.active THEN 'archived'
                        WHEN dm.validity_state = 'expired' THEN 'expired'
                        WHEN dm.validity_state = 'expiring' THEN 'expiring'
                        ELSE 'active'
                    END::varchar
                FROM fleetone_driver_medical dm

                UNION ALL

                SELECT
                    dt.id * 10 + 4,
                    'fleetone.driver.training'::varchar,
                    dt.id,
                    dt.employee_id,
                    dt.company_id,
                    NULL::integer,
                    NULL::integer,
                    'training'::varchar,
                    dt.name,
                    COALESCE(dt.reference, 'TRN-' || dt.id::varchar),
                    COALESCE(dt.reference, 'TRN-' || dt.id::varchar),
                    dt.date,
                    dt.valid_until,
                    dt.active,
                    CASE
                        WHEN NOT dt.active THEN 'archived'
                        WHEN dt.is_expired THEN 'expired'
                        WHEN dt.state = 'draft' THEN 'draft'
                        WHEN dt.state = 'cancel' THEN 'cancelled'
                        ELSE 'active'
                    END::varchar
                FROM fleetone_driver_training dt
            )
            """
        )

    def _source_record(self):
        self.ensure_one()
        if not self.source_model or not self.source_id:
            return False
        return self.env[self.source_model].browse(self.source_id).exists()

    @api.depends("source_model", "source_id", "employee_id", "expiry_date", "status", "license_type_id")
    def _compute_compat_fields(self):
        today = fields.Date.context_today(self)
        Activity = self.env["mail.activity"]
        for record in self:
            source = record._source_record()
            employee = record.employee_id
            license_type = record.license_type_id

            record.department_id = employee.department_id if employee else False
            record.manager_id = employee.parent_id if employee else False
            record.work_contact_id = employee.work_contact_id if employee and "work_contact_id" in employee._fields else False
            record.responsible_user_id = False
            record.type_name = license_type.name if license_type else (source.display_name if source else record.document_type)
            record.type_code = license_type.code if license_type else False
            record.type_scope = "employee"
            record.compliance_level = license_type.compliance_level if license_type else "medium"
            record.document_category = record.document_type
            record.source = "manual"
            record.priority = "1"
            record.related_vehicle_id = False
            record.vendor_id = (
                getattr(source, "provider_partner_id", False)
                or getattr(source, "issuing_partner_id", False)
                or getattr(source, "issuer_partner_id", False)
                if source else False
            )
            record.certificate_grade = getattr(source, "level", False) if source else False
            record.batch_number = False
            record.score = float(getattr(source, "score", 0.0) or 0.0) if source else 0.0
            record.renewal_required = bool(record.expiry_date)
            record.attachment_required = bool(getattr(license_type, "requires_attachment", False))
            has_attachment = bool(getattr(source, "has_attachment", False)) if source else False
            if source and "attachment_ids" in source._fields:
                has_attachment = bool(source.attachment_ids)
            if source and "attachment_id" in source._fields:
                has_attachment = has_attachment or bool(source.attachment_id)
            record.missing_attachment = record.attachment_required and not has_attachment
            delta = (record.expiry_date - today).days if record.expiry_date else 0
            if record.expiry_date and delta < 0:
                record.overdue_severity = "critical"
            elif record.expiry_date and delta <= 30:
                record.overdue_severity = "warning"
            else:
                record.overdue_severity = "none"
            record.is_mandatory_document = bool(
                getattr(license_type, "mandatory_for_employee", False)
                or getattr(license_type, "mandatory_for_driver", False)
            )
            record.auto_renewable = False
            record.last_reminder_date = getattr(source, "last_notification_date", False) if source else False
            record.next_reminder_date = record.expiry_date
            record.issue_country_id = getattr(source, "country_id", False) if source else False
            record.issue_state_id = False
            amount = (
                getattr(source, "renewal_cost", 0.0)
                or getattr(source, "certification_fee", 0.0)
                or getattr(source, "cost", 0.0)
                if source else 0.0
            )
            record.amount = amount or 0.0
            record.currency_id = getattr(source, "currency_id", False) if source else record.company_id.currency_id
            record.cost_date = getattr(source, "issue_date", False) if source else False
            record.active_alert = record.status in ("expiring", "expired") or record.missing_attachment
            record.alert_message = (
                _("Expired employee compliance evidence.")
                if record.status == "expired"
                else _("Employee compliance evidence needs attention.")
                if record.active_alert
                else False
            )
            record.attachment_count = int(getattr(source, "attachment_count", 0) or 0) if source else 0
            if source and "attachment_ids" in source._fields:
                record.attachment_count = len(source.attachment_ids)
            if source and "attachment_id" in source._fields and source.attachment_id:
                record.attachment_count = max(record.attachment_count, 1)
            record.activity_count = Activity.search_count([
                ("res_model", "=", record.source_model),
                ("res_id", "=", record.source_id),
            ]) if source else 0
            record.renewal_date = getattr(source, "last_renewal_date", False) if source else False
            record.issued_by = (
                getattr(source, "issuing_office", False)
                or (getattr(source, "issuer_partner_id", False).display_name if getattr(source, "issuer_partner_id", False) else False)
                if source else False
            )
            record.issuing_location = getattr(source, "issue_place", False) if source else False
            record.is_suspended = record.status == "suspended"
            record.is_cancelled = record.status == "cancelled"
            record.is_expired = record.status == "expired"
            record.days_to_expiry = delta
            record.is_expiring_soon = bool(record.expiry_date and 0 <= delta <= 30)
            record.expiry_alert_date = fields.Date.subtract(record.expiry_date, days=30) if record.expiry_date else False
            record.last_status_check_date = today
            record.notes = getattr(source, "notes", False) if source else False

    # Original #9 method names retained. The compatibility register is not a
    # second source of truth; mutation is routed or refused explicitly.
    def _compute_document_type(self):
        return True

    def _compute_type_fields(self):
        return self._compute_compat_fields()

    def _compute_business_flags(self):
        return self._compute_compat_fields()

    def _compute_next_reminder_date(self):
        return self._compute_compat_fields()

    def _compute_alert_fields(self):
        return self._compute_compat_fields()

    def _compute_attachment_count(self):
        return self._compute_compat_fields()

    def _compute_activity_count(self):
        return self._compute_compat_fields()

    def _check_master_type_selection(self):
        return True

    def _check_license_type_applicability(self):
        return True

    def _check_permit_type_applicability(self):
        return True

    def _check_required_attachment(self):
        return True

    def _check_auto_renewable_consistency(self):
        return True

    @api.model_create_multi
    def create(self, vals_list):
        raise UserError(
            _(
                "fleetone.employee.license is a compatibility register. "
                "Create Driver License/Certification/Medical/Training records in FleetOne License & Certification."
            )
        )

    def write(self, vals):
        raise UserError(
            _("This compatibility register is read-only. Open the canonical source record to make changes.")
        )

    def unlink(self):
        raise UserError(
            _("This compatibility register cannot delete canonical compliance evidence.")
        )

    def _onchange_master_type(self):
        return True

    @api.model
    def default_get(self, fields_list):
        return super().default_get(fields_list)

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = [
                "|", "|",
                ("name", operator, name),
                ("code", operator, name),
                ("license_number", operator, name),
            ] + domain
        return super().name_search(name=name, domain=domain, operator=operator, limit=limit)

    def _generate_mixin_code(self, vals):
        return False

    def _build_default_name_from_vals(self, vals):
        return _("Employee Compliance Evidence")

    def _build_record_name(self, employee=False, type_name=False, number=False):
        return " - ".join(part for part in [
            employee.display_name if employee else "",
            type_name or "",
            number or "",
        ] if part)

    def _get_master_type_record(self):
        self.ensure_one()
        return self.license_type_id or self.permit_type_id

    @api.model
    def _prepare_type_defaults_from_vals(self, vals):
        return {}

    def _get_default_expiry_date_from_type(self, type_record):
        return False

    def action_open_source(self):
        self.ensure_one()
        source = self._source_record()
        if not source:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Canonical Employee Evidence"),
            "res_model": self.source_model,
            "res_id": self.source_id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_employee(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee"),
            "res_model": "hr.employee",
            "res_id": self.employee_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_related_vehicle(self):
        self.ensure_one()
        if not self.related_vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle"),
            "res_model": "fleet.vehicle",
            "res_id": self.related_vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_attachments(self):
        self.ensure_one()
        source = self._source_record()
        if source and hasattr(source, "action_view_attachments"):
            return source.action_view_attachments()
        return self.action_open_source()

    def action_open_activities(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Activities"),
            "res_model": "mail.activity",
            "view_mode": "list,form",
            "domain": [("res_model", "=", self.source_model), ("res_id", "=", self.source_id)],
        }

    def action_schedule_renewal_activity(self):
        source = self._source_record()
        if source and hasattr(source, "action_schedule_expiry_activity"):
            return source.action_schedule_expiry_activity()
        return False

    def action_mark_reminder_sent(self):
        raise UserError(_("Open the canonical source record to record notification evidence."))

    def action_renew_with_default_policy(self):
        source = self._source_record()
        if source and hasattr(source, "action_open_renewal_wizard"):
            return source.action_open_renewal_wizard()
        return self.action_open_source()

    @api.model
    def _cron_refresh_employee_document_status(self):
        for model_name in (
            "fleetone.driver.license",
            "fleetone.driver.certification",
        ):
            model = self.env[model_name].sudo()
            if hasattr(model, "_cron_update_expiry_state"):
                model._cron_update_expiry_state()
        return True

    @api.model
    def _cron_schedule_expiry_activities(self):
        for model_name in (
            "fleetone.driver.license",
            "fleetone.driver.certification",
        ):
            model = self.env[model_name].sudo()
            if hasattr(model, "_cron_schedule_expiry_activities"):
                model._cron_schedule_expiry_activities()
        return True

