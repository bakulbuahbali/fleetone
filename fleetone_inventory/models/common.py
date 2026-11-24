# -*- coding: utf-8 -*-
"""Shared, small inventory helpers.

The object tokens below are deliberately Python objects.  They can be passed by
trusted in-process methods, but cannot be forged by a JSON/RPC client.  They are
used only to protect workflow/ledger internals; ACLs and record rules remain the
primary authorization boundary.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


_STATE_WRITE_TOKEN = object()
_LEDGER_CREATE_TOKEN = object()


class FleetOneInventoryDocumentMixin(models.AbstractModel):
    _name = "fleetone.inventory.document.mixin"
    _description = "FleetOne Inventory Document Workflow"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    _inventory_sequence_code = False

    name = fields.Char(
        string="Document Number",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    transaction_date = fields.Datetime(
        string="Transaction Date",
        required=True,
        default=fields.Datetime.now,
        index=True,
        tracking=True,
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Responsible",
        required=True,
        default=lambda self: self.env.user,
        tracking=True,
        check_company=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("ready", "Ready"),
            ("waiting_stock", "Waiting for Odoo Stock"),
            ("posted", "Posted"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        required=True,
        copy=False,
        index=True,
        tracking=True,
    )
    note = fields.Text(string="Internal Note")
    posted_at = fields.Datetime(readonly=True, copy=False)
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        sequence_code = self._inventory_sequence_code
        trusted_state = (
            self.env.context.get("_fleetone_inventory_state_write_token")
            is _STATE_WRITE_TOKEN
        )
        for vals in vals_list:
            # A JSON/RPC caller must never be able to create a document already
            # Posted/Ready and bypass the controlled workflow actions.
            if vals.get("state", "draft") != "draft" and not trusted_state:
                raise AccessError(
                    _("Inventory documents must be created in Draft state.")
                )
            if (vals.get("posted_at") or vals.get("posted_by_id")) and not trusted_state:
                raise AccessError(
                    _("Posting audit fields are controlled by the posting workflow.")
                )
            if vals.get("name", "New") == "New" and sequence_code:
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code(sequence_code) or "New"
                )
        return super().create(vals_list)

    def write(self, vals):
        trusted_state = (
            self.env.context.get("_fleetone_inventory_state_write_token")
            is _STATE_WRITE_TOKEN
        )
        if "state" in vals and not trusted_state:
            raise AccessError(
                _("Inventory workflow state can only be changed by its controlled actions.")
            )

        # Document numbers and posting audit fields are workflow-owned.  Odoo
        # ``readonly`` is a UI concern, so the backend must reject RPC/import
        # attempts as well.
        if "name" in vals and not trusted_state:
            raise AccessError(_("Inventory document numbers are sequence-controlled."))
        if {"posted_at", "posted_by_id"}.intersection(vals) and not trusted_state:
            raise AccessError(_("Posting audit fields are controlled by the posting workflow."))

        # Once a document leaves Draft, its company/date/responsible identity is
        # frozen.  Child models add their own business-header locks.
        protected_after_draft = {"company_id", "transaction_date", "responsible_user_id"}
        if protected_after_draft.intersection(vals) and any(
            rec.state != "draft" for rec in self
        ):
            raise AccessError(_("Inventory document identity is locked after Draft."))

        if any(rec.state == "posted" for rec in self):
            mutable_posted = set(vals) - {"note"}
            if mutable_posted and not trusted_state:
                raise AccessError(_("Posted inventory documents are immutable except for Internal Note."))
        return super().write(vals)

    def unlink(self):
        blocked = self.filtered(lambda rec: rec.state not in ("draft", "cancelled"))
        if blocked:
            raise UserError(
                _("Only Draft or Cancelled inventory documents can be deleted.")
            )
        return super().unlink()

    def _require_inventory_user(self):
        if not self.env.su and not self.env.user.has_group(
            "fleetone_inventory.group_fleetone_inventory_user"
        ):
            raise AccessError(_("FleetOne Inventory User access is required."))

    def _require_inventory_manager(self):
        if not self.env.su and not self.env.user.has_group(
            "fleetone_inventory.group_fleetone_inventory_manager"
        ):
            raise AccessError(_("FleetOne Inventory Manager access is required."))

    def _set_inventory_state(self, state):
        return self.with_context(
            _fleetone_inventory_state_write_token=_STATE_WRITE_TOKEN
        ).write({"state": state})

    def _has_posted_stock_evidence(self):
        """Child documents override this when they have a linked stock operation."""
        return False

    def _check_ready_prerequisites(self):
        """Child documents add business validation without replacing the workflow."""
        return True

    def action_mark_ready(self):
        self._require_inventory_user()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft documents can be marked Ready."))
            rec._check_ready_prerequisites()
            rec._set_inventory_state("ready")
        return True

    def action_cancel(self):
        self._require_inventory_manager()
        for rec in self:
            if rec.state == "posted":
                raise UserError(_("Posted inventory documents cannot be cancelled."))
            if rec._has_posted_stock_evidence():
                raise UserError(
                    _(
                        "This document already has completed Odoo stock evidence and "
                        "cannot be cancelled from FleetOne."
                    )
                )
            rec._set_inventory_state("cancelled")
        return True

    def action_reset_to_draft(self):
        self._require_inventory_manager()
        for rec in self:
            if rec.state not in ("ready", "cancelled"):
                raise UserError(
                    _("Only Ready or Cancelled documents can be reset to Draft.")
                )
            if rec._has_posted_stock_evidence():
                raise UserError(
                    _("A document with completed stock evidence cannot return to Draft.")
                )
            rec._set_inventory_state("draft")
        return True

    def _mark_posted(self):
        values = {
            "state": "posted",
            "posted_at": fields.Datetime.now(),
            "posted_by_id": self.env.user.id,
        }
        return self.with_context(
            _fleetone_inventory_state_write_token=_STATE_WRITE_TOKEN
        ).write(values)

