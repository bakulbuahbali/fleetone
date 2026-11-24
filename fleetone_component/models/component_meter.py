# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentMeter(models.Model):
    _name = "fleetone.component.meter"
    _description = "FleetOne Component Meter Reading"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "reading_date desc, id desc"

    # -------------------------------------------------------------------------
    # Core
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan reading jika perlu tanpa menghapus histori.",
    )

    name = fields.Char(
        string="Reference",
        copy=False,
        index=True,
        tracking=True,
        default=lambda self: _("New"),
        help="Referensi meter reading (opsional). Bisa diisi nomor dokumen/scan/entry ID.",
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
        help="Company pemilik data meter reading komponen.",
    )

    # -------------------------------------------------------------------------
    # Link to Component
    # -------------------------------------------------------------------------
    registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Component Registry",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Unit komponen (serial/registry) yang memiliki meter reading ini.",
    )

    template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        related="registry_id.template_id",
        store=True,
        index=True,
        readonly=True,
        help="Template komponen (turunan dari registry).",
    )

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle",
        related="registry_id.vehicle_id",
        store=True,
        index=True,
        readonly=True,
        help="Kendaraan saat ini (turunan dari registry).",
    )

    state = fields.Selection(
        related="registry_id.state",
        store=True,
        readonly=True,
        help="Status registry komponen saat ini (draft/in_stock/installed/removed/scrapped).",
    )

    # -------------------------------------------------------------------------
    # Meter Definition
    # -------------------------------------------------------------------------
    meter_type = fields.Selection(
        [
            ("km", "Kilometers"),
            ("hours", "Hours"),
            ("cycles", "Cycles"),
            ("fuel_l", "Fuel (L)"),
            ("fuel_gal", "Fuel (Gal)"),
            ("engine_hours", "Engine Hours"),
            ("runtime", "Runtime"),
            ("other", "Other"),
        ],
        string="Meter Type",
        required=True,
        index=True,
        tracking=True,
        default="hours",
        help="Jenis meter untuk komponen. "
             "Contoh: hours untuk engine hour meter, cycles untuk baterai/kompresor, km untuk komponen berbasis jarak.",
    )

    meter_label = fields.Char(
        string="Meter Label",
        help="Label tambahan jika meter_type='other'. Contoh: 'Regen Count', 'Start Count', dll.",
    )

    unit = fields.Char(
        string="Unit",
        compute="_compute_unit",
        store=True,
        help="Satuan tampilan otomatis mengikuti meter_type (km/hours/cycles/L/Gal) atau custom untuk other.",
    )

    reading_date = fields.Datetime(
        string="Reading Date",
        required=True,
        default=lambda self: fields.Datetime.now(),
        index=True,
        tracking=True,
        help="Waktu pencatatan meter reading.",
    )

    value = fields.Float(
        string="Reading Value",
        required=True,
        tracking=True,
        help="Nilai meter reading.",
    )

    delta_value = fields.Float(
        string="Delta from Previous",
        compute="_compute_delta_value",
        store=True,
        help="Selisih nilai reading dibanding reading sebelumnya untuk meter_type yang sama.",
    )

    previous_value = fields.Float(
        string="Previous Value",
        compute="_compute_delta_value",
        store=True,
        help="Nilai reading sebelumnya (meter_type sama).",
    )

    is_reset = fields.Boolean(
        string="Meter Reset",
        default=False,
        tracking=True,
        help="Centang jika meter pernah reset/rollover sehingga nilai saat ini bisa lebih kecil dari sebelumnya.",
    )

    # -------------------------------------------------------------------------
    # Source / Evidence
    # -------------------------------------------------------------------------
    source = fields.Selection(
        [
            ("manual", "Manual Input"),
            ("odometer", "Vehicle Odometer"),
            ("telematics", "Telematics / GPS"),
            ("workshop", "Workshop / Repair"),
            ("pm", "Preventive Maintenance"),
            ("import", "Import"),
            ("system", "System"),
        ],
        string="Source",
        default="manual",
        required=True,
        index=True,
        tracking=True,
        help="Sumber data meter reading.",
    )

    user_id = fields.Many2one(
        "res.users",
        string="Recorded By",
        default=lambda self: self.env.user,
        tracking=True,
        help="User yang mencatat meter reading.",
    )

    note = fields.Html(
        string="Notes",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan tambahan (opsional).",
    )

    # Optional safe pointer for integrations (no hard depends)
    linked_document_ref = fields.Reference(
        string="Linked Document",
        selection="_selection_linked_document_ref",
        help="Opsional: tautkan reading ke dokumen lain (WO/RO/PM/Transfer) tanpa hard-depend.",
    )

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_meter_name_company_uniq = models.Constraint(
        'UNIQUE (company_id, name)',
        'Reference harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends("meter_type", "meter_label")
    def _compute_unit(self):
        mapping = {
            "km": "km",
            "hours": "hours",
            "cycles": "cycles",
            "fuel_l": "L",
            "fuel_gal": "Gal",
            "engine_hours": "hours",
            "runtime": "hours",
        }
        for rec in self:
            if rec.meter_type == "other":
                rec.unit = (rec.meter_label or "").strip() or "-"
            else:
                rec.unit = mapping.get(rec.meter_type, "-")

    @api.depends("registry_id", "meter_type", "reading_date", "value", "is_reset")
    def _compute_delta_value(self):
        """
        Hitung previous_value & delta_value berdasarkan reading sebelumnya (registry + meter_type).
        Delta hanya dihitung jika tidak reset dan nilai >= previous.
        """
        for rec in self:
            prev = rec._get_previous_reading()
            if not prev:
                rec.previous_value = 0.0
                rec.delta_value = 0.0
                continue

            rec.previous_value = prev.value or 0.0

            if rec.is_reset:
                rec.delta_value = 0.0
                continue

            # Default: delta = current - prev (minimal 0)
            delta = (rec.value or 0.0) - (prev.value or 0.0)
            rec.delta_value = max(0.0, delta)

    # -------------------------------------------------------------------------
    # Reference selection (safe optional integrations)
    # -------------------------------------------------------------------------
    @api.model
    def _selection_linked_document_ref(self):
        """Return only models guaranteed by this addon and its declared dependencies."""
        return [
            ("fleet.vehicle", "FleetOne Unit"),
            ("maintenance.request", "Maintenance Request"),
            ("stock.picking", "Stock Picking"),
            ("stock.move", "Stock Move"),
            ("res.partner", "Partner"),
        ]

    def _get_previous_reading(self):
        """
        Ambil reading sebelumnya (registry & meter_type sama), sebelum reading_date record ini.
        """
        self.ensure_one()
        domain = [
            ("registry_id", "=", self.registry_id.id),
            ("meter_type", "=", self.meter_type),
            ("id", "!=", self.id),
            ("active", "=", True),
        ]

        # cari yang lebih lama dari reading_date jika ada
        if self.reading_date:
            domain.append(("reading_date", "<", self.reading_date))

        return self.search(domain, order="reading_date desc, id desc", limit=1)

    # Public helper API (dipakai modul PM/AI nanti)
    @api.model
    def get_latest_value(self, registry_id, meter_type):
        """
        Return latest value untuk registry & meter_type.
        """
        rec = self.search(
            [
                ("registry_id", "=", registry_id),
                ("meter_type", "=", meter_type),
                ("active", "=", True),
            ],
            order="reading_date desc, id desc",
            limit=1,
        )
        return rec.value if rec else 0.0

    @api.model
    def get_latest_reading(self, registry_id, meter_type):
        """
        Return record latest meter reading (recordset 0/1).
        """
        return self.search(
            [
                ("registry_id", "=", registry_id),
                ("meter_type", "=", meter_type),
                ("active", "=", True),
            ],
            order="reading_date desc, id desc",
            limit=1,
        )

    # -------------------------------------------------------------------------
    # Display
    # -------------------------------------------------------------------------
    def name_get(self):
        res = []
        for rec in self:
            label = dict(self._fields["meter_type"].selection).get(rec.meter_type, rec.meter_type)
            reg = rec.registry_id.name or ""
            dt = fields.Datetime.to_string(rec.reading_date) if rec.reading_date else ""
            display = f"{label} {rec.value:g} {rec.unit or ''}".strip()
            if reg:
                display = f"[{reg}] {display}"
            if dt:
                display = f"{display} @ {dt}"
            res.append((rec.id, display))
        return res

    # -------------------------------------------------------------------------
    # Validations
    # -------------------------------------------------------------------------
    @api.constrains("value")
    def _check_value_non_negative(self):
        for rec in self:
            if rec.value is not None and rec.value < 0:
                raise ValidationError(_("Reading Value tidak boleh negatif."))

    @api.constrains("meter_type", "meter_label")
    def _check_other_meter_label(self):
        for rec in self:
            if rec.meter_type == "other" and not (rec.meter_label or "").strip():
                raise ValidationError(_("Jika Meter Type = Other, maka Meter Label wajib diisi."))

    @api.constrains("reading_date", "registry_id", "meter_type", "value", "is_reset")
    def _check_monotonic_reading(self):
        """
        Default rule: reading sebaiknya tidak turun dibanding sebelumnya,
        kecuali jika is_reset=True.
        """
        for rec in self:
            if rec.is_reset:
                continue
            prev = rec._get_previous_reading()
            if prev and rec.value < prev.value:
                raise ValidationError(
                    _(
                        "Reading Value (%s) tidak boleh lebih kecil dari reading sebelumnya (%s) "
                        "untuk meter type yang sama. Jika meter reset/rollover, centang 'Meter Reset'."
                    )
                    % (rec.value, prev.value)
                )

    # -------------------------------------------------------------------------
    # CRUD Overrides (normalize + optional reference name)
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            # auto reference
            if not vals.get("name") or vals.get("name") in (False, None, _("New"), "New"):
                company = self.env["res.company"].browse(vals.get("company_id") or self.env.company.id)
                number = seq.with_company(company).next_by_code("fleetone.component.meter")
                if not number or number in (_("New"), "New"):
                    raise ValidationError(_("Sequence fleetone.component.meter is missing, inactive or returned a placeholder. No record was created with a fallback New."))
                vals["name"] = number

            # normalize
            if vals.get("meter_label"):
                vals["meter_label"] = vals["meter_label"].strip()

        return super().create(vals_list)

    def write(self, vals):
        if vals.get("meter_label"):
            vals["meter_label"] = vals["meter_label"].strip()
        return super().write(vals)

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------
    def action_view_registry(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registry"),
            "res_model": "fleetone.component.registry",
            "res_id": self.registry_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_vehicle(self):
        self.ensure_one()
        if not self.vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }




