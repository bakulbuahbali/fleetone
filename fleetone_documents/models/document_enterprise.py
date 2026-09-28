# -*- coding: utf-8 -*-
"""Enterprise hardening and predecessor handoff fields for FleetOne Documents.

The original active ``fleetone.document`` model remains the canonical document
header.  This extension adds explicit links to the already-completed FleetOne
domains (#5-#9) without creating shadow license, driver, component, or vehicle
masters.
"""

from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


# A private in-process token lets controlled object actions change state while
# ordinary ORM callers cannot bypass the lifecycle by writing ``state``.
_DOCUMENT_LIFECYCLE_TOKEN = object()


class FleetoneDocumentEnterprise(models.Model):
    _inherit = "fleetone.document"

    # -------------------------------------------------------------------------
    # Canonical predecessor links
    # -------------------------------------------------------------------------
    driver_profile_id = fields.Many2one(
        "fleetone.driver",
        string="FleetOne Driver",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Canonical FleetOne Driver profile. The original HR Employee link is retained and synchronized when possible.",
    )
    component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Component",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Physical serialized component evidence owned by fleetone_component.",
    )

    driver_license_id = fields.Many2one(
        "fleetone.driver.license",
        string="Driver License",
        index=True,
        tracking=True,
        ondelete="set null",
    )
    driver_certification_id = fields.Many2one(
        "fleetone.driver.certification",
        string="Driver Certification",
        index=True,
        tracking=True,
        ondelete="set null",
    )
    driver_medical_id = fields.Many2one(
        "fleetone.driver.medical",
        string="Driver Medical / Screening",
        index=True,
        tracking=True,
        ondelete="set null",
    )
    driver_training_id = fields.Many2one(
        "fleetone.driver.training",
        string="Driver Training",
        index=True,
        tracking=True,
        ondelete="set null",
    )

    unit_license_id = fields.Many2one(
        "fleetone.unit.license",
        string="Unit License / Permit Register",
        index=True,
        tracking=True,
        ondelete="set null",
    )
    vehicle_license_id = fields.Many2one(
        "fleetone.vehicle.license",
        string="Vehicle License",
        index=True,
        tracking=True,
        ondelete="set null",
    )
    permit_id = fields.Many2one(
        "fleetone.permit",
        string="Permit",
        index=True,
        tracking=True,
        ondelete="set null",
    )

    target_kind = fields.Selection(
        [
            ("global", "Global"),
            ("vehicle", "Vehicle"),
            ("driver", "Driver"),
            ("component", "Component"),
            ("driver_license", "Driver License"),
            ("driver_certification", "Driver Certification"),
            ("driver_medical", "Driver Medical / Screening"),
            ("driver_training", "Driver Training"),
            ("unit_license", "Unit License / Permit"),
            ("vehicle_license", "Vehicle License"),
            ("permit", "Permit"),
            ("stock_picking", "Stock Picking"),
            ("partner", "Partner / Vendor"),
        ],
        string="Primary Target",
        compute="_compute_target_descriptor",
        store=True,
        index=True,
    )
    target_display_name = fields.Char(
        string="Target",
        compute="_compute_target_descriptor",
        store=True,
        index=True,
    )

    @api.depends(
        "vehicle_id",
        "driver_profile_id",
        "driver_id",
        "component_id",
        "driver_license_id",
        "driver_certification_id",
        "driver_medical_id",
        "driver_training_id",
        "unit_license_id",
        "vehicle_license_id",
        "permit_id",
        "stock_picking_id",
        "partner_id",
    )
    def _compute_target_descriptor(self):
        for record in self:
            candidates = [
                ("vehicle_license", record.vehicle_license_id),
                ("permit", record.permit_id),
                ("unit_license", record.unit_license_id),
                ("driver_license", record.driver_license_id),
                ("driver_certification", record.driver_certification_id),
                ("driver_medical", record.driver_medical_id),
                ("driver_training", record.driver_training_id),
                ("component", record.component_id),
                ("vehicle", record.vehicle_id),
                ("driver", record.driver_profile_id or record.driver_id),
                ("stock_picking", record.stock_picking_id),
                ("partner", record.partner_id),
            ]
            kind, target = next(((kind, target) for kind, target in candidates if target), ("global", False))
            record.target_kind = kind
            record.target_display_name = target.display_name if target else _("Global / Unassigned")

    # -------------------------------------------------------------------------
    # Normalization helpers
    # -------------------------------------------------------------------------
    @api.model
    def _prepare_predecessor_links(self, values):
        """Synchronize redundant navigation fields without changing ownership."""
        vals = dict(values)

        # Canonical FleetOne Driver -> HR Employee bridge.
        if vals.get("driver_profile_id"):
            driver = self.env["fleetone.driver"].browse(vals["driver_profile_id"]).exists()
            if driver:
                if driver.employee_id:
                    vals.setdefault("driver_id", driver.employee_id.id)
                if driver.partner_id:
                    vals.setdefault("partner_id", driver.partner_id.id)
                vals.setdefault("company_id", driver.company_id.id)
                if vals.get("document_scope") in (False, "global", None):
                    vals["document_scope"] = "driver"

        # HR Employee -> FleetOne Driver when a canonical profile exists.
        if vals.get("driver_id") and not vals.get("driver_profile_id"):
            driver = self.env["fleetone.driver"].search(
                [("employee_id", "=", vals["driver_id"])],
                limit=1,
            )
            if driver:
                vals["driver_profile_id"] = driver.id

        if vals.get("component_id"):
            component = self.env["fleetone.component.registry"].browse(vals["component_id"]).exists()
            if component:
                vals.setdefault("company_id", component.company_id.id)
                if component.vehicle_id:
                    vals.setdefault("vehicle_id", component.vehicle_id.id)
                if vals.get("document_scope") in (False, "global", None):
                    vals["document_scope"] = "component"

        # Driver compliance evidence.
        for field_name in (
            "driver_license_id",
            "driver_certification_id",
            "driver_medical_id",
            "driver_training_id",
        ):
            if not vals.get(field_name):
                continue
            evidence = self.env[self._fields[field_name].comodel_name].browse(vals[field_name]).exists()
            if not evidence:
                continue
            if "company_id" in evidence._fields and evidence.company_id:
                vals.setdefault("company_id", evidence.company_id.id)
            if "driver_id" in evidence._fields and evidence.driver_id:
                # #8 canonical records expose FleetOne Driver on the hardened model.
                if evidence._fields["driver_id"].comodel_name == "fleetone.driver":
                    vals.setdefault("driver_profile_id", evidence.driver_id.id)
            if "employee_id" in evidence._fields and evidence.employee_id:
                vals.setdefault("driver_id", evidence.employee_id.id)
            if vals.get("document_scope") in (False, "global", None):
                vals["document_scope"] = "license"

        # Unit regulatory evidence.
        for field_name in ("unit_license_id", "vehicle_license_id", "permit_id"):
            if not vals.get(field_name):
                continue
            evidence = self.env[self._fields[field_name].comodel_name].browse(vals[field_name]).exists()
            if not evidence:
                continue
            if "company_id" in evidence._fields and evidence.company_id:
                vals.setdefault("company_id", evidence.company_id.id)
            if "vehicle_id" in evidence._fields and evidence.vehicle_id:
                vals.setdefault("vehicle_id", evidence.vehicle_id.id)
            if vals.get("document_scope") in (False, "global", None):
                vals["document_scope"] = "license"

        return vals

    @api.model_create_multi
    def create(self, vals_list):
        prepared = [self._prepare_predecessor_links(vals) for vals in vals_list]
        records = super().create(prepared)
        for record in records:
            if record.driver_medical_id and "documents_document_id" in record.driver_medical_id._fields:
                record.driver_medical_id.documents_document_id = record.id
        return records

    def write(self, vals):
        vals = self._prepare_predecessor_links(vals)
        lifecycle_authorized = (
            self.env.context.get("_fleetone_document_lifecycle_token") is _DOCUMENT_LIFECYCLE_TOKEN
        )

        target_fields = {
            "vehicle_id",
            "driver_profile_id",
            "driver_id",
            "component_id",
            "driver_license_id",
            "driver_certification_id",
            "driver_medical_id",
            "driver_training_id",
            "unit_license_id",
            "vehicle_license_id",
            "permit_id",
            "stock_picking_id",
            "partner_id",
        }
        if target_fields.intersection(vals):
            for record in self:
                if record.state != "draft" and not (
                    self.env.su
                    or self.env.user.has_group("fleetone_documents.group_document_manager")
                ):
                    raise AccessError(
                        _("Only a FleetOne Document Manager may reassign a non-draft document.")
                    )

        # Workflow state and archive visibility are a single backend contract.
        # Object buttons use the private in-process token below; RPC/import code
        # cannot serialize that object and therefore cannot impersonate a button.
        if not lifecycle_authorized:
            if "state" in vals:
                for record in self:
                    if vals["state"] != record.state:
                        raise AccessError(
                            _("Document state must be changed with the controlled workflow actions.")
                        )
            if "active" in vals:
                for record in self:
                    if bool(vals["active"]) != bool(record.active):
                        raise AccessError(
                            _("Archive/restore must be performed with the controlled document workflow actions.")
                        )

        # Confidentiality must not be weakened through imports/RPC after a
        # document has entered its operational lifecycle.
        if {"confidentiality", "is_confidential"}.intersection(vals) and not lifecycle_authorized:
            for record in self:
                if record.state != "draft" and not self._fleetone_is_document_officer():
                    raise AccessError(
                        _("Only a FleetOne Document Officer may change confidentiality on a non-draft document.")
                    )

        if "is_latest_version" in vals and not lifecycle_authorized:
            self._fleetone_require_document_officer()

        return super().write(vals)

    # -------------------------------------------------------------------------
    # Backend security
    # -------------------------------------------------------------------------
    def _fleetone_is_document_officer(self):
        if self.env.su:
            return True
        user = self.env.user
        return (
            user.has_group("fleetone_documents.group_document_officer")
            or user.has_group("fleetone_documents.group_document_manager")
        )

    def _fleetone_require_document_officer(self):
        if not self._fleetone_is_document_officer():
            raise AccessError(_("FleetOne Document Officer access is required for this operation."))
        return True

    def _fleetone_require_document_manager(self):
        if self.env.su:
            return True
        if not self.env.user.has_group("fleetone_documents.group_document_manager"):
            raise AccessError(_("FleetOne Document Manager access is required for this operation."))
        return True

    def _fleetone_check_confidential_access(self):
        """Enforce confidential-download policy at the object method boundary."""
        for record in self:
            record.check_access("read")
            company = record.company_id
            restricted = bool(
                company
                and company.fleetone_document_restrict_confidential_download
                and record.confidentiality in ("restricted", "confidential")
            )
            if not restricted:
                continue
            if self._fleetone_is_document_officer() or record.responsible_id == self.env.user:
                continue
            raise AccessError(
                _("You are not authorized to open or download this restricted FleetOne document.")
            )
        return True

    # -------------------------------------------------------------------------
    # Controlled lifecycle
    # -------------------------------------------------------------------------
    def _lifecycle_write(self, values):
        """Write lifecycle fields through a non-serializable internal token."""
        return self.with_context(
            _fleetone_document_lifecycle_token=_DOCUMENT_LIFECYCLE_TOKEN
        ).write(values)

    def action_confirm_document(self):
        self._fleetone_require_document_officer()
        for record in self:
            if record.doc_type_id and record.doc_type_id.requires_attachment and not record.line_ids:
                raise ValidationError(
                    _("Please add at least one document line before activating the document.")
                )
            if record.doc_type_id and record.doc_type_id.requires_expiry and not record.valid_to:
                raise ValidationError(_("Please set Valid Until before activating this document."))
            if (
                record.company_id.fleetone_document_force_attachment
                and not record.line_ids
            ):
                raise ValidationError(
                    _("Company policy requires at least one document file before activation.")
                )
        self._lifecycle_write({"state": "active", "active": True})
        return True

    def action_mark_expired(self):
        self._fleetone_require_document_officer()
        self._lifecycle_write({"state": "expired", "active": True})
        return True

    def action_archive_document(self):
        self._fleetone_require_document_officer()
        self._lifecycle_write({"state": "archived", "active": False})
        return True

    def action_cancel_document(self):
        self._fleetone_require_document_officer()
        self._lifecycle_write({"state": "cancel", "active": False})
        return True

    def action_reactivate_document(self):
        self._fleetone_require_document_officer()
        # A reactivated historical document returns to Draft for review rather
        # than silently becoming operational without re-validation.
        self._lifecycle_write({"state": "draft", "active": True})
        return True

    def action_set_latest_version(self):
        self._fleetone_require_document_officer()
        return super().action_set_latest_version()

    def action_unset_latest_version(self):
        self._fleetone_require_document_officer()
        return super().action_unset_latest_version()

    def unlink(self):
        self._fleetone_require_document_manager()
        today = fields.Date.context_today(self)
        for record in self:
            if record.state not in ("archived", "cancel"):
                raise AccessError(_("Only archived or cancelled documents may be deleted."))
            company = record.company_id
            if not company or not company.fleetone_document_allow_delete_archived:
                raise AccessError(
                    _("Company document policy does not allow physical deletion. Archive the record instead.")
                )
            if company.fleetone_document_retention_days and record.write_date:
                retention_date = fields.Date.to_date(record.write_date) + timedelta(days=company.fleetone_document_retention_days)
                if retention_date > today:
                    raise AccessError(
                        _("This document is still inside the company retention period.")
                    )
        return super().unlink()

    # -------------------------------------------------------------------------
    # File access and document operations
    # -------------------------------------------------------------------------
    def action_open_latest_attachment(self):
        self._fleetone_check_confidential_access()
        return super().action_open_latest_attachment()

    def action_download_latest_attachment(self):
        self._fleetone_check_confidential_access()
        return super().action_download_latest_attachment()


    def action_view_driver_profile(self):
        self.ensure_one()
        if not self.driver_profile_id:
            raise ValidationError(_("There is no canonical FleetOne Driver linked to this document."))
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_profile_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_schedule_expiry_activity(self):
        self._fleetone_require_document_officer()
        return super().action_schedule_expiry_activity()

    def action_open_upload_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Upload Document Files"),
            "res_model": "fleetone.document.upload.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_document_id": self.id,
            },
        }

    def action_open_link_existing_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Link Existing Attachments"),
            "res_model": "fleetone.document.link.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_document_id": self.id,
            },
        }

    def action_open_reassign_wizard(self):
        self.ensure_one()
        self._fleetone_require_document_manager()
        return {
            "type": "ir.actions.act_window",
            "name": _("Reassign Document"),
            "res_model": "fleetone.document.reassign.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_document_id": self.id,
            },
        }

    def action_refresh_compliance(self):
        """Human-facing refresh for date-driven non-stored/derived indicators."""
        self._fleetone_require_document_officer()
        # Recompute stored date-driven fields by writing the existing reminder value.
        # The business value does not change, but ORM dependencies are refreshed.
        for record in self:
            record.write({"reminder_days": record.reminder_days})
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Document Status Refreshed"),
                "message": _("Expiry and compliance indicators were refreshed."),
                "type": "success",
                "sticky": False,
            },
        }

    @api.constrains(
        "company_id",
        "vehicle_id",
        "driver_profile_id",
        "driver_id",
        "component_id",
        "driver_license_id",
        "driver_certification_id",
        "driver_medical_id",
        "driver_training_id",
        "unit_license_id",
        "vehicle_license_id",
        "permit_id",
        "stock_picking_id",
    )
    def _check_predecessor_company_consistency(self):
        for record in self:
            if not record.company_id:
                continue
            company = record.company_id
            candidates = [
                record.vehicle_id,
                record.driver_profile_id,
                record.driver_id,
                record.component_id,
                record.driver_license_id,
                record.driver_certification_id,
                record.driver_medical_id,
                record.driver_training_id,
                record.unit_license_id,
                record.vehicle_license_id,
                record.permit_id,
                record.stock_picking_id,
            ]
            for target in candidates:
                if not target or "company_id" not in target._fields or not target.company_id:
                    continue
                if target.company_id != company:
                    raise ValidationError(
                        _("Document company must match every linked FleetOne business record.")
                    )

    @api.constrains(
        "document_scope",
        "vehicle_id",
        "driver_profile_id",
        "driver_id",
        "component_id",
        "driver_license_id",
        "driver_certification_id",
        "driver_medical_id",
        "driver_training_id",
        "unit_license_id",
        "vehicle_license_id",
        "permit_id",
        "stock_picking_id",
    )
    def _check_enterprise_scope_target(self):
        for record in self:
            if record.document_scope == "vehicle" and not record.vehicle_id:
                raise ValidationError(_("Vehicle-scoped documents require a Unit."))
            if record.document_scope == "driver" and not (record.driver_profile_id or record.driver_id):
                raise ValidationError(_("Driver-scoped documents require a FleetOne Driver or HR Employee."))
            if record.document_scope == "component" and not record.component_id:
                raise ValidationError(_("Component-scoped documents require a Component."))
            if record.document_scope == "inventory" and not record.stock_picking_id:
                # Inventory documents may later be linked to other inventory owners.
                # For addon #10, stock picking is the only executable inventory target.
                raise ValidationError(_("Inventory-scoped documents currently require a Stock Picking."))
            if record.document_scope == "license" and not any(
                (
                    record.driver_license_id,
                    record.driver_certification_id,
                    record.driver_medical_id,
                    record.driver_training_id,
                    record.unit_license_id,
                    record.vehicle_license_id,
                    record.permit_id,
                )
            ):
                # Generic license evidence may still be tied to a Unit/Driver when imported.
                if not (record.vehicle_id or record.driver_profile_id or record.driver_id):
                    raise ValidationError(
                        _("License-scoped documents require a license/certification/permit or related Unit/Driver.")
                    )

    @api.model
    def _cron_refresh_document_status(self):
        """Daily date-boundary refresh and local expiry activity scheduling."""
        documents = self.search([("active", "=", True)])
        for document in documents:
            # Date alone is not an ORM dependency, therefore force a harmless
            # write to make stored expiry/compliance fields cross day boundaries.
            document.with_context(
                _fleetone_document_lifecycle_token=_DOCUMENT_LIFECYCLE_TOKEN
            ).write({"reminder_days": document.reminder_days})

            if (
                document.company_id.fleetone_document_auto_schedule_activity
                and document.expiry_status in ("expiring", "expired")
            ):
                document.sudo().action_schedule_expiry_activity()
        return True


