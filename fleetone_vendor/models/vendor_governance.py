
# -*- coding: utf-8 -*-
"""FleetOne Vendor enterprise governance and professional workflow helpers.

This file deliberately keeps business controls explicit and close to the model
that owns them.  It does not introduce a generic workflow engine.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneVendorGovernance(models.Model):
    _inherit = "fleetone.vendor"

    contract_count = fields.Integer(compute="_compute_enterprise_counts")
    coverage_count = fields.Integer(compute="_compute_enterprise_counts")
    history_count = fields.Integer(compute="_compute_enterprise_counts")
    service_rating_count = fields.Integer(compute="_compute_enterprise_counts")
    contact_count = fields.Integer(compute="_compute_enterprise_counts")

    @api.depends("contract_ids", "zip_coverage_ids", "contact_ids")
    def _compute_enterprise_counts(self):
        History = self.env["fleetone.vendor.history"]
        ServiceRating = self.env["fleetone.vendor.service.rating"]
        for rec in self:
            rec.contract_count = len(rec.contract_ids)
            rec.coverage_count = len(rec.zip_coverage_ids)
            rec.contact_count = len(rec.contact_ids)
            if rec.id:
                rec.history_count = History.search_count([("vendor_id", "=", rec.id)])
                rec.service_rating_count = ServiceRating.search_count([("vendor_id", "=", rec.id)])
            else:
                rec.history_count = 0
                rec.service_rating_count = 0

    @api.constrains("company_id", "price_level_id", "terms_id", "vendor_tax_code_id")
    def _check_vendor_reference_companies(self):
        for rec in self:
            for linked, label in (
                (rec.price_level_id, _("Price Level")),
                (rec.terms_id, _("Terms")),
                (rec.vendor_tax_code_id, _("Vendor Tax Profile")),
            ):
                if linked and linked.company_id and linked.company_id != rec.company_id:
                    raise ValidationError(_("%s must belong to the same company as the vendor.") % label)

    def _require_vendor_manager(self):
        if not self.env.su and not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only a FleetOne Manager can change vendor governance status."))
        return True

    def action_submit_compliance(self):
        self._require_vendor_manager()
        self.filtered(lambda r: r.compliance_status in ("unknown", "blocked")).write(
            {"compliance_status": "pending"}
        )
        return True

    def action_approve_compliance(self):
        self._require_vendor_manager()
        self.filtered(lambda r: r.compliance_status in ("unknown", "pending")).write(
            {"compliance_status": "approved"}
        )
        return True

    def action_block_compliance(self):
        self._require_vendor_manager()
        self.write({"compliance_status": "blocked"})
        return True

    def action_reset_compliance(self):
        self._require_vendor_manager()
        self.write({"compliance_status": "unknown"})
        return True

    def action_view_contracts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor Contracts"),
            "res_model": "fleetone.vendor.contract",
            "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.id)],
            "context": {"default_vendor_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_coverage(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("ZIP Coverage"),
            "res_model": "fleetone.vendor.zip.coverage",
            "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.id)],
            "context": {"default_vendor_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor History"),
            "res_model": "fleetone.vendor.history",
            "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.id)],
            "context": {"default_vendor_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_service_ratings(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Service Ratings"),
            "res_model": "fleetone.vendor.service.rating",
            "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.id)],
            "context": {"default_vendor_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_contacts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor Contacts"),
            "res_model": "res.partner",
            "view_mode": "list,form",
            "domain": [("id", "child_of", self.partner_id.id)],
            "context": {"default_parent_id": self.partner_id.id},
        }

    def action_open_zip_locator(self):
        self.ensure_one()
        wizard = self.env["fleetone.vendor.lookup.wizard"].create(
            {
                "company_id": self.company_id.id,
                "zip_query": self.zip or self.coverage_zip_min or "",
            }
        )
        return wizard.action_open()


class FleetOneVendorContractGovernance(models.Model):
    _inherit = "fleetone.vendor.contract"

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        prepared = []
        for values in vals_list:
            vals = dict(values)
            if not vals.get("contract_code"):
                vals["contract_code"] = seq.next_by_code("fleetone.vendor.contract") or False
            prepared.append(vals)
        return super().create(prepared)

    def _require_contract_manager(self):
        if not self.env.su and not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only a FleetOne Manager can change vendor contract lifecycle state."))
        return True

    def action_set_draft(self):
        self._require_contract_manager()
        return super().action_set_draft()

    def action_activate(self):
        self._require_contract_manager()
        for rec in self:
            if not rec.vendor_id.active:
                raise ValidationError(_("An inactive vendor cannot have an active contract."))
            if rec.vendor_id.compliance_status == "blocked":
                raise ValidationError(_("A blocked vendor cannot have an active contract."))
        return super().action_activate()

    def action_suspend(self):
        self._require_contract_manager()
        return super().action_suspend()

    def action_expire(self):
        self._require_contract_manager()
        return super().action_expire()

    def action_terminate(self, reason=None, termination_date=None):
        self._require_contract_manager()
        return super().action_terminate(reason=reason, termination_date=termination_date)

    def action_renew_copy(self):
        self._require_contract_manager()
        return super().action_renew_copy()


class FleetOneVendorContractLineEnterprise(models.Model):
    _inherit = "fleetone.vendor.contract.line"

    def action_duplicate_line(self):
        """Human-friendly One2many action for repeated service/rate clauses."""
        self.ensure_one()
        duplicate = self.copy(
            default={
                "sequence": (self.sequence or 0) + 1,
                "name": _("%s (Copy)") % self.name,
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Contract Line"),
            "res_model": "fleetone.vendor.contract.line",
            "res_id": duplicate.id,
            "view_mode": "form",
            "target": "new",
        }


class FleetOneVendorServiceRatingGovernance(models.Model):
    _inherit = "fleetone.vendor.service.rating"

    def _require_rating_manager(self):
        if not self.env.su and not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only a FleetOne Manager can approve or reject service ratings."))
        return True

    def action_approve(self):
        self._require_rating_manager()
        return super().action_approve()

    def action_reject(self):
        self._require_rating_manager()
        return super().action_reject()

    def action_reset_to_draft(self):
        self._require_rating_manager()
        self.write({"state": "draft", "rejection_reason": False})
        return True


class FleetOneVendorHistoryGovernance(models.Model):
    _inherit = "fleetone.vendor.history"

    def write(self, vals):
        protected = self.filtered(lambda rec: rec.state == "confirmed")
        if protected and not self.env.su and not self.env.context.get("fleetone_history_internal"):
            allowed = {"responsible_id", "notes"}
            forbidden = set(vals) - allowed
            if forbidden:
                raise AccessError(
                    _("Confirmed vendor history is append-only. Only Responsible and Notes may be updated.")
                )
        return super().write(vals)

    def unlink(self):
        if not self.env.su and not self.env.context.get("fleetone_history_internal"):
            raise AccessError(_("Vendor history cannot be deleted. Archive/cancel it instead."))
        return super().unlink()

    def action_confirm(self):
        self.write({"state": "confirmed"})
        return True

    def action_cancel(self):
        if not self.env.su and not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only a FleetOne Manager can cancel vendor history."))
        self.write({"state": "cancelled"})
        return True


class FleetOneVendorPriceLevelGovernance(models.Model):
    _inherit = "fleetone.vendor.price.level"

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for values in vals_list:
            vals = dict(values)
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
            if "parts_markup_pct" in vals and "parts_markup_percent" not in vals:
                vals["parts_markup_percent"] = vals["parts_markup_pct"]
            elif "parts_markup_percent" in vals and "parts_markup_pct" not in vals:
                vals["parts_markup_pct"] = vals["parts_markup_percent"]
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if "parts_markup_pct" in vals and "parts_markup_percent" not in vals:
            vals["parts_markup_percent"] = vals["parts_markup_pct"]
        elif "parts_markup_percent" in vals and "parts_markup_pct" not in vals:
            vals["parts_markup_pct"] = vals["parts_markup_percent"]
        return super().write(vals)


class FleetOneVendorTermsGovernance(models.Model):
    _inherit = "fleetone.vendor.terms"

    @api.model_create_multi
    def create(self, vals_list):
        return super().create([
            {**vals, **({"code": vals["code"].strip().upper()} if vals.get("code") else {})}
            for vals in vals_list
        ])

    def write(self, vals):
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)


class FleetOneVendorTaxCodeGovernance(models.Model):
    _inherit = "fleetone.vendor.tax.code"

    @api.model_create_multi
    def create(self, vals_list):
        return super().create([
            {**vals, **({"code": vals["code"].strip().upper()} if vals.get("code") else {})}
            for vals in vals_list
        ])

    def write(self, vals):
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)


class FleetOneVendorCoverageGovernance(models.Model):
    _inherit = "fleetone.vendor.zip.coverage"

    # Compatibility field from the original second declaration in vendor.py.
    notes = fields.Char(string="Notes")

    @api.constrains("vendor_id", "company_id")
    def _check_vendor_company(self):
        for rec in self:
            if rec.vendor_id and rec.company_id != rec.vendor_id.company_id:
                raise ValidationError(_("ZIP coverage must belong to the same company as the vendor."))


class FleetOneVendorContractCompanyGuard(models.Model):
    _inherit = "fleetone.vendor.contract"

    @api.constrains("vendor_id", "company_id", "price_level_id")
    def _check_contract_company(self):
        for rec in self:
            if rec.vendor_id and rec.vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Contract and vendor must belong to the same company."))
            if rec.price_level_id and rec.price_level_id.company_id != rec.company_id:
                raise ValidationError(_("Contract Price Level must belong to the same company."))


class FleetOneVendorServiceRatingCompanyGuard(models.Model):
    _inherit = "fleetone.vendor.service.rating"

    @api.constrains("vendor_id", "company_id")
    def _check_rating_company(self):
        for rec in self:
            if rec.vendor_id and rec.vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Service Rating and vendor must belong to the same company."))


class FleetOneVendorHistoryCompanyGuard(models.Model):
    _inherit = "fleetone.vendor.history"

    @api.constrains("vendor_id", "company_id")
    def _check_history_company(self):
        for rec in self:
            if rec.vendor_id and rec.vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Vendor History and vendor must belong to the same company."))

