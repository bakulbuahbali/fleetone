# -*- coding: utf-8 -*-
"""Enterprise extension of the canonical FleetOne Cost Code.

`fleetone_base` remains the single persistent owner of `fleetone.cost.code`.
This addon extends that table; it never creates a competing Cost Code master.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneCostTag(models.Model):
    _name = "fleetone.cost.tag"
    _description = "FleetOne Cost Tag"
    _order = "name"

    name = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)


class FleetOneCostCode(models.Model):
    # Odoo 19 requires an explicit _name when _inherit is a list.  Keeping the
    # same model name extends the Base-owned table in-place while adding the
    # original Cost chatter/activity mixins.
    _name = "fleetone.cost.code"
    _inherit = ["fleetone.cost.code", "mail.thread", "mail.activity.mixin"]

    COST_TYPE_SELECTION = [
        ("service", "Service / Repair"),
        ("contract", "Contract"),
        ("fuel", "Fuel"),
        ("toll", "Toll / Parking"),
        ("fine", "Fine / Penalty"),
        ("insurance", "Insurance"),
        ("tax", "Tax / Registration"),
        ("accident", "Accident"),
        ("other", "Other"),
    ]
    SEVERITY_SELECTION = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    cost_type = fields.Selection(
        COST_TYPE_SELECTION, required=True, default="service", index=True,
        tracking=True, help="High-level routing/reporting type for this Cost Code."
    )
    severity = fields.Selection(
        SEVERITY_SELECTION, default="medium", index=True, tracking=True,
        help="Business severity used when prioritising cost review."
    )
    category = fields.Selection(
        [
            ("repair", "Repair"),
            ("pm", "Preventive Maintenance"),
            ("accident", "Accident"),
            ("towing", "Towing / Road Call"),
            ("tires", "Tires"),
            ("fuel", "Fuel / Fluid"),
            ("admin", "Administration"),
            ("other", "Other"),
        ],
        default="other", tracking=True,
        help="Original Cost-addon reporting category retained for compatibility."
    )
    expense_account_id = fields.Many2one(
        "account.account", string="Expense Account",
        related="account_id", readonly=False, store=True,
        domain=[("deprecated", "=", False)],
        help="Compatibility alias of the Base-owned default expense account."
    )
    note = fields.Text(tracking=True)
    requires_approval = fields.Boolean(
        string="Requires Review / Approval", default=False, index=True, tracking=True
    )
    approval_amount_threshold = fields.Monetary(
        string="Approval Threshold", currency_field="currency_id",
        default=0.0, tracking=True
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", readonly=True, store=True
    )
    internal_account_code = fields.Char(index=True, tracking=True)
    fleetone_tag_ids = fields.Many2many(
        "fleetone.cost.tag", "fleetone_cost_code_tag_rel",
        "cost_code_id", "tag_id", string="Tags"
    )

    service_cost_count = fields.Integer(compute="_compute_cost_usage_counts")
    contract_cost_count = fields.Integer(compute="_compute_cost_usage_counts")
    analytics_count = fields.Integer(compute="_compute_cost_usage_counts")

    @api.depends("code", "name")
    def _compute_display_name(self):
        # Original public method retained; Base owns the canonical [CODE] Name logic.
        return super()._compute_display_name()

    @api.constrains("approval_amount_threshold")
    def _check_approval_amount_threshold(self):
        for record in self:
            if record.approval_amount_threshold < 0:
                raise ValidationError(_("Approval Threshold cannot be negative."))

    @api.onchange("code")
    def _onchange_code_normalize(self):
        for record in self:
            record.code = self._normalize_code(record.code)

    @api.constrains("code")
    def _check_code_required_and_format(self):
        for record in self:
            if not record.code:
                raise ValidationError(_("Cost Code is required."))
            if record.code != self._normalize_code(record.code):
                raise ValidationError(
                    _("Cost Code must be uppercase and use letters, numbers, '-' or '_' only.")
                )

    @api.constrains("code", "company_id")
    def _check_code_uniqueness_global_and_company(self):
        # Base also enforces this invariant; this keeps the original Cost API.
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("code", "=", record.code),
                ("company_id", "=", record.company_id.id if record.company_id else False),
            ]
            if self.with_context(active_test=False).search_count(domain):
                raise ValidationError(_("Cost Code must be unique per company/shared scope."))

    @api.model_create_multi
    def create(self, vals_list):
        clean_values = []
        for values in vals_list:
            values = dict(values)
            if "code" in values:
                values["code"] = self._normalize_code(values.get("code"))
            clean_values.append(values)
        return super().create(clean_values)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = self._normalize_code(vals.get("code"))
        return super().write(vals)

    @api.model
    @api.readonly
    def name_search(self, name="", domain=None, operator="ilike", limit=100, **kwargs):
        if domain is None:
            domain = kwargs.pop("args", None) or []
        search_domain = list(domain)
        if name:
            search_domain = [
                "|", "|",
                ("code", operator, name),
                ("name", operator, name),
                ("internal_account_code", operator, name),
            ] + search_domain
        records = self.search(search_domain, limit=limit)
        return [(record.id, record.display_name) for record in records]

    @api.model
    def _normalize_code(self, value):
        value = (value or "").strip().upper().replace(" ", "_")
        allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
        return "".join(character for character in value if character in allowed)

    def _compute_cost_usage_counts(self):
        Service = self.env["fleet.vehicle.log.services"]
        Contract = self.env["fleet.vehicle.log.contract"]
        Analytics = self.env["fleetone.cost.analytics"]
        for record in self:
            record.service_cost_count = Service.search_count([("cost_code_id", "=", record.id)])
            record.contract_cost_count = Contract.search_count([("cost_code_id", "=", record.id)])
            record.analytics_count = Analytics.search_count([("cost_code_id", "=", record.id)])

    def action_open_service_costs(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_cost.action_fleet_vehicle_cost_fleetone"
        )
        action["domain"] = [("cost_code_id", "=", self.id)]
        return action

    def action_open_contract_costs(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_cost.action_fleet_vehicle_contract_cost_fleetone"
        )
        action["domain"] = [("cost_code_id", "=", self.id)]
        return action

    def action_open_cost_analytics(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_cost.action_fleetone_cost_analytics"
        )
        action["domain"] = [("cost_code_id", "=", self.id)]
        return action

