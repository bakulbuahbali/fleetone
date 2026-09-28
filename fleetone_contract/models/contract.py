# -*- coding: utf-8 -*-
"""Enterprise FleetOne Contract header and protected lifecycle."""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_contract_operation,
    require_contract_manager,
    require_contract_user,
    require_contract_viewer,
)


class FleetOneContract(models.Model):
    _name = "fleetone.contract"
    _description = "FleetOne Contract"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_start desc, id desc"
    _rec_name = "name"

    # ---------------------------------------------------------------------
    # Identity / counterparties
    # ---------------------------------------------------------------------
    name = fields.Char(
        string="Contract Name",
        required=True,
        tracking=True,
        index=True,
        help="Human-readable agreement name or operational purpose.",
    )
    contract_code = fields.Char(
        string="Contract Code",
        required=True,
        copy=False,
        readonly=True,
        tracking=True,
        index=True,
        help="Stable FleetOne Contract Code. FleetWise uses Contract Code on Unit Master.",
    )
    external_reference = fields.Char(string="External Reference", tracking=True, index=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    active = fields.Boolean(default=True, tracking=True)
    contract_type_id = fields.Many2one(
        "fleetone.contract.type",
        string="Contract Type",
        required=True,
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Counterparty",
        required=True,
        ondelete="restrict",
        tracking=True,
        index=True,
        help="Customer, lessor, lessee, supplier, project partner or other agreement counterparty.",
    )
    vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="FleetOne Vendor",
        ondelete="restrict",
        tracking=True,
        help="Optional canonical FleetOne Vendor when the counterparty is a supplier/service vendor.",
    )
    vendor_contract_id = fields.Many2one(
        "fleetone.vendor.contract",
        string="Vendor Sub-Agreement",
        ondelete="set null",
        tracking=True,
        help="Optional predecessor-owned Vendor Contract linked into this enterprise Contract.",
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Contract Owner",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        tracking=True,
        domain="[('share', '=', False)]",
    )
    department_id = fields.Many2one(
        "fleetone.department",
        string="Department",
        ondelete="restrict",
        tracking=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    location_id = fields.Many2one(
        "fleetone.location",
        string="Default Location",
        ondelete="restrict",
        tracking=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )

    _uniq_contract_code_company = models.Constraint(
        "UNIQUE(contract_code, company_id)",
        "Contract Code must be unique per company.",
    )

    # ---------------------------------------------------------------------
    # Lifecycle / dates / renewal
    # ---------------------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("on_hold", "On Hold"),
            ("expired", "Expired"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    stage_id = fields.Many2one(
        "fleetone.contract.stage",
        string="Stage",
        readonly=True,
        copy=False,
        index=True,
    )
    date_start = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    date_end = fields.Date(tracking=True, index=True)
    notice_days = fields.Integer(default=30, tracking=True)
    notice_date = fields.Date(compute="_compute_date_metrics", store=True, index=True)
    days_remaining = fields.Integer(compute="_compute_live_metrics")
    is_expiring = fields.Boolean(compute="_compute_live_metrics", search="_search_is_expiring")
    auto_renew = fields.Boolean(default=False, tracking=True)
    renewal_date = fields.Date(tracking=True, index=True)
    renewal_of_id = fields.Many2one(
        "fleetone.contract",
        string="Renewal Of",
        ondelete="restrict",
        copy=False,
        index=True,
    )
    renewal_ids = fields.One2many("fleetone.contract", "renewal_of_id", string="Renewals", readonly=True)
    activated_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    activated_at = fields.Datetime(readonly=True, copy=False)
    closed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    closed_at = fields.Datetime(readonly=True, copy=False)
    close_reason = fields.Text(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    # ---------------------------------------------------------------------
    # Commercial / SLA
    # ---------------------------------------------------------------------
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    contract_value = fields.Monetary(currency_field="currency_id", tracking=True)
    commercial_basis = fields.Selection(
        [
            ("fixed", "Fixed"),
            ("hour", "Per Hour"),
            ("day", "Per Day"),
            ("week", "Per Week"),
            ("month", "Per Month"),
            ("mile", "Per Mile"),
            ("km", "Per Kilometer"),
            ("unit", "Per Unit"),
            ("custom", "Custom"),
        ],
        default="fixed",
        required=True,
        tracking=True,
    )
    base_rate = fields.Monetary(currency_field="currency_id", tracking=True)
    minimum_charge = fields.Monetary(currency_field="currency_id", tracking=True)
    maximum_charge = fields.Monetary(currency_field="currency_id", tracking=True)
    included_quantity = fields.Float(tracking=True)
    overage_rate = fields.Monetary(currency_field="currency_id", tracking=True)
    discount_pct = fields.Float(digits=(16, 4), tracking=True)
    billing_cycle = fields.Selection(
        [
            ("once", "One Time"),
            ("weekly", "Weekly"),
            ("monthly", "Monthly"),
            ("quarterly", "Quarterly"),
            ("annual", "Annual"),
            ("usage", "Usage Based"),
        ],
        default="monthly",
        tracking=True,
    )
    sla_enabled = fields.Boolean(default=False, tracking=True)
    sla_response_hours = fields.Float(tracking=True)
    sla_resolution_hours = fields.Float(tracking=True)
    sla_availability_pct = fields.Float(digits=(16, 4), tracking=True)
    penalty_enabled = fields.Boolean(default=False, tracking=True)
    penalty_rate = fields.Monetary(currency_field="currency_id", tracking=True)
    terms = fields.Html(string="Terms / Clauses")
    notes = fields.Text(string="Internal Notes")

    # ---------------------------------------------------------------------
    # Owned details / evidence
    # ---------------------------------------------------------------------
    line_ids = fields.One2many("fleetone.contract.line", "contract_id", string="Scope / Commercial Lines", copy=True)
    vehicle_ids = fields.One2many("fleetone.contract.vehicle", "contract_id", string="Unit Coverage", copy=True)
    event_ids = fields.One2many("fleetone.contract.event", "contract_id", string="Audit Events", readonly=True, copy=False)

    line_count = fields.Integer(compute="_compute_counts")
    vehicle_count = fields.Integer(compute="_compute_counts")
    active_vehicle_count = fields.Integer(compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    renewal_count = fields.Integer(compute="_compute_counts")
    assignment_count = fields.Integer(compute="_compute_cross_domain_counts")
    trip_count = fields.Integer(compute="_compute_cross_domain_counts")
    repair_count = fields.Integer(compute="_compute_cross_domain_counts")
    tool_assignment_count = fields.Integer(compute="_compute_cross_domain_counts")
    purchase_order_count = fields.Integer(compute="_compute_cross_domain_counts")
    tracker_history_count = fields.Integer(compute="_compute_cross_domain_counts")

    @api.depends("date_end", "notice_days")
    def _compute_date_metrics(self):
        for record in self:
            record.notice_date = (
                record.date_end - timedelta(days=record.notice_days)
                if record.date_end and record.notice_days >= 0
                else False
            )

    @api.depends("date_end", "notice_date", "state")
    def _compute_live_metrics(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.days_remaining = (record.date_end - today).days if record.date_end else 0
            record.is_expiring = bool(
                record.state in ("active", "on_hold")
                and record.date_end
                and record.notice_date
                and record.notice_date <= today <= record.date_end
            )

    @api.model
    def _search_is_expiring(self, operator, value):
        if operator not in ("=", "!=") or not isinstance(value, bool):
            raise ValidationError(_("Unsupported search operator for Expiring."))
        today = fields.Date.context_today(self)
        positive = [
            ("state", "in", ("active", "on_hold")),
            ("notice_date", "!=", False),
            ("notice_date", "<=", today),
            ("date_end", ">=", today),
        ]
        wants_positive = (operator == "=" and value) or (operator == "!=" and not value)
        if wants_positive:
            return positive
        positive_ids = self.search(positive).ids
        return [("id", "not in", positive_ids)]

    @api.depends("line_ids", "vehicle_ids", "vehicle_ids.active", "vehicle_ids.date_start", "vehicle_ids.date_end", "event_ids", "renewal_ids")
    def _compute_counts(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.line_count = len(record.line_ids)
            record.vehicle_count = len(record.vehicle_ids)
            record.active_vehicle_count = len(record.vehicle_ids.filtered(lambda row: row._is_effective_on(today)))
            record.event_count = len(record.event_ids)
            record.renewal_count = len(record.renewal_ids)

    def _compute_cross_domain_counts(self):
        for record in self:
            record.assignment_count = self.env["fleetone.assignment"].search_count([("contract_id", "=", record.id)])
            record.trip_count = self.env["fleetone.trip"].search_count([("contract_id", "=", record.id)])
            record.repair_count = self.env["fleetone.repair.order"].search_count([("contract_id", "=", record.id)])
            record.tool_assignment_count = self.env["fleetone.tool.assignment"].search_count([("contract_id", "=", record.id)])
            record.purchase_order_count = self.env["purchase.order"].search_count([("fleetone_contract_id", "=", record.id)])
            record.tracker_history_count = self.env["fleetone.tracker.history"].search_count([("contract_id", "=", record.id)])

    @api.constrains("date_start", "date_end", "renewal_date")
    def _check_dates(self):
        for record in self:
            if record.date_end and record.date_end < record.date_start:
                raise ValidationError(_("Contract End Date cannot precede Start Date."))
            if record.renewal_date and record.date_end and record.renewal_date > record.date_end:
                raise ValidationError(_("Renewal Date cannot be later than Contract End Date."))

    @api.constrains(
        "notice_days",
        "contract_value",
        "base_rate",
        "minimum_charge",
        "maximum_charge",
        "included_quantity",
        "overage_rate",
        "discount_pct",
        "sla_response_hours",
        "sla_resolution_hours",
        "sla_availability_pct",
        "penalty_rate",
    )
    def _check_nonnegative_values(self):
        for record in self:
            values = {
                _("Notice Days"): record.notice_days,
                _("Contract Value"): record.contract_value,
                _("Base Rate"): record.base_rate,
                _("Minimum Charge"): record.minimum_charge,
                _("Maximum Charge"): record.maximum_charge,
                _("Included Quantity"): record.included_quantity,
                _("Overage Rate"): record.overage_rate,
                _("Discount %"): record.discount_pct,
                _("SLA Response Hours"): record.sla_response_hours,
                _("SLA Resolution Hours"): record.sla_resolution_hours,
                _("SLA Availability %"): record.sla_availability_pct,
                _("Penalty Rate"): record.penalty_rate,
            }
            for label, value in values.items():
                if value < 0:
                    raise ValidationError(_("%(label)s cannot be negative.", label=label))
            if record.discount_pct > 100:
                raise ValidationError(_("Discount cannot exceed 100%."))
            if record.sla_availability_pct > 100:
                raise ValidationError(_("SLA Availability cannot exceed 100%."))
            if record.maximum_charge and record.minimum_charge > record.maximum_charge:
                raise ValidationError(_("Minimum Charge cannot exceed Maximum Charge."))

    @api.constrains("company_id", "contract_type_id", "partner_id", "vendor_id", "vendor_contract_id", "department_id", "location_id")
    def _check_company_scope(self):
        for record in self:
            for related, label in (
                (record.contract_type_id, _("Contract Type")),
                (record.vendor_id, _("Vendor")),
                (record.vendor_contract_id, _("Vendor Contract")),
                (record.department_id, _("Department")),
                (record.location_id, _("Location")),
            ):
                if related and "company_id" in related._fields and related.company_id and related.company_id != record.company_id:
                    raise ValidationError(_("%(label)s must be shared or belong to the Contract company.", label=label))
            if record.partner_id.company_id and record.partner_id.company_id != record.company_id:
                raise ValidationError(_("Counterparty must be shared or belong to the Contract company."))
            if record.vendor_id and record.vendor_id.partner_id != record.partner_id:
                raise ValidationError(_("Counterparty must match the selected FleetOne Vendor partner."))
            if record.vendor_contract_id and record.vendor_contract_id.partner_id != record.partner_id:
                raise ValidationError(_("Vendor Sub-Agreement partner must match the Contract Counterparty."))

    @api.onchange("contract_type_id")
    def _onchange_contract_type_defaults(self):
        for record in self:
            ctype = record.contract_type_id
            if not ctype:
                continue
            record.notice_days = ctype.default_notice_days
            record.sla_response_hours = ctype.default_sla_response_hours
            record.sla_resolution_hours = ctype.default_sla_resolution_hours
            if ctype.default_sla_response_hours or ctype.default_sla_resolution_hours:
                record.sla_enabled = True

    @api.onchange("vendor_id")
    def _onchange_vendor_id(self):
        for record in self:
            if record.vendor_id:
                record.partner_id = record.vendor_id.partner_id

    @api.model_create_multi
    def create(self, vals_list):
        require_contract_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Contracts must be created in Draft."))
            if not vals.get("contract_code") or vals.get("contract_code") in ("New", "/"):
                vals["contract_code"] = self.env["ir.sequence"].next_by_code("fleetone.contract") or "New"
            if not vals.get("stage_id"):
                stage = self._find_stage("draft", vals.get("company_id") or self.env.company.id)
                if stage:
                    vals["stage_id"] = stage.id
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company_scope()
        for record in records:
            record._create_event("created", _("Contract created."))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_contract_operation(self.env)
        if not internal:
            require_contract_user(self.env)
            protected = {
                "state", "stage_id", "contract_code", "activated_by_id", "activated_at",
                "closed_by_id", "closed_at", "close_reason", "cancel_reason", "renewal_of_id",
            }
            if protected.intersection(vals):
                raise AccessError(_("Contract lifecycle/evidence fields can only change through controlled actions."))
            if any(record.state in ("closed", "cancelled") for record in self):
                allowed = {"notes", "active"}
                if set(vals) - allowed:
                    raise AccessError(_("Closed or Cancelled Contracts are operationally locked."))
            locked = {"company_id", "contract_type_id", "partner_id", "vendor_id", "vendor_contract_id", "date_start"}
            if locked.intersection(vals) and any(record.state not in ("draft",) for record in self):
                raise AccessError(_("Contract identity, counterparty and start date are locked after activation."))
        result = super().write(vals)
        self._check_company_scope()
        if not internal and vals:
            for record in self:
                record._create_event("updated", _("Contract details updated: %s") % ", ".join(sorted(vals)))
        return result

    def unlink(self):
        require_contract_manager(self.env)
        for record in self:
            if record.state != "draft":
                raise UserError(_("Only Draft Contracts may be deleted."))
            lifecycle = record.event_ids.filtered(lambda event: event.event_type not in ("created", "updated"))
            if lifecycle:
                raise UserError(_("Contracts with lifecycle evidence cannot be deleted."))
        return super().unlink()

    @api.model
    def _find_stage(self, state_key, company_id):
        return self.env["fleetone.contract.stage"].search(
            [
                ("state_key", "=", state_key),
                ("active", "=", True),
                "|", ("company_id", "=", company_id), ("company_id", "=", False),
            ],
            order="company_id desc, sequence, id",
            limit=1,
        )

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _set_state(self, state, extra_vals=None):
        self.ensure_one()
        values = dict(extra_vals or {})
        values["state"] = state
        stage = self._find_stage(state, self.company_id.id)
        if stage:
            values["stage_id"] = stage.id
        return self._internal_write(values)

    def _create_event(self, event_type, message, reason=None, vehicle=None, source_model=None, source_res_id=None):
        self.ensure_one()
        return self.env["fleetone.contract.event"].sudo().with_context(**internal_context()).create({
            "contract_id": self.id,
            "company_id": self.company_id.id,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "message": message,
            "reason": reason,
            "vehicle_id": vehicle.id if vehicle else False,
            "source_model": source_model,
            "source_res_id": source_res_id or 0,
        })

    def _validate_before_activation(self):
        for record in self:
            record._check_company_scope()
            if record.date_end and record.date_end < record.date_start:
                raise ValidationError(_("Contract date range is invalid."))
            if record.contract_type_id.require_unit_coverage and not record.vehicle_ids:
                raise ValidationError(_("This Contract Type requires at least one Unit Coverage row."))
            record.line_ids._validate_line_company_scope()
            record.vehicle_ids._validate_coverage()
        return True

    def _is_effective_on(self, check_date=None):
        self.ensure_one()
        check_date = check_date or fields.Date.context_today(self)
        return bool(
            self.state in ("active", "on_hold")
            and self.date_start <= check_date
            and (not self.date_end or check_date <= self.date_end)
        )

    def _validate_resource(self, *, vehicle=None, check_date=None, allow_hold=False):
        """Owner-safe reusable gate for predecessor operations linked to a Contract."""
        self.ensure_one()
        check_date = check_date or fields.Date.context_today(self)
        allowed_states = ("active", "on_hold") if allow_hold else ("active",)
        if self.state not in allowed_states:
            raise ValidationError(_("Contract %(contract)s is not operationally active.", contract=self.display_name))
        if check_date < self.date_start or (self.date_end and check_date > self.date_end):
            raise ValidationError(_("Contract %(contract)s is outside its effective date range.", contract=self.display_name))
        if vehicle:
            if vehicle.company_id != self.company_id:
                raise ValidationError(_("Unit and Contract must belong to the same company."))
            coverages = self.vehicle_ids.filtered(lambda row: row.vehicle_id == vehicle and row._is_effective_on(check_date))
            if self.contract_type_id.require_unit_coverage and not coverages:
                raise ValidationError(_("Unit %(unit)s is not covered by Contract %(contract)s.", unit=vehicle.display_name, contract=self.display_name))
        return True

    # ------------------------------------------------------------------
    # Workflow actions
    # ------------------------------------------------------------------
    def action_activate(self):
        require_contract_manager(self.env)
        for record in self:
            if record.state != "draft":
                raise UserError(_("Only Draft Contracts can be activated."))
            record._validate_before_activation()
            record._set_state("active", {"activated_by_id": self.env.user.id, "activated_at": fields.Datetime.now()})
            record._create_event("activated", _("Contract activated."))
        return True

    def action_hold(self):
        require_contract_manager(self.env)
        for record in self:
            if record.state != "active":
                raise UserError(_("Only Active Contracts can be placed On Hold."))
            record._set_state("on_hold")
            record._create_event("held", _("Contract placed On Hold."))
        return True

    def action_resume(self):
        require_contract_manager(self.env)
        for record in self:
            if record.state != "on_hold":
                raise UserError(_("Only On Hold Contracts can be resumed."))
            record._validate_before_activation()
            record._set_state("active")
            record._create_event("resumed", _("Contract resumed."))
        return True

    def action_mark_expired(self):
        require_contract_manager(self.env)
        today = fields.Date.context_today(self)
        for record in self:
            if record.state not in ("active", "on_hold"):
                raise UserError(_("Only Active or On Hold Contracts can be marked Expired."))
            if record.date_end and record.date_end > today:
                raise ValidationError(_("A Contract cannot be marked Expired before its End Date."))
            record._set_state("expired", {"closed_by_id": self.env.user.id, "closed_at": fields.Datetime.now()})
            record._create_event("expired", _("Contract marked Expired."))
        return True

    def action_open_close_wizard(self):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.state in ("closed", "cancelled"):
            raise UserError(_("This Contract is already terminal."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Close / Cancel Contract"),
            "res_model": "fleetone.contract.close.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_contract_id": self.id, "default_close_date": fields.Date.context_today(self)},
        }

    def action_open_renew_wizard(self):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.state not in ("active", "on_hold", "expired", "closed"):
            raise UserError(_("Only an established Contract can be renewed."))
        default_start = (self.date_end + timedelta(days=1)) if self.date_end else fields.Date.context_today(self)
        return {
            "type": "ir.actions.act_window",
            "name": _("Renew Contract"),
            "res_model": "fleetone.contract.renew.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_contract_id": self.id, "default_new_start": default_start},
        }

    def action_open_mass_assign_wizard(self):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.state not in ("draft", "active", "on_hold"):
            raise UserError(_("Unit coverage can only be prepared for Draft, Active, or On Hold Contracts."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Assign Units to Contract"),
            "res_model": "fleetone.contract.mass.assign.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_contract_id": self.id, "default_date_start": self.date_start, "default_date_end": self.date_end},
        }

    def _close_contract(self, close_date, reason, cancel=False):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.state in ("closed", "cancelled"):
            raise UserError(_("This Contract is already terminal."))
        if not reason or not reason.strip():
            raise ValidationError(_("A closure/cancellation reason is required."))
        terminal_state = "cancelled" if cancel else "closed"
        values = {
            "closed_by_id": self.env.user.id,
            "closed_at": fields.Datetime.now(),
            "cancel_reason" if cancel else "close_reason": reason.strip(),
        }
        if close_date and (not self.date_end or close_date < self.date_end):
            values["date_end"] = close_date
        self._set_state(terminal_state, values)
        self.vehicle_ids._close_open_coverage(close_date, reason)
        self._create_event(terminal_state, _("Contract %s.") % ("cancelled" if cancel else "closed"), reason=reason.strip())
        return True

    # ------------------------------------------------------------------
    # Smart/body actions
    # ------------------------------------------------------------------
    def _open_related(self, model, domain, title, view_mode="list,form"):
        self.ensure_one()
        require_contract_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": title, "res_model": model, "view_mode": view_mode, "domain": domain}

    def action_view_lines(self):
        return self._open_related("fleetone.contract.line", [("contract_id", "=", self.id)], _("Contract Scope / Commercial Lines"), "list,form,pivot,graph")

    def action_view_vehicle_coverage(self):
        return self._open_related("fleetone.contract.vehicle", [("contract_id", "=", self.id)], _("Unit Coverage"), "list,form,calendar")

    def action_view_units(self):
        return self._open_related("fleet.vehicle", [("id", "in", self.vehicle_ids.mapped("vehicle_id").ids)], _("Covered Units"), "kanban,list,form")

    def action_view_events(self):
        return self._open_related("fleetone.contract.event", [("contract_id", "=", self.id)], _("Contract Audit Events"))

    def action_view_renewals(self):
        return self._open_related("fleetone.contract", [("renewal_of_id", "=", self.id)], _("Contract Renewals"), "list,form,kanban,calendar")

    def action_view_assignments(self):
        return self._open_related("fleetone.assignment", [("contract_id", "=", self.id)], _("Contract Assignments"), "list,form,kanban,calendar")

    def action_view_trips(self):
        return self._open_related("fleetone.trip", [("contract_id", "=", self.id)], _("Contract Trips"), "list,form,kanban,calendar")

    def action_view_repairs(self):
        return self._open_related("fleetone.repair.order", [("contract_id", "=", self.id)], _("Contract Repair Orders"), "list,form,kanban")

    def action_view_tool_assignments(self):
        return self._open_related("fleetone.tool.assignment", [("contract_id", "=", self.id)], _("Contract Tool Custody"), "list,form,kanban,calendar")

    def action_view_purchase_orders(self):
        return self._open_related("purchase.order", [("fleetone_contract_id", "=", self.id)], _("Contract Purchase Orders"), "list,form")

    def action_view_tracker_history(self):
        return self._open_related("fleetone.tracker.history", [("contract_id", "=", self.id)], _("Contract Tracker Evidence"), "list,form")

    def action_open_counterparty(self):
        self.ensure_one()
        require_contract_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Counterparty"), "res_model": "res.partner", "res_id": self.partner_id.id, "view_mode": "form", "target": "current"}

    def action_print_contract(self):
        self.ensure_one()
        require_contract_viewer(self.env)
        report = "fleetone_contract.action_report_contract_closure" if self.state in ("expired", "closed", "cancelled") else "fleetone_contract.action_report_contract_summary"
        return self.env.ref(report).report_action(self)

    # ------------------------------------------------------------------
    # Scheduler
    # ------------------------------------------------------------------
    @api.model
    def _cron_contract_notice_review(self):
        today = fields.Date.context_today(self)
        candidates = self.search([
            ("state", "in", ("active", "on_hold")),
            ("notice_date", "!=", False),
            ("notice_date", "<=", today),
        ])
        activity_type = self.env.ref("fleetone_contract.mail_activity_type_contract_notice", raise_if_not_found=False)
        if activity_type:
            Activity = self.env["mail.activity"]
            model_id = self.env["ir.model"]._get_id(self._name)
            for contract in candidates:
                exists = Activity.search_count([
                    ("res_model_id", "=", model_id), ("res_id", "=", contract.id),
                    ("activity_type_id", "=", activity_type.id), ("user_id", "=", contract.responsible_user_id.id),
                ])
                if not exists:
                    contract.activity_schedule(
                        activity_type_id=activity_type.id,
                        user_id=contract.responsible_user_id.id,
                        summary=_("Contract notice / renewal review"),
                        note=_("Contract %(contract)s is inside its notice window.", contract=contract.display_name),
                    )
        expired = candidates.filtered(lambda record: record.date_end and record.date_end < today)
        for contract in expired:
            contract._set_state("expired", {"closed_at": fields.Datetime.now()})
            contract._create_event("expired", _("Contract automatically marked Expired by notice review."))
        return True

