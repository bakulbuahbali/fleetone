# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetoneUnitLicense(models.Model):
    _name = "fleetone.unit.license"
    _description = "FleetOne Unit License / Permit"
    _inherit = ["fleetone.license.mixin"]
    _order = "expiry_date asc, vehicle_id, name, id desc"
    _rec_name = "name"

    vehicle_id = fields.Many2one(
        comodel_name="fleet.vehicle",
        string="Vehicle",
        required=True,
        tracking=True,
        index=True,
        ondelete="restrict",
        help="Vehicle / unit that owns this license or permit.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        related="vehicle_id.company_id",
        store=True,
        readonly=True,
        index=True,
        default=None,
    )

    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    driver_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Assigned Driver",
        tracking=True,
        help="Optional assigned driver related to this vehicle document.",
    )
    vendor_id = fields.Many2one(
        comodel_name="res.partner",
        string="Vendor / Partner",
        tracking=True,
        help="Vendor, external authority, or partner related to this document.",
    )
    responsible_user_id = fields.Many2one(
        comodel_name="res.users",
        string='Vehicle License Owner',
        default=lambda self: self.env.user,
        tracking=True,
        help="User responsible for maintaining and renewing this document.",
    )

    license_type_id = fields.Many2one(
        comodel_name="fleetone.license.type",
        string="License Type",
        tracking=True,
        index=True,
        help="Master license type used by this vehicle document.",
    )
    permit_type_id = fields.Many2one(
        comodel_name="fleetone.permit.type",
        string="Permit Type",
        tracking=True,
        index=True,
        help="Master permit type used by this vehicle document.",
    )
    document_type = fields.Selection(
        selection=[
            ("license", "License"),
            ("permit", "Permit"),
        ],
        string="Document Type",
        compute="_compute_document_type",
        store=True,
        readonly=True,
        index=True,
        help="Technical classification based on the selected master type.",
    )
    type_name = fields.Char(
        string="Type Name",
        compute="_compute_type_fields",
        store=True,
        readonly=True,
        help="Cached type name for reporting and searching.",
    )
    type_code = fields.Char(
        string="Type Code",
        compute="_compute_type_fields",
        store=True,
        readonly=True,
        help="Cached type code for reporting and searching.",
    )
    type_scope = fields.Selection(
        selection=[
            ("unit", "Unit / Vehicle"),
            ("employee", "Employee"),
            ("vendor", "Vendor / Partner"),
            ("mixed", "Mixed / Shared"),
        ],
        string="Type Scope",
        compute="_compute_type_fields",
        store=True,
        readonly=True,
        help="Cached scope from the selected permit type if applicable.",
    )
    compliance_level = fields.Selection(
        selection=[
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        string="Compliance Level",
        compute="_compute_type_fields",
        store=True,
        readonly=True,
        help="Compliance criticality inherited from the selected type.",
    )

    ownership_type = fields.Selection(
        selection=[
            ("owned", "Owned"),
            ("rented", "Rented / Leased"),
            ("contracted", "Contracted"),
            ("other", "Other"),
        ],
        string="Ownership Type",
        default="owned",
        tracking=True,
        index=True,
        help="Operational ownership type for the vehicle document context.",
    )
    source = fields.Selection(
        selection=[
            ("manual", "Manual Entry"),
            ("import", "Import"),
            ("integration", "Integration"),
            ("renewal", "Renewal"),
        ],
        string="Source",
        default="manual",
        tracking=True,
        index=True,
        help="Indicates how this record was created.",
    )
    priority = fields.Selection(
        selection=[
            ("0", "Low"),
            ("1", "Normal"),
            ("2", "High"),
            ("3", "Critical"),
        ],
        string="Priority",
        default="1",
        tracking=True,
        index=True,
        help="Operational priority for follow-up and renewal.",
    )

    renewal_required = fields.Boolean(
        string="Renewal Required",
        compute="_compute_business_flags",
        store=True,
        readonly=True,
        help="Indicates whether this document needs renewal handling.",
    )
    attachment_required = fields.Boolean(
        string="Attachment Required",
        compute="_compute_business_flags",
        store=True,
        readonly=True,
        help="Inherited requirement from the selected type.",
    )
    missing_attachment = fields.Boolean(
        string="Missing Attachment",
        compute="_compute_business_flags",
        store=True,
        readonly=True,
        help="Technical flag indicating that attachment is required but missing.",
    )
    overdue_severity = fields.Selection(
        selection=[
            ("none", "None"),
            ("warning", "Warning"),
            ("critical", "Critical"),
        ],
        string="Overdue Severity",
        compute="_compute_business_flags",
        store=True,
        readonly=True,
        help="Severity based on expiry and grace period rules.",
    )

    auto_renewable = fields.Boolean(
        string="Auto Renewable",
        default=False,
        tracking=True,
        help="Enable if this document can be renewed by a scheduled process or automated flow.",
    )
    last_reminder_date = fields.Date(
        string="Last Reminder Date",
        tracking=True,
        help="Last date when reminder was sent or logged.",
    )
    next_reminder_date = fields.Date(
        string="Next Reminder Date",
        compute="_compute_next_reminder_date",
        store=True,
        readonly=True,
        help="Next date when the document should be reminded based on expiry threshold.",
    )

    issue_country_id = fields.Many2one(
        comodel_name="res.country",
        string="Issue Country",
        tracking=True,
        help="Country where this document was issued.",
    )
    issue_state_id = fields.Many2one(
        comodel_name="res.country.state",
        string="Issue State / Province",
        tracking=True,
        help="State / province where this document was issued.",
    )

    amount = fields.Monetary(
        string="Amount",
        currency_field="currency_id",
        tracking=True,
        help="Optional fee, levy, or cost related to this document.",
    )
    cost_date = fields.Date(
        string="Cost Date",
        tracking=True,
        help="Accounting or operational date for the recorded amount.",
    )

    active_alert = fields.Boolean(
        string="Active Alert",
        compute="_compute_alert_fields",
        store=True,
        readonly=True,
        help="Technical flag indicating whether the record currently needs alerting.",
    )
    alert_message = fields.Char(
        string="Alert Message",
        compute="_compute_alert_fields",
        store=True,
        readonly=True,
        help="Short operational alert message derived from status and expiry.",
    )

    attachment_count = fields.Integer(
        string='Linked Document Attachments',
        compute="_compute_attachment_count",
        help="Number of attachments linked to this document.",
    )
    activity_count = fields.Integer(
        string="Activity Count",
        compute="_compute_activity_count",
        help="Number of scheduled activities for this document.",
    )

    _fleetone_unit_license_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "The document code must be unique per company.",
    )
    _fleetone_unit_license_vehicle_number_company_uniq = models.Constraint(
        "unique(company_id, vehicle_id, license_number)",
        "The license / permit number must be unique per vehicle and company.",
    )
    _fleetone_unit_license_amount_check = models.Constraint(
        "CHECK(amount >= 0)",
        "Amount must be greater than or equal to zero.",
    )

    @api.depends("license_type_id", "permit_type_id")
    def _compute_document_type(self):
        for record in self:
            if record.permit_type_id:
                record.document_type = "permit"
            elif record.license_type_id:
                record.document_type = "license"
            else:
                record.document_type = False

    @api.depends(
        "license_type_id.name",
        "license_type_id.code",
        "license_type_id.compliance_level",
        "permit_type_id.name",
        "permit_type_id.code",
        "permit_type_id.permit_scope",
        "permit_type_id.compliance_level",
    )
    def _compute_type_fields(self):
        for record in self:
            if record.permit_type_id:
                record.type_name = record.permit_type_id.name
                record.type_code = record.permit_type_id.code
                record.type_scope = record.permit_type_id.permit_scope
                record.compliance_level = record.permit_type_id.compliance_level
            elif record.license_type_id:
                record.type_name = record.license_type_id.name
                record.type_code = record.license_type_id.code
                record.type_scope = "unit"
                record.compliance_level = record.license_type_id.compliance_level
            else:
                record.type_name = False
                record.type_code = False
                record.type_scope = False
                record.compliance_level = "medium"

    @api.depends(
        "permit_type_id",
        "permit_type_id.requires_attachment",
        "permit_type_id.renewal_rule",
        "permit_type_id.grace_period_days",
        "permit_type_id.requires_expiry_date",
        "license_type_id",
        "license_type_id.requires_attachment",
        "license_type_id.renewal_rule",
        "license_type_id.requires_expiry_date",
        "status",
        "is_expired",
        "is_expiring_soon",
        "attachment_count",
        "expiry_date",
        "days_to_expiry",
    )
    def _compute_business_flags(self):
        for record in self:
            type_record = record._get_master_type_record()

            if type_record:
                attachment_required = bool(
                    getattr(type_record, "requires_attachment", False)
                )
                renewal_rule = getattr(type_record, "renewal_rule", "manual")
                requires_expiry_date = bool(
                    getattr(type_record, "requires_expiry_date", True)
                )
                grace_period_days = int(
                    getattr(type_record, "grace_period_days", 0) or 0
                )
            else:
                attachment_required = False
                renewal_rule = "manual"
                requires_expiry_date = True
                grace_period_days = 0

            record.attachment_required = attachment_required
            record.renewal_required = (
                requires_expiry_date and renewal_rule != "non_expiring"
            )
            record.missing_attachment = (
                attachment_required and record.attachment_count <= 0
            )

            if record.is_expired:
                if abs(record.days_to_expiry) > grace_period_days:
                    record.overdue_severity = "critical"
                else:
                    record.overdue_severity = "warning"
            elif record.is_expiring_soon:
                record.overdue_severity = "warning"
            else:
                record.overdue_severity = "none"

    @api.depends("expiry_alert_date", "last_reminder_date", "status", "active")
    def _compute_next_reminder_date(self):
        today = fields.Date.context_today(self)
        for record in self:
            if not record.active or record.status in ("cancelled", "archived"):
                record.next_reminder_date = False
            elif record.last_reminder_date and record.last_reminder_date >= today:
                record.next_reminder_date = fields.Date.add(
                    record.last_reminder_date, days=1
                )
            else:
                record.next_reminder_date = record.expiry_alert_date or today

    @api.depends(
        "status",
        "days_to_expiry",
        "is_expired",
        "is_expiring_soon",
        "missing_attachment",
        "renewal_required",
        "active",
    )
    def _compute_alert_fields(self):
        for record in self:
            if not record.active or record.status in ("cancelled", "archived"):
                record.active_alert = False
                record.alert_message = False
            elif record.missing_attachment:
                record.active_alert = True
                record.alert_message = _("Attachment is required.")
            elif record.is_expired:
                record.active_alert = True
                record.alert_message = _(
                    "Document is expired by %s day(s)."
                ) % abs(record.days_to_expiry)
            elif record.is_expiring_soon:
                record.active_alert = True
                if record.days_to_expiry == 0:
                    record.alert_message = _("Document expires today.")
                else:
                    record.alert_message = _(
                        "Document will expire in %s day(s)."
                    ) % record.days_to_expiry
            else:
                record.active_alert = False
                record.alert_message = False

    def _compute_attachment_count(self):
        grouped = self.env["ir.attachment"].read_group(
            [
                ("res_model", "=", self._name),
                ("res_id", "in", self.ids),
            ],
            ["res_id"],
            ["res_id"],
        )
        count_map = {
            group["res_id"]: group["res_id_count"]
            for group in grouped
            if group.get("res_id")
        }
        for record in self:
            record.attachment_count = count_map.get(record.id, 0)

    def _compute_activity_count(self):
        grouped = self.env["mail.activity"].read_group(
            [
                ("res_model", "=", self._name),
                ("res_id", "in", self.ids),
            ],
            ["res_id"],
            ["res_id"],
        )
        count_map = {
            group["res_id"]: group["res_id_count"]
            for group in grouped
            if group.get("res_id")
        }
        for record in self:
            record.activity_count = count_map.get(record.id, 0)

    @api.constrains("license_type_id", "permit_type_id")
    def _check_master_type_selection(self):
        for record in self:
            if not record.license_type_id and not record.permit_type_id:
                raise ValidationError(
                    _("Please select either a License Type or a Permit Type.")
                )
            if record.license_type_id and record.permit_type_id:
                raise ValidationError(
                    _("A vehicle document cannot use License Type and Permit Type at the same time.")
                )

    @api.constrains("license_type_id")
    def _check_license_type_applicability(self):
        for record in self:
            if record.license_type_id and not record.license_type_id.can_apply_to_unit:
                raise ValidationError(
                    _("The selected License Type is not applicable to units / vehicles.")
                )

    @api.constrains("permit_type_id")
    def _check_permit_type_applicability(self):
        for record in self:
            if record.permit_type_id and not record.permit_type_id.can_apply_to_unit:
                raise ValidationError(
                    _("The selected Permit Type is not applicable to units / vehicles.")
                )

    @api.constrains("permit_type_id", "vehicle_id")
    def _check_vehicle_link_requirement(self):
        for record in self:
            if (
                record.permit_type_id
                and getattr(record.permit_type_id, "requires_vehicle_link", False)
                and not record.vehicle_id
            ):
                raise ValidationError(
                    _("The selected Permit Type requires a linked vehicle.")
                )

    @api.constrains("attachment_required", "attachment_count")
    def _check_required_attachment(self):
        for record in self:
            if record.status not in ("draft", "archived", "cancelled") and record.attachment_required and record.attachment_count <= 0:
                raise ValidationError(
                    _("Attachment is required for this document type.")
                )

    @api.constrains("source", "auto_renewable")
    def _check_auto_renewable_consistency(self):
        for record in self:
            if record.auto_renewable and record.status in ("cancelled", "archived"):
                raise ValidationError(
                    _("Archived or cancelled documents cannot be marked as Auto Renewable.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals_list = []

        for vals in vals_list:
            prepared_vals = dict(vals)

            type_defaults = self._prepare_type_defaults_from_vals(prepared_vals)
            for key, value in type_defaults.items():
                prepared_vals.setdefault(key, value)

            if prepared_vals.get("license_number"):
                prepared_vals["license_number"] = prepared_vals["license_number"].strip()

            if prepared_vals.get("issued_by"):
                prepared_vals["issued_by"] = prepared_vals["issued_by"].strip()

            if prepared_vals.get("issuing_location"):
                prepared_vals["issuing_location"] = prepared_vals["issuing_location"].strip()

            if not prepared_vals.get("driver_id"):
                driver_id = self._guess_driver_from_vals(prepared_vals)
                if driver_id:
                    prepared_vals["driver_id"] = driver_id

            prepared_vals_list.append(prepared_vals)

        records = super().create(prepared_vals_list)
        return records

    def write(self, vals):
        vals = dict(vals)

        if vals.get("license_number"):
            vals["license_number"] = vals["license_number"].strip()

        if vals.get("issued_by"):
            vals["issued_by"] = vals["issued_by"].strip()

        if vals.get("issuing_location"):
            vals["issuing_location"] = vals["issuing_location"].strip()

        type_defaults = {}
        if "license_type_id" in vals or "permit_type_id" in vals:
            type_defaults = self._prepare_type_defaults_from_vals(vals)

        merged_vals = dict(type_defaults)
        merged_vals.update(vals)

        return super().write(merged_vals)

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for record in self:
            if not record.vehicle_id:
                continue
            guessed_driver_id = record._guess_driver_from_vehicle(record.vehicle_id)
            if guessed_driver_id and not record.driver_id:
                record.driver_id = guessed_driver_id

    @api.onchange("license_type_id", "permit_type_id")
    def _onchange_master_type(self):
        for record in self:
            if record.license_type_id and record.permit_type_id:
                record.permit_type_id = False

            if record.permit_type_id and record.license_type_id:
                record.license_type_id = False

            type_record = record._get_master_type_record()
            if not type_record:
                continue

            if not record.name:
                record.name = record._build_record_name(
                    vehicle=record.vehicle_id,
                    type_name=getattr(type_record, "name", False),
                    number=record.license_number,
                )

            if not record.issue_date and getattr(type_record, "requires_issue_date", False):
                record.issue_date = fields.Date.context_today(record)

            if (
                not record.expiry_date
                and getattr(type_record, "requires_expiry_date", False)
                and getattr(type_record, "renewal_rule", "manual") != "non_expiring"
            ):
                record.expiry_date = record._get_default_expiry_date_from_type(type_record)

            if not record.issued_by and getattr(type_record, "authority_name", False):
                record.issued_by = type_record.authority_name

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)

        default_vehicle_id = self.env.context.get("default_vehicle_id")
        default_license_type_id = self.env.context.get("default_license_type_id")
        default_permit_type_id = self.env.context.get("default_permit_type_id")

        if default_vehicle_id and "vehicle_id" in fields_list:
            values["vehicle_id"] = default_vehicle_id

        if default_license_type_id and "license_type_id" in fields_list:
            values["license_type_id"] = default_license_type_id

        if default_permit_type_id and "permit_type_id" in fields_list:
            values["permit_type_id"] = default_permit_type_id

        if values.get("vehicle_id") and not values.get("driver_id") and "driver_id" in fields_list:
            guessed_driver_id = self._guess_driver_from_vals(values)
            if guessed_driver_id:
                values["driver_id"] = guessed_driver_id

        type_defaults = self._prepare_type_defaults_from_vals(values)
        for key, value in type_defaults.items():
            if key in fields_list and not values.get(key):
                values[key] = value

        return values

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = [
                "|",
                "|",
                "|",
                ("name", operator, name),
                ("code", operator, name),
                ("license_number", operator, name),
                ("type_name", operator, name),
            ] + domain
        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    def _generate_mixin_code(self, vals):
        company_id = vals.get("company_id")
        if not company_id and vals.get("vehicle_id"):
            vehicle = self.env["fleet.vehicle"].browse(vals["vehicle_id"])
            company_id = vehicle.company_id.id

        sequence_code = "fleetone.unit.license"
        if company_id:
            return (
                self.env["ir.sequence"]
                .with_company(company_id)
                .next_by_code(sequence_code)
                or _("New")
            )
        return self.env["ir.sequence"].next_by_code(sequence_code) or _("New")

    def _build_default_name_from_vals(self, vals):
        vehicle = False
        if vals.get("vehicle_id"):
            vehicle = self.env["fleet.vehicle"].browse(vals["vehicle_id"])

        type_name = False
        if vals.get("license_type_id"):
            type_name = self.env["fleetone.license.type"].browse(
                vals["license_type_id"]
            ).name
        elif vals.get("permit_type_id"):
            type_name = self.env["fleetone.permit.type"].browse(
                vals["permit_type_id"]
            ).name

        number = (vals.get("license_number") or "").strip()
        return self._build_record_name(
            vehicle=vehicle,
            type_name=type_name,
            number=number,
        )

    def _build_record_name(self, vehicle=False, type_name=False, number=False):
        parts = []
        if vehicle:
            parts.append(vehicle.display_name)
        if type_name:
            parts.append(type_name)
        if number:
            parts.append(number)
        if parts:
            return " - ".join(parts)
        return _("New Unit License / Permit")

    def _get_master_type_record(self):
        self.ensure_one()
        if self.permit_type_id:
            return self.permit_type_id
        if self.license_type_id:
            return self.license_type_id
        return False

    @api.model
    def _prepare_type_defaults_from_vals(self, vals):
        defaults = {}
        type_record = False

        if vals.get("permit_type_id"):
            type_record = self.env["fleetone.permit.type"].browse(vals["permit_type_id"])
        elif vals.get("license_type_id"):
            type_record = self.env["fleetone.license.type"].browse(vals["license_type_id"])

        if not type_record or not type_record.exists():
            return defaults

        if not vals.get("issue_date") and getattr(type_record, "requires_issue_date", False):
            defaults["issue_date"] = fields.Date.context_today(self)

        if (
            not vals.get("expiry_date")
            and getattr(type_record, "requires_expiry_date", False)
            and getattr(type_record, "renewal_rule", "manual") != "non_expiring"
        ):
            defaults["expiry_date"] = self._get_default_expiry_date_from_type(type_record)

        if not vals.get("issued_by") and getattr(type_record, "authority_name", False):
            defaults["issued_by"] = type_record.authority_name

        return defaults

    @api.model
    def _get_default_expiry_date_from_type(self, type_record):
        today = fields.Date.context_today(self)
        validity_value = int(getattr(type_record, "default_validity_value", 0) or 0)
        validity_unit = getattr(type_record, "validity_unit", "years")
        renewal_rule = getattr(type_record, "renewal_rule", "manual")

        if validity_value <= 0:
            return False

        if renewal_rule == "fixed_days" or validity_unit == "days":
            return fields.Date.add(today, days=validity_value)
        if renewal_rule == "fixed_months" or validity_unit == "months":
            return fields.Date.add(today, months=validity_value)
        return fields.Date.add(today, years=validity_value)

    @api.model
    def _guess_driver_from_vals(self, vals):
        vehicle_id = vals.get("vehicle_id")
        if not vehicle_id:
            return False
        vehicle = self.env["fleet.vehicle"].browse(vehicle_id)
        return self._guess_driver_from_vehicle(vehicle)

    @api.model
    def _guess_driver_from_vehicle(self, vehicle):
        if not vehicle or not vehicle.exists():
            return False

        candidate_fields = [
            "driver_id",
            "employee_id",
            "current_driver_id",
            "assigned_driver_id",
        ]
        for field_name in candidate_fields:
            if vehicle._fields.get(field_name):
                candidate = vehicle[field_name]
                if candidate:
                    return candidate.id
        return False

    def action_open_vehicle(self):
        self.ensure_one()
        if not self.vehicle_id:
            raise UserError(_("No vehicle is linked to this document."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_attachments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Attachments"),
            "res_model": "ir.attachment",
            "view_mode": "list,form",
            "domain": [
                ("res_model", "=", self._name),
                ("res_id", "=", self.id),
            ],
            "context": {
                "default_res_model": self._name,
                "default_res_id": self.id,
            },
        }

    def action_open_activities(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Activities"),
            "res_model": "mail.activity",
            "view_mode": "list,form",
            "domain": [
                ("res_model", "=", self._name),
                ("res_id", "=", self.id),
            ],
            "context": {
                "default_res_model": self._name,
                "default_res_id": self.id,
            },
        }

    def action_schedule_renewal_activity(self):
        activity_type = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not activity_type:
            raise UserError(_("Default To-Do activity type was not found."))

        for record in self:
            summary = _("Renew %s") % (record.name or record.license_number or _("Document"))
            note = _(
                "This vehicle document requires renewal follow-up.\n"
                "Vehicle: %s\n"
                "Status: %s\n"
                "Days to Expiry: %s"
            ) % (
                record.vehicle_id.display_name or "-",
                record._get_display_status_label(),
                record.days_to_expiry,
            )
            self.env["mail.activity"].create({
                "activity_type_id": activity_type.id,
                "res_model_id": self.env["ir.model"]._get_id(self._name),
                "res_id": record.id,
                "summary": summary,
                "note": note,
                "user_id": (record.responsible_user_id or self.env.user).id,
                "date_deadline": fields.Date.context_today(self),
            })
        return True

    def action_mark_reminder_sent(self):
        self.write({
            "last_reminder_date": fields.Date.context_today(self),
        })
        return True

    def action_renew_with_default_policy(self):
        for record in self:
            type_record = record._get_master_type_record()
            if not type_record:
                raise UserError(_("Cannot renew document because no master type is selected."))

            if getattr(type_record, "renewal_rule", "manual") == "non_expiring":
                raise UserError(_("This document type is configured as Non Expiring."))

            new_expiry_date = record._get_default_expiry_date_from_type(type_record)
            record.action_renew_document(
                renewal_date=fields.Date.context_today(record),
                new_expiry_date=new_expiry_date,
            )
        return True

    @api.model
    def _cron_refresh_unit_document_status(self):
        records = self.search([("active", "=", True)])
        records._compute_attachment_count()
        return records._cron_refresh_lifecycle_status()

    @api.model
    def _cron_schedule_expiry_activities(self):
        records = self.search([
            ("active", "=", True),
            ("status", "in", ["expiring", "expired"]),
        ])
        for record in records:
            existing_count = self.env["mail.activity"].search_count([
                ("res_model", "=", self._name),
                ("res_id", "=", record.id),
                ("summary", "=", _("Renew %s") % (record.name or record.license_number or _("Document"))),
            ])
            if not existing_count:
                record.action_schedule_renewal_activity()
        return {"processed_count": len(records)}

