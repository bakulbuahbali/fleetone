# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneComponentEvent(models.Model):
    _name = "fleetone.component.event"
    _description = "FleetOne Component Event"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "event_date desc, id desc"

    # -------------------------------------------------------------------------
    # Core Identity
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan event jika perlu (tanpa menghapus histori).",
    )

    name = fields.Char(
        string="Event No.",
        required=True,
        copy=False,
        default=lambda self: _("New"),
        index=True,
        tracking=True,
        help="Nomor event unik (auto dari sequence).",
    )

    # -------------------------------------------------------------------------
    # Company / Audit
    # -------------------------------------------------------------------------
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
        help="Company pemilik event.",
    )

    user_id = fields.Many2one(
        "res.users",
        string="Recorded By",
        default=lambda self: self.env.user,
        tracking=True,
        help="User yang mencatat event.",
    )

    # -------------------------------------------------------------------------
    # Links: Template / Registry / Vehicle
    # -------------------------------------------------------------------------
    template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Template komponen yang terkait event ini.",
    )

    registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Component Registry",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Unit komponen (serial/registry) yang mengalami event ini.",
    )

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Kendaraan terkait event (mis. install/remove terjadi pada kendaraan ini).",
    )

    # -------------------------------------------------------------------------
    # Event Basics
    # -------------------------------------------------------------------------
    event_date = fields.Datetime(
        string="Event Date",
        default=lambda self: fields.Datetime.now(),
        required=True,
        index=True,
        tracking=True,
        help="Waktu kejadian event.",
    )

    event_type = fields.Selection(
        [
            ("create", "Created / Registered"),
            ("receive", "Received / In Stock"),
            ("install", "Installed"),
            ("remove", "Removed"),
            ("replace", "Replaced"),
            ("overhaul", "Overhaul"),
            ("repair", "Repair"),
            ("inspect", "Inspection"),
            ("failure", "Failure / Breakdown"),
            ("recall", "Recall"),
            ("transfer", "Transfer"),
            ("scrap", "Scrapped"),
            ("note", "Note"),
        ],
        string="Event Type",
        default="note",
        required=True,
        index=True,
        tracking=True,
        help="Jenis event lifecycle komponen.",
    )

    # For replace events, we may want to link the 'other side' (old/new)
    replaced_registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Replaced Registry (Optional)",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Opsional: jika event ini mencatat penggantian, tautkan registry yang digantikan/yang mengganti.",
    )

    description = fields.Char(
        string="Summary",
        tracking=True,
        help="Ringkasan singkat event.",
    )

    note = fields.Html(
        string="Details",
        sanitize=True,
        sanitize_overridable=True,
        help="Detail event (opsional) untuk audit/troubleshooting.",
    )

    # -------------------------------------------------------------------------
    # Meter Snapshot (km / hours)
    # -------------------------------------------------------------------------
    odometer_km = fields.Float(
        string="Odometer (km)",
        tracking=True,
        help="Odometer kendaraan saat event terjadi (opsional).",
    )

    hour_meter = fields.Float(
        string="Hour Meter",
        tracking=True,
        help="Hour meter saat event terjadi (opsional).",
    )

    # -------------------------------------------------------------------------
    # Cost Snapshot (optional: accounting/cost module can extend)
    # -------------------------------------------------------------------------
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        default=lambda self: self.env.company.currency_id,
        help="Mata uang biaya.",
    )

    parts_cost = fields.Monetary(
        string="Parts Cost",
        currency_field="currency_id",
        tracking=True,
        help="Biaya parts terkait event ini (opsional).",
    )

    labor_cost = fields.Monetary(
        string="Labor Cost",
        currency_field="currency_id",
        tracking=True,
        help="Biaya jasa/tenaga kerja terkait event ini (opsional).",
    )

    other_cost = fields.Monetary(
        string="Other Cost",
        currency_field="currency_id",
        tracking=True,
        help="Biaya lain-lain terkait event (opsional).",
    )

    total_cost = fields.Monetary(
        string="Total Cost",
        currency_field="currency_id",
        compute="_compute_total_cost",
        store=True,
        help="Total biaya (parts + labor + other).",
    )

    # -------------------------------------------------------------------------
    # Optional integration pointer (safe)
    # -------------------------------------------------------------------------
    linked_document_ref = fields.Reference(
        string="Linked Document",
        selection="_selection_linked_document_ref",
        tracking=True,
        help="Tautkan ke dokumen/objek lain (Work Order, Repair, Purchase, Inventory Transfer, dll.) "
             "secara opsional. Hanya model yang terpasang akan muncul.",
    )

    external_reference = fields.Char(
        string="External Reference",
        index=True,
        help="Referensi eksternal (nomor WO/RO, nomor invoice, dsb.) jika tidak memakai Linked Document.",
    )

    # -------------------------------------------------------------------------
    # Helpers / Display
    # -------------------------------------------------------------------------
    display_name_full = fields.Char(
        string='Full Component Reference',
        compute="_compute_display_name_full",
        store=True,
        index=True,
        help="Nama tampilan gabungan untuk list/search.",
    )

    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_event_name_company_uniq = models.Constraint(
        'UNIQUE (company_id, name)',
        'Event No. harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends("parts_cost", "labor_cost", "other_cost")
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = (rec.parts_cost or 0.0) + (rec.labor_cost or 0.0) + (rec.other_cost or 0.0)

    @api.depends("name", "event_type", "event_date", "registry_id.name", "template_id.name", "vehicle_id.name")
    def _compute_display_name_full(self):
        for rec in self:
            ev = dict(self._fields["event_type"].selection).get(rec.event_type, rec.event_type)
            reg = rec.registry_id.name or ""
            tmpl = rec.template_id.name or ""
            veh = rec.vehicle_id.name if rec.vehicle_id else ""
            date_str = fields.Datetime.to_string(rec.event_date) if rec.event_date else ""
            parts = [p for p in [rec.name, ev, tmpl, f"REG:{reg}" if reg else "", veh, date_str] if p]
            rec.display_name_full = " / ".join(parts)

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

    @api.onchange("registry_id")
    def _onchange_registry_id(self):
        """
        Jika registry dipilih, auto set template & vehicle (bila installed).
        """
        for rec in self:
            if rec.registry_id:
                rec.template_id = rec.registry_id.template_id
                rec.vehicle_id = rec.registry_id.vehicle_id or rec.vehicle_id

    @api.onchange("event_type")
    def _onchange_event_type(self):
        """
        Set default summary bila kosong.
        """
        for rec in self:
            if not rec.description:
                label = dict(self._fields["event_type"].selection).get(rec.event_type, rec.event_type)
                rec.description = label

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("registry_id", "template_id")
    def _check_registry_template_match(self):
        for rec in self:
            if rec.registry_id and rec.template_id and rec.registry_id.template_id.id != rec.template_id.id:
                raise ValidationError(_("Template pada event harus sama dengan template pada registry."))

    @api.constrains("odometer_km", "hour_meter")
    def _check_meter_non_negative(self):
        for rec in self:
            if rec.odometer_km is not None and rec.odometer_km < 0:
                raise ValidationError(_("Odometer (km) tidak boleh negatif."))
            if rec.hour_meter is not None and rec.hour_meter < 0:
                raise ValidationError(_("Hour Meter tidak boleh negatif."))

    @api.constrains("event_type", "vehicle_id")
    def _check_vehicle_required_for_certain_events(self):
        """
        Event tertentu logisnya harus terkait kendaraan.
        (Tidak kita paksa untuk semua agar fleksibel, tapi untuk install/remove/replace biasanya wajib.)
        """
        for rec in self:
            if rec.event_type in ("install", "remove", "replace") and not rec.vehicle_id:
                raise ValidationError(_("Event type '%s' memerlukan Vehicle.") % dict(self._fields["event_type"].selection).get(rec.event_type))

    # -------------------------------------------------------------------------
    # CRUD Overrides
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        self.check_access("create")
        seq = self.env["ir.sequence"]
        records = super().create(self._normalize_vals_list(vals_list, seq))

        # Setelah create: jika event_type termasuk lifecycle penting, sinkronkan registry
        # (aman & minimal — detailnya bisa di-extend oleh modul lain/wizard).
        records._apply_event_to_registry()
        return records

    def write(self, vals):
        res = super().write(self._normalize_vals(vals))
        # Jika update merubah lifecycle field penting, re-apply ke registry
        self._apply_event_to_registry()
        return res

    def _normalize_vals_list(self, vals_list, seq):
        # Serialize automatic and explicit creates per company. The database UNIQUE
        # constraint remains the final guard; no existing event is renamed/deleted.
        company_ids = sorted({vals.get("company_id") or self.env.company.id for vals in vals_list})
        if any(company_id not in self.env.companies.ids for company_id in company_ids):
            raise AccessError(_("Event company is outside your active allowed companies."))
        for company_id in company_ids:
            self.env.cr.execute("SELECT pg_advisory_xact_lock(%s, %s)", (176032, company_id))
        placeholders = (False, None, _("New"), "New")
        reserved = {(vals.get("company_id") or self.env.company.id, vals["name"])
                    for vals in vals_list if vals.get("name") not in placeholders}
        out = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("name") in placeholders:
                company_id = vals.get("company_id") or self.env.company.id
                vals["name"] = self._next_component_event_name(company_id, seq, reserved)
                reserved.add((company_id, vals["name"]))
            out.append(self._normalize_vals(vals, seq))
        return out

    def _check_event_numbering_setup(self, company_id=None, seq=None):
        company_id = company_id or self.env.company.id
        company = self.env["res.company"].browse(company_id).exists()
        if not company or company not in self.env.companies:
            raise AccessError(_("Event company is outside your active allowed companies."))
        # An ORM model recordset can be falsey and still expose next_by_code.
        # Test None explicitly; never use `if seq` for the model proxy.
        sequence_model = (seq if seq is not None else self.env["ir.sequence"]).with_company(company)
        available = sequence_model.search([
            ("code", "=", "fleetone.component.event"),
            ("active", "=", True),
            ("company_id", "in", [False, company.id]),
        ], limit=1)
        if not available:
            raise UserError(_("Component Event sequence is missing/inactive for company %s. Restore an active sequence with code fleetone.component.event before creating events.") % company.display_name)
        return company, sequence_model

    def _next_component_event_name(self, company_id=None, seq=None, reserved=None):
        company, sequence_model = self._check_event_numbering_setup(company_id, seq)
        reserved = reserved if reserved is not None else set()
        # Bounded stale-counter reconciliation by consuming normal sequence values.
        # Never reset number_next or derive production identity from record counts.
        for attempt in range(128):
            number = sequence_model.next_by_code("fleetone.component.event")
            if not number or number in (_("New"), "New"):
                raise UserError(_("Component Event sequence returned no valid number. The event was not created; no fallback New is allowed."))
            if (company.id, number) in reserved:
                continue
            if not self.with_context(active_test=False).search_count([
                ("company_id", "=", company.id), ("name", "=", number),
            ]):
                return number
        raise UserError(_("Component Event numbering is still colliding after 128 candidates. Review the configured company sequence/prefix; no event was overwritten and no sequence counter was reset."))

    def _normalize_vals(self, vals, seq=None):
        """
        Normalisasi string + auto sequence.
        """
        vals = dict(vals or {})

        # Auto sequence for name
        if "name" not in vals or vals.get("name") in (False, None, _("New"), "New"):
            if seq is not None:
                vals["name"] = self._next_component_event_name(vals.get("company_id") or self.env.company.id, seq)

        for k in ("description", "external_reference"):
            if vals.get(k):
                vals[k] = vals[k].strip()

        # Jika user isi registry_id tapi lupa template_id, isi otomatis (aman)
        if vals.get("registry_id") and not vals.get("template_id"):
            reg = self.env["fleetone.component.registry"].browse(vals["registry_id"])
            if reg.exists():
                vals["template_id"] = reg.template_id.id
                # default vehicle dari registry jika installed
                if reg.vehicle_id and not vals.get("vehicle_id"):
                    vals["vehicle_id"] = reg.vehicle_id.id

        return vals

    # -------------------------------------------------------------------------
    # Registry synchronization (minimal, safe)
    # -------------------------------------------------------------------------
    def _apply_event_to_registry(self):
        """
        Sinkronisasi MINIMAL antara event & registry.
        Prinsip:
        - Jangan override data jika user sudah mengisi manual di registry (kecuali event logisnya final).
        - Fokus pada state, vehicle_id, tanggal install/remove, dan snapshot meter bila ada.
        """
        for ev in self:
            reg = ev.registry_id
            if not reg:
                continue

            # Pastikan template sinkron
            if reg.template_id.id != ev.template_id.id:
                # Hindari write loop jika data aneh; validasi sudah menangkap mismatch,
                # tapi ini menjaga keamanan bila data lama migrasi.
                continue

            vals = {}

            # INSTALL
            if ev.event_type == "install":
                vals["state"] = "installed"
                vals["vehicle_id"] = ev.vehicle_id.id if ev.vehicle_id else reg.vehicle_id.id
                vals.setdefault("install_date", fields.Date.to_date(ev.event_date) if ev.event_date else reg.install_date)
                if ev.odometer_km:
                    vals["install_odometer_km"] = ev.odometer_km
                if ev.hour_meter:
                    vals["install_hours"] = ev.hour_meter
                # default warranty_start_date mengikuti install_date bila belum ada
                if not reg.warranty_start_date and vals.get("install_date"):
                    vals["warranty_start_date"] = vals["install_date"]

            # REMOVE
            elif ev.event_type == "remove":
                vals["state"] = "removed"
                # vehicle diset False agar jelas sudah tidak terpasang
                vals["vehicle_id"] = False
                vals.setdefault("remove_date", fields.Date.to_date(ev.event_date) if ev.event_date else reg.remove_date)
                if ev.odometer_km:
                    vals["remove_odometer_km"] = ev.odometer_km
                if ev.hour_meter:
                    vals["remove_hours"] = ev.hour_meter

            # RECEIVE / IN STOCK
            elif ev.event_type == "receive":
                # Jika komponen belum installed, set in_stock
                if reg.state in ("draft", "removed"):
                    vals["state"] = "in_stock"
                    vals["vehicle_id"] = False

            # SCRAP
            elif ev.event_type == "scrap":
                vals["state"] = "scrapped"
                vals["vehicle_id"] = False

            # REPLACE: biasanya dicatat oleh wizard (old remove + new install).
            # Di sini kita tidak melakukan otomatis kompleks agar tidak mengacaukan dua registry.
            elif ev.event_type == "replace":
                # Minimal: jika event replace ditulis untuk registry "lama", anggap removed.
                # Jika replaced_registry_id diisi dan itu registry "baru", ia akan punya event install sendiri.
                if reg.state == "installed":
                    vals["state"] = "removed"
                    vals["vehicle_id"] = False
                    vals.setdefault("remove_date", fields.Date.to_date(ev.event_date) if ev.event_date else reg.remove_date)
                    if ev.odometer_km:
                        vals["remove_odometer_km"] = ev.odometer_km
                    if ev.hour_meter:
                        vals["remove_hours"] = ev.hour_meter

            # Apply only if we actually have something to update
            if vals:
                # Jangan overwrite nilai existing dengan None/False yang tidak perlu kecuali state/vehicle memang sengaja.
                clean_vals = {}
                for k, v in vals.items():
                    if k in ("state", "vehicle_id"):
                        clean_vals[k] = v
                        continue
                    if v not in (False, None, "", 0) or (k in ("install_odometer_km", "remove_odometer_km", "install_hours", "remove_hours") and v):
                        clean_vals[k] = v

                if clean_vals:
                    reg.write(clean_vals)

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




