# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentAttachment(models.Model):
    _name = "fleetone.component.attachment"
    _description = "FleetOne Component Attachment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "document_date desc, id desc"

    # -------------------------------------------------------------------------
    # Core
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan dokumen jika perlu tanpa menghapus histori.",
    )

    name = fields.Char(
        string="Title",
        required=True,
        index="trigram",
        tracking=True,
        translate=True,
        help="Judul dokumen/lampiran. Contoh: Invoice, Warranty Card, Installation Photo, Inspection Report.",
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
        help="Company pemilik dokumen.",
    )

    # -------------------------------------------------------------------------
    # Target: Template / Registry / Vehicle / Event
    # -------------------------------------------------------------------------
    template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        index=True,
        tracking=True,
        ondelete="cascade",
        help="Jika dokumen berlaku untuk template (umum).",
    )

    registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Component Registry",
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Jika dokumen spesifik untuk unit komponen (serial/registry).",
    )

    event_id = fields.Many2one(
        "fleetone.component.event",
        string="Component Event",
        index=True,
        tracking=True,
        ondelete="cascade",
        help="Jika dokumen terkait event tertentu (install/replace/inspection/repair, dll.).",
    )

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Opsional: kendaraan terkait (mis. foto pemasangan di kendaraan).",
    )

    # -------------------------------------------------------------------------
    # Document Meta
    # -------------------------------------------------------------------------
    document_type = fields.Selection(
        [
            ("photo", "Photo"),
            ("invoice", "Invoice"),
            ("warranty", "Warranty Card / Certificate"),
            ("manual", "Manual / Datasheet"),
            ("inspection", "Inspection Report"),
            ("service", "Service Record"),
            ("certificate", "Certificate"),
            ("other", "Other"),
        ],
        string="Document Type",
        default="other",
        required=True,
        index=True,
        tracking=True,
        help="Klasifikasi jenis dokumen untuk filter & reporting.",
    )

    document_date = fields.Date(
        string="Document Date",
        default=lambda self: fields.Date.context_today(self),
        index=True,
        tracking=True,
        help="Tanggal dokumen (invoice date, tanggal inspeksi, tanggal foto, dll.).",
    )

    reference = fields.Char(
        string="Reference No.",
        index=True,
        tracking=True,
        help="Nomor referensi dokumen (invoice no, certificate no, dsb.).",
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Partner",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Partner terkait dokumen (vendor/manufacturer/workshop) (opsional).",
    )

    description = fields.Text(
        translate=True,
        help="Deskripsi singkat dokumen (opsional).",
    )

    note = fields.Html(
        string="Internal Note",
        sanitize=True,
        sanitize_overridable=True,
        help="Catatan internal tambahan (opsional).",
    )

    # -------------------------------------------------------------------------
    # Main File Storage (core)
    # -------------------------------------------------------------------------
    attachment_id = fields.Many2one(
        "ir.attachment",
        string="File",
        required=True,
        tracking=True,
        ondelete="cascade",
        help="File fisik yang disimpan oleh Odoo (ir.attachment).",
    )

    mimetype = fields.Char(
        string="Mimetype",
        related="attachment_id.mimetype",
        store=True,
        readonly=True,
        help="Tipe file (otomatis).",
    )

    file_name = fields.Char(
        string="Filename",
        related="attachment_id.name",
        store=True,
        readonly=True,
        help="Nama file (otomatis).",
    )

    file_size = fields.Integer(
        string="File Size",
        related="attachment_id.file_size",
        store=True,
        readonly=True,
        help="Ukuran file (otomatis).",
    )

    url = fields.Char(
        string="URL",
        related="attachment_id.url",
        store=True,
        readonly=True,
        help="URL file jika attachment berupa link (otomatis).",
    )

    # Optional: store binary directly if you want a simpler UI (but still uses ir.attachment under the hood)
    # Not necessary here; we centralize via ir.attachment.

    # -------------------------------------------------------------------------
    # Access / Sharing
    # -------------------------------------------------------------------------
    is_public = fields.Boolean(
        string="Public",
        related="attachment_id.public",
        store=True,
        readonly=False,
        help="Jika aktif, attachment dapat diakses publik melalui URL (gunakan dengan hati-hati).",
    )

    # -------------------------------------------------------------------------
    # Optional integration pointer (safe)
    # -------------------------------------------------------------------------
    linked_document_ref = fields.Reference(
        string="Linked Document",
        selection="_selection_linked_document_ref",
        tracking=True,
        help="Opsional: tautkan dokumen ini ke dokumen/objek lain (PO, Transfer, Work Order, dll.) "
             "tanpa hard-depend ke addon lain.",
    )

    # -------------------------------------------------------------------------
    # Display Helpers
    # -------------------------------------------------------------------------
    display_name_full = fields.Char(
        string='Full Component Reference',
        compute="_compute_display_name_full",
        store=True,
        index=True,
        help="Nama tampilan gabungan untuk list/search.",
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends("name", "document_type", "registry_id.name", "template_id.name", "event_id.name", "vehicle_id.name")
    def _compute_display_name_full(self):
        for rec in self:
            tlabel = dict(self._fields["document_type"].selection).get(rec.document_type, rec.document_type)
            parts = [tlabel, rec.name or ""]
            if rec.registry_id:
                parts.append(f"REG:{rec.registry_id.name}")
            elif rec.template_id:
                parts.append(f"TEMPLATE:{rec.template_id.code or rec.template_id.name}")
            if rec.event_id:
                parts.append(f"EV:{rec.event_id.name}")
            if rec.vehicle_id:
                parts.append(f"@ {rec.vehicle_id.name}")
            rec.display_name_full = " / ".join([p for p in parts if p]).strip()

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

    def name_get(self):
        return [(rec.id, rec.display_name_full or rec.name or "") for rec in self]

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("template_id", "registry_id", "event_id")
    def _check_target_is_set(self):
        """
        Minimal salah satu target harus diisi agar dokumen tidak menggantung.
        """
        for rec in self:
            if not rec.template_id and not rec.registry_id and not rec.event_id and not rec.vehicle_id:
                raise ValidationError(
                    _("Minimal salah satu target harus diisi: Template, Registry, Event, atau Vehicle.")
                )

    @api.constrains("attachment_id")
    def _check_attachment_company(self):
        """
        Pastikan attachment mengikuti company yang sama bila company_id di attachment diset.
        Tidak memaksa karena ir.attachment.company_id bisa kosong (share lintas company),
        tapi kalau diisi harus konsisten.
        """
        for rec in self:
            att = rec.attachment_id
            if att and att.company_id and rec.company_id and att.company_id.id != rec.company_id.id:
                raise ValidationError(_("Company pada File tidak sesuai dengan Company dokumen ini."))

    @api.constrains("reference")
    def _check_reference_trim(self):
        for rec in self:
            if rec.reference and rec.reference != rec.reference.strip():
                raise ValidationError(_("Reference No. tidak boleh memiliki spasi di awal/akhir."))

    # -------------------------------------------------------------------------
    # Onchange
    # -------------------------------------------------------------------------
    @api.onchange("registry_id")
    def _onchange_registry_id(self):
        """
        Jika registry dipilih, auto isi vehicle (jika installed).
        """
        for rec in self:
            if rec.registry_id and rec.registry_id.vehicle_id:
                rec.vehicle_id = rec.registry_id.vehicle_id

    @api.onchange("event_id")
    def _onchange_event_id(self):
        """
        Jika event dipilih, auto isi registry/template/vehicle.
        """
        for rec in self:
            if rec.event_id:
                rec.registry_id = rec.event_id.registry_id
                rec.template_id = rec.event_id.template_id
                rec.vehicle_id = rec.event_id.vehicle_id or rec.vehicle_id

    @api.onchange("template_id")
    def _onchange_template_id(self):
        """
        Jika template dipilih dan registry kosong, biarkan.
        Jika registry terisi tapi template kosong, bisa diisi otomatis lewat onchange registry.
        """
        for rec in self:
            if rec.template_id and not rec.registry_id:
                # no forced action
                pass

    # -------------------------------------------------------------------------
    # CRUD Overrides (normalize + keep ir.attachment consistent)
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [self._normalize_vals(vals) for vals in vals_list]
        records = super().create(vals_list)
        records._sync_ir_attachment_res_model_res_id()
        return records

    def write(self, vals):
        vals = self._normalize_vals(vals)
        res = super().write(vals)
        self._sync_ir_attachment_res_model_res_id()
        return res

    def _normalize_vals(self, vals):
        vals = dict(vals or {})
        for k in ("name", "reference"):
            if vals.get(k):
                vals[k] = vals[k].strip()
        return vals

    def _sync_ir_attachment_res_model_res_id(self):
        """
        Sinkronkan ir.attachment res_model/res_id supaya file “menempel” ke dokumen target yang tepat.
        Strategi:
        - Utama: registry_id jika ada
        - else: template_id
        - else: event_id
        - else: vehicle_id
        Ini memudahkan pencarian attachment dari sisi record target.
        """
        for rec in self:
            att = rec.attachment_id
            if not att:
                continue

            # Determine best target
            if rec.registry_id:
                res_model = "fleetone.component.registry"
                res_id = rec.registry_id.id
            elif rec.template_id:
                res_model = "fleetone.component.template"
                res_id = rec.template_id.id
            elif rec.event_id:
                res_model = "fleetone.component.event"
                res_id = rec.event_id.id
            elif rec.vehicle_id:
                res_model = "fleet.vehicle"
                res_id = rec.vehicle_id.id
            else:
                # should not happen due to constraint
                continue

            write_vals = {}
            if att.res_model != res_model:
                write_vals["res_model"] = res_model
            if att.res_id != res_id:
                write_vals["res_id"] = res_id

            # Keep company aligned if attachment has company_id empty (optional)
            if not att.company_id and rec.company_id:
                write_vals["company_id"] = rec.company_id.id

            if write_vals:
                att.write(write_vals)

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------
    def action_open_file(self):
        """
        Buka file menggunakan action bawaan Odoo (ir.actions.act_url) bila attachment punya URL,
        atau gunakan action download dari ir.attachment.
        """
        self.ensure_one()
        att = self.attachment_id
        if not att:
            return False

        # If it's a URL type attachment
        if att.type == "url" and att.url:
            return {
                "type": "ir.actions.act_url",
                "name": _("Open Document"),
                "url": att.url,
                "target": "new",
            }

        # Standard binary attachment download
        return {
            "type": "ir.actions.act_url",
            "name": _("Download"),
            "url": f"/web/content/{att.id}?download=true",
            "target": "new",
        }

    def action_view_registry(self):
        self.ensure_one()
        if not self.registry_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Registry"),
            "res_model": "fleetone.component.registry",
            "res_id": self.registry_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_template(self):
        self.ensure_one()
        if not self.template_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Template"),
            "res_model": "fleetone.component.template",
            "res_id": self.template_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_event(self):
        self.ensure_one()
        if not self.event_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Event"),
            "res_model": "fleetone.component.event",
            "res_id": self.event_id.id,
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




