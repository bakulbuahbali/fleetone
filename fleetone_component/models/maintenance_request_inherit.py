# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class MaintenanceRequest(models.Model):
    _inherit = "maintenance.request"

    # -------------------------------------------------------------------------
    # FleetOne Component Bridge
    # -------------------------------------------------------------------------
    fleetone_component_registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Component Registry",
        index=True,
        ondelete="set null",
        tracking=True,
        help="Opsional: permintaan maintenance ini terkait unit komponen tertentu (serial/registry).",
    )

    fleetone_component_template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        index=True,
        ondelete="set null",
        tracking=True,
        help="Opsional: permintaan maintenance ini terkait template komponen (tanpa serial).",
    )

    fleetone_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Related Vehicle",
        index=True,
        ondelete="set null",
        tracking=True,
        help="Opsional: kendaraan terkait (jika request ini terkait kendaraan dan komponen).",
    )

    fleetone_component_event_id = fields.Many2one(
        "fleetone.component.event",
        string="Component Event",
        index=True,
        ondelete="set null",
        tracking=False,
        help="Event FleetOne yang dibuat otomatis untuk mengikat request maintenance dengan histori komponen.",
    )

    fleetone_component_meter_id = fields.Many2one(
        "fleetone.component.meter",
        string="Meter Reading (Optional)",
        index=True,
        ondelete="set null",
        tracking=False,
        help="Opsional: meter reading yang dicatat saat request dibuat/ditutup.",
    )

    fleetone_component_issue_type = fields.Selection(
        [
            ("none", "None"),
            ("inspect", "Inspection"),
            ("repair", "Repair"),
            ("overhaul", "Overhaul"),
            ("failure", "Failure / Breakdown"),
        ],
        string="Component Issue Type",
        default="none",
        index=True,
        tracking=True,
        help="Klasifikasi issue komponen untuk otomatisasi event lifecycle.",
    )

    fleetone_component_meter_type = fields.Selection(
        [
            ("km", "Kilometers"),
            ("hours", "Hours"),
            ("cycles", "Cycles"),
            ("other", "Other"),
        ],
        string="Meter Type",
        default="hours",
        index=True,
        help="Jenis meter yang dicatat (opsional) untuk komponen.",
    )

    fleetone_component_meter_label = fields.Char(
        string="Meter Label",
        help="Wajib jika meter type = Other.",
    )

    fleetone_component_meter_value = fields.Float(
        string="Meter Value",
        help="Nilai meter yang dicatat saat request dibuat/ditutup (opsional).",
    )

    fleetone_component_note = fields.Text(
        string="Component Note",
        help="Catatan tambahan terkait komponen pada maintenance request (opsional).",
    )

    # -------------------------------------------------------------------------
    # Consistency helpers
    # -------------------------------------------------------------------------
    @api.onchange("fleetone_component_registry_id")
    def _onchange_fleetone_component_registry_id(self):
        for rec in self:
            if rec.fleetone_component_registry_id:
                reg = rec.fleetone_component_registry_id
                rec.fleetone_component_template_id = reg.template_id
                rec.fleetone_vehicle_id = reg.vehicle_id or rec.fleetone_vehicle_id

    @api.constrains("fleetone_component_registry_id", "fleetone_component_template_id")
    def _check_component_template_matches_registry(self):
        for rec in self:
            if rec.fleetone_component_registry_id and rec.fleetone_component_template_id:
                if rec.fleetone_component_registry_id.template_id.id != rec.fleetone_component_template_id.id:
                    raise ValidationError(
                        _("Component Template harus sama dengan template dari Component Registry.")
                    )

    @api.constrains("fleetone_component_meter_type", "fleetone_component_meter_label")
    def _check_meter_label_for_other(self):
        for rec in self:
            if rec.fleetone_component_meter_type == "other" and rec.fleetone_component_meter_value:
                if not (rec.fleetone_component_meter_label or "").strip():
                    raise ValidationError(_("Jika Meter Type = Other, maka Meter Label wajib diisi."))

    # -------------------------------------------------------------------------
    # Create: auto-create minimal component event (optional)
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            rec._fleetone_component_post_create()
        return records

    def _fleetone_component_post_create(self):
        """
        Setelah request dibuat, bila user memilih komponen + issue_type,
        buat event minimal di fleetone.component.event agar histori komponen tercatat.
        """
        for rec in self:
            if rec.fleetone_component_issue_type in (False, None, "none"):
                continue

            template = rec.fleetone_component_template_id
            registry = rec.fleetone_component_registry_id

            if not template and registry:
                template = registry.template_id
            if not template:
                # no component context
                continue

            event_type_map = {
                "inspect": "inspect",
                "repair": "repair",
                "overhaul": "overhaul",
                "failure": "failure",
            }
            event_type = event_type_map.get(rec.fleetone_component_issue_type, "note")

            event_vals = {
                "company_id": rec.company_id.id if rec.company_id else rec.env.company.id,
                "template_id": template.id,
                "registry_id": registry.id if registry else False,
                "vehicle_id": rec.fleetone_vehicle_id.id if rec.fleetone_vehicle_id else False,
                "event_type": event_type,
                "event_date": fields.Datetime.now(),
                "description": _("Maintenance Request Created: %s") % (rec.name or ""),
                "external_reference": rec.name or "",
                # Safe Reference to maintenance.request
                "linked_document_ref": f"maintenance.request,{rec.id}",
            }

            ev = rec.env["fleetone.component.event"].create(event_vals)
            rec.fleetone_component_event_id = ev.id

            # If user provided a meter value, create a meter reading record and link it
            if rec.fleetone_component_meter_value and registry:
                meter_vals = rec._fleetone_prepare_meter_vals(
                    registry=registry,
                    reading_date=fields.Datetime.now(),
                    source="workshop",
                )
                meter = rec.env["fleetone.component.meter"].create(meter_vals)
                rec.fleetone_component_meter_id = meter.id

    # -------------------------------------------------------------------------
    # Close/Done hook: write closing event + meter
    # -------------------------------------------------------------------------
    def write(self, vals):
        """
        Saat stage/status berubah (close), buat event penutup jika diperlukan.
        Odoo maintenance.request biasanya punya field `stage_id` (maintenance.stage) dengan `done` flag,
        atau field `close_date` / `request_date` tergantung versi.
        Kita buat logika aman yang cek perubahan stage done.
        """
        # Track before state
        stage_before = {rec.id: rec.stage_id.id for rec in self}
        done_before = {rec.id: getattr(rec.stage_id, "done", False) for rec in self}

        res = super().write(vals)

        # After write, check if transitioned to done
        for rec in self:
            done_after = getattr(rec.stage_id, "done", False)
            if done_after and not done_before.get(rec.id, False):
                rec._fleetone_component_post_close()
        return res

    def _fleetone_component_post_close(self):
        """
        Saat request selesai (stage done), buat event close + (opsional) meter.
        """
        for rec in self:
            template = rec.fleetone_component_template_id
            registry = rec.fleetone_component_registry_id
            if not template and registry:
                template = registry.template_id
            if not template:
                return

            # Create a closing note event (or reuse existing event_id by adding a follow-up)
            close_event_type = "note"
            if rec.fleetone_component_issue_type in ("repair", "overhaul"):
                close_event_type = rec.fleetone_component_issue_type  # keep same category
            elif rec.fleetone_component_issue_type == "failure":
                close_event_type = "repair"  # typical resolution

            event_vals = {
                "company_id": rec.company_id.id if rec.company_id else rec.env.company.id,
                "template_id": template.id,
                "registry_id": registry.id if registry else False,
                "vehicle_id": rec.fleetone_vehicle_id.id if rec.fleetone_vehicle_id else False,
                "event_type": close_event_type,
                "event_date": fields.Datetime.now(),
                "description": _("Maintenance Request Closed: %s") % (rec.name or ""),
                "external_reference": rec.name or "",
                "linked_document_ref": f"maintenance.request,{rec.id}",
            }
            ev = rec.env["fleetone.component.event"].create(event_vals)

            # If user provided a meter value, create a closing meter reading too
            if rec.fleetone_component_meter_value and registry:
                meter_vals = rec._fleetone_prepare_meter_vals(
                    registry=registry,
                    reading_date=fields.Datetime.now(),
                    source="workshop",
                )
                meter = rec.env["fleetone.component.meter"].create(meter_vals)
                rec.fleetone_component_meter_id = meter.id

            # Keep last event link (optional)
            rec.fleetone_component_event_id = ev.id

    # -------------------------------------------------------------------------
    # Meter helper
    # -------------------------------------------------------------------------
    def _fleetone_prepare_meter_vals(self, registry, reading_date, source="workshop"):
        self.ensure_one()
        meter_type = self.fleetone_component_meter_type or "hours"
        meter_label = (self.fleetone_component_meter_label or "").strip()

        vals = {
            "company_id": self.company_id.id if self.company_id else self.env.company.id,
            "registry_id": registry.id,
            "meter_type": meter_type,
            "meter_label": meter_label if meter_type == "other" else False,
            "reading_date": reading_date,
            "value": self.fleetone_component_meter_value or 0.0,
            "source": source,
            "note": (self.fleetone_component_note or "").strip() or False,
            "linked_document_ref": f"maintenance.request,{self.id}",
        }
        return vals

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------
    def action_open_component_registry(self):
        self.ensure_one()
        if not self.fleetone_component_registry_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registry"),
            "res_model": "fleetone.component.registry",
            "res_id": self.fleetone_component_registry_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_component_event(self):
        self.ensure_one()
        if not self.fleetone_component_event_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Event"),
            "res_model": "fleetone.component.event",
            "res_id": self.fleetone_component_event_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_component_meter(self):
        self.ensure_one()
        if not self.fleetone_component_meter_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Meter"),
            "res_model": "fleetone.component.meter",
            "res_id": self.fleetone_component_meter_id.id,
            "view_mode": "form",
            "target": "current",
        }