class FleetoneDocumentLineEnterprise(models.Model):
    _inherit = "fleetone.document.line"

    def _fleetone_check_attachment_access(self):
        for line in self:
            line.document_id._fleetone_check_confidential_access()
        return True

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for line in records:
            attachment = line.attachment_id
            if not attachment:
                continue
            max_mb = line.company_id.fleetone_document_max_file_size_mb
            if max_mb and attachment.file_size and attachment.file_size > max_mb * 1024 * 1024:
                raise ValidationError(
                    _("Attachment '%s' exceeds the company maximum file size of %s MB.")
                    % (attachment.name, max_mb)
                )
        return records


    def write(self, vals):
        protected_fields = {"active", "is_current", "document_id", "attachment_id"}
        if protected_fields.intersection(vals) and not (
            self.env.su
            or self.env.user.has_group("fleetone_documents.group_document_officer")
            or self.env.user.has_group("fleetone_documents.group_document_manager")
        ):
            raise AccessError(
                _("FleetOne Document Officer access is required to change version control fields.")
            )
        return super().write(vals)

    def action_open_attachment(self):
        self._fleetone_check_attachment_access()
        return super().action_open_attachment()

    def action_download_attachment(self):
        self._fleetone_check_attachment_access()
        return super().action_download_attachment()

    def action_view_attachment_record(self):
        self._fleetone_check_attachment_access()
        return super().action_view_attachment_record()

    def action_set_as_current(self):
        self.document_id._fleetone_require_document_officer()
        return super().action_set_as_current()

    def action_archive_line(self):
        self.document_id._fleetone_require_document_officer()
        return super().action_archive_line()

    def action_activate_line(self):
        self.document_id._fleetone_require_document_officer()
        return super().action_activate_line()

    def unlink(self):
        self.document_id._fleetone_require_document_manager()
        return super().unlink()

