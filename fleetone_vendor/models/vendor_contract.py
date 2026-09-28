
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetoneVendorContract(models.Model):
    _name = "fleetone.vendor.contract"
    _description = "FleetOne Vendor Contract"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_start desc, id desc"

    # -------------------------------------------------------------------------
    # Core Identity
    # -------------------------------------------------------------------------
    name = fields.Char(
        string="Contract Name",
        required=True,
        tracking=True,
        help="Nama kontrak yang mudah dikenali (mis. 'Annual Service Agreement 2026').",
    )

    contract_code = fields.Char(
        string="Contract Code",
        index=True,
        tracking=True,
        help="Kode kontrak internal (opsional). Mirip konsep Contract Code pada sistem referensi.",
    )

    active = fields.Boolean(default=True)

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
    )

    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    # -------------------------------------------------------------------------
    # Relations
    # -------------------------------------------------------------------------
    vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Vendor",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Vendor yang terikat dalam kontrak ini.",
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Vendor Partner",
        related="vendor_id.partner_id",
        store=True,
        readonly=True,
    )

    # Aman: jangan related langsung ke partner.mobile (di Odoo 19 CE bisa tidak ada)
    vendor_contact_phone = fields.Char(
        string="Vendor Phone",
        compute="_compute_vendor_contact_fields",
        store=True,
        readonly=False,
        tracking=True,
        help="Nomor telepon vendor (fallback aman dari field partner yang mungkin tidak ada).",
    )

    vendor_contact_mobile = fields.Char(
        string="Vendor Mobile",
        compute="_compute_vendor_contact_fields",
        store=True,
        readonly=False,
        tracking=True,
        help="Nomor mobile vendor (fallback aman dari field partner yang mungkin tidak ada).",
    )

    vendor_contact_email = fields.Char(
        string="Vendor Email",
        compute="_compute_vendor_contact_fields",
        store=True,
        readonly=False,
        tracking=True,
        help="Email vendor (fallback aman).",
    )

    # -------------------------------------------------------------------------
    # Contract Lifecycle
    # -------------------------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("suspended", "Suspended"),
            ("expired", "Expired"),
            ("terminated", "Terminated"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
        index=True,
    )

    date_start = fields.Date(
        string="Start Date",
        tracking=True,
        required=True,
        default=fields.Date.context_today,
    )

    date_end = fields.Date(
        string="End Date",
        tracking=True,
        help="Tanggal berakhir kontrak. Jika kosong, kontrak dianggap tidak memiliki end date.",
    )

    renewal_date = fields.Date(
        string="Renewal Date",
        tracking=True,
        help="Tanggal rencana perpanjangan (opsional).",
    )

    auto_renew = fields.Boolean(
        string="Auto Renew",
        default=False,
        tracking=True,
        help="Jika aktif, kontrak ini ditandai untuk proses perpanjangan otomatis (logic eksekusi bisa via cron).",
    )

    termination_date = fields.Date(
        string="Termination Date",
        tracking=True,
        help="Tanggal terminasi kontrak (jika terminated).",
    )

    termination_reason = fields.Text(
        string="Termination Reason",
        tracking=True,
        help="Alasan terminasi kontrak.",
    )

    # -------------------------------------------------------------------------
    # Commercial Terms
    # -------------------------------------------------------------------------
    payment_term_id = fields.Many2one(
        "account.payment.term",
        string="Payment Terms",
        tracking=True,
        help="Termin pembayaran untuk transaksi terkait vendor ini (jika modul accounting tersedia).",
    )

    tax_note = fields.Char(
        string="Tax Notes",
        tracking=True,
        help="Catatan terkait pajak/PPN/PPh dan aturan vendor.",
    )

    contract_value = fields.Monetary(
        string="Contract Value",
        currency_field="currency_id",
        tracking=True,
        help="Nilai kontrak (opsional).",
    )

    price_level_id = fields.Many2one(
        "fleetone.vendor.price.level",
        string="Price Level",
        tracking=True,
        help="Skema harga vendor (labor rate & parts markup).",
    )

    labor_rate = fields.Monetary(
        string="Labor Rate",
        currency_field="currency_id",
        tracking=True,
        help="Tarif labor default di kontrak ini (bisa override per pekerjaan/RO).",
    )

    parts_markup_pct = fields.Float(
        string="Parts Markup (%)",
        digits=(16, 4),
        tracking=True,
        help="Markup parts default (persen). Contoh: 10 = 10%.",
    )

    discount_pct = fields.Float(
        string="Discount (%)",
        digits=(16, 4),
        tracking=True,
        help="Diskon default atas jasa/parts jika berlaku.",
    )

    # Snapshot pricing (agar kontrak tetap konsisten walaupun master price level berubah)
    pricing_snapshot_json = fields.Text(
        string="Pricing Snapshot (JSON)",
        tracking=False,
        help="Snapshot konfigurasi pricing saat kontrak diaktifkan (opsional, untuk audit).",
    )

    # -------------------------------------------------------------------------
    # Service Scope / Coverage
    # -------------------------------------------------------------------------
    service_scope = fields.Selection(
        [
            ("general", "General Service"),
            ("maintenance", "Preventive Maintenance"),
            ("repair", "Repair"),
            ("tire", "Tire Service"),
            ("body", "Body & Paint"),
            ("inspection", "Inspection"),
            ("custom", "Custom"),
        ],
        string="Service Scope",
        default="general",
        required=True,
        tracking=True,
        help="Ruang lingkup utama layanan pada kontrak ini.",
    )

    scope_notes = fields.Text(
        string="Scope Notes",
        tracking=True,
        help="Catatan detail ruang lingkup, pengecualian, dan aturan coverage.",
    )

    covered_unit_ids = fields.Many2many(
        "fleet.vehicle",
        "fleetone_vendor_contract_fleet_vehicle_rel",
        "contract_id",
        "vehicle_id",
        string="Covered Vehicles",
        tracking=False,
        help="Kendaraan yang dicakup kontrak (opsional). Kosong berarti berlaku umum (tergantung kebijakan).",
    )

    # -------------------------------------------------------------------------
    # SLA / Performance
    # -------------------------------------------------------------------------
    sla_enabled = fields.Boolean(
        string="SLA Enabled",
        default=False,
        tracking=True,
    )

    sla_response_hours = fields.Float(
        string="SLA Response (Hours)",
        digits=(16, 2),
        tracking=True,
        help="Target waktu respons (jam) sejak request dibuat.",
    )

    sla_resolution_hours = fields.Float(
        string="SLA Resolution (Hours)",
        digits=(16, 2),
        tracking=True,
        help="Target waktu penyelesaian (jam).",
    )

    warranty_days = fields.Integer(
        string="Service Warranty (Days)",
        tracking=True,
        help="Garansi pekerjaan/jasa dalam hari.",
    )

    kpi_target_rating = fields.Float(
        string="Target Rating",
        digits=(16, 2),
        tracking=True,
        help="Target rating vendor untuk kontrak ini (mis. minimal 4.0).",
    )

    kpi_notes = fields.Text(
        string="KPI Notes",
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # Operational Integration
    # -------------------------------------------------------------------------
    reference = fields.Char(
        string="Reference",
        tracking=True,
        help="Referensi eksternal: nomor kontrak vendor, nomor tender, dll.",
    )

    internal_notes = fields.Text(
        string="Internal Notes",
        tracking=True,
    )

    document_count = fields.Integer(
        string="Documents",
        compute="_compute_document_count",
    )
    
    line_ids = fields.One2many(
        comodel_name="fleetone.vendor.contract.line",
        inverse_name="contract_id",
        string="Contract Lines",
        copy=True,
        tracking=True,
        help="Detail baris kontrak: SLA / rate / scope / item per ketentuan kontrak.",
    )

    # -------------------------------------------------------------------------
    # Constraints / Onchange
    # -------------------------------------------------------------------------
    @api.constrains("date_start", "date_end")
    def _check_date_range(self):
        for rec in self:
            if rec.date_end and rec.date_start and rec.date_end < rec.date_start:
                raise ValidationError(_("End Date must be greater than or equal to Start Date."))

    @api.depends("vendor_id", "partner_id")
    def _compute_vendor_contact_fields(self):
        """
        Aman untuk Odoo 19 CE:
        - Jangan related langsung ke partner.mobile karena field bisa tidak ada pada beberapa setup.
        - Gunakan fallback: cek _fields dulu, lalu ambil nilai yang tersedia.
        """
        for rec in self:
            partner = rec.partner_id
            phone = ""
            mobile = ""
            email = ""
            if partner:
                # phone
                if partner._fields.get("phone"):
                    phone = partner.phone or ""
                # mobile fallback (jika tidak ada, coba mobile_phone atau phone)
                if partner._fields.get("mobile"):
                    mobile = partner.mobile or ""
                elif partner._fields.get("mobile_phone"):
                    mobile = partner.mobile_phone or ""
                else:
                    mobile = (partner.phone or "") if partner._fields.get("phone") else ""
                # email
                if partner._fields.get("email"):
                    email = partner.email or ""

            rec.vendor_contact_phone = phone
            rec.vendor_contact_mobile = mobile
            rec.vendor_contact_email = email

    # -------------------------------------------------------------------------
    # Smart buttons / attachments
    # -------------------------------------------------------------------------
    def _compute_document_count(self):
        Attachment = self.env["ir.attachment"]
        for rec in self:
            rec.document_count = Attachment.search_count(
                [("res_model", "=", rec._name), ("res_id", "=", rec.id)]
            )

    def action_view_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Documents"),
            "res_model": "ir.attachment",
            "view_mode": "kanban,list,form",
            "domain": [("res_model", "=", self._name), ("res_id", "=", self.id)],
            "context": {
                "default_res_model": self._name,
                "default_res_id": self.id,
            },
        }

    # -------------------------------------------------------------------------
    # State transitions
    # -------------------------------------------------------------------------
    def action_set_draft(self):
        for rec in self:
            rec.write({"state": "draft"})

    def action_activate(self):
        for rec in self:
            vals = {"state": "active"}
            # Snapshot pricing saat aktivasi (opsional; biar stabil saat master berubah)
            vals["pricing_snapshot_json"] = rec._build_pricing_snapshot_json()
            rec.write(vals)

    def action_suspend(self):
        for rec in self:
            rec.write({"state": "suspended"})

    def action_expire(self):
        for rec in self:
            rec.write({"state": "expired"})

    def action_terminate(self, reason=None, termination_date=None):
        for rec in self:
            rec.write(
                {
                    "state": "terminated",
                    "termination_reason": reason or rec.termination_reason,
                    "termination_date": termination_date or fields.Date.context_today(self),
                }
            )

    def action_renew_copy(self):
        """
        Buat draft kontrak baru sebagai renewal (copy dari kontrak lama),
        tanggal start diset hari ini, end date kosong (user atur).
        """
        self.ensure_one()
        new_contract = self.copy(
            default={
                "name": _("%s (Renewal)") % (self.name,),
                "state": "draft",
                "date_start": fields.Date.context_today(self),
                "date_end": False,
                "renewal_date": False,
                "termination_date": False,
                "termination_reason": False,
                "active": True,
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor Contract"),
            "res_model": "fleetone.vendor.contract",
            "view_mode": "form",
            "res_id": new_contract.id,
            "target": "current",
        }

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------
    def _build_pricing_snapshot_json(self):
        """
        Snapshot minimal untuk audit. Tidak memerlukan modul tambahan.
        Format JSON sederhana (string), supaya tidak memicu dependency.
        """
        self.ensure_one()
        # Hindari import json berat? Aman pakai python stdlib.
        import json

        data = {
            "price_level_id": self.price_level_id.id or False,
            "price_level_name": self.price_level_id.display_name if self.price_level_id else "",
            "labor_rate": float(self.labor_rate or 0.0),
            "parts_markup_pct": float(self.parts_markup_pct or 0.0),
            "discount_pct": float(self.discount_pct or 0.0),
            "currency": self.currency_id.name if self.currency_id else "",
            "snapshot_date": fields.Datetime.now().isoformat(),
        }
        return json.dumps(data, ensure_ascii=False, sort_keys=True)


class FleetoneVendorContractLine(models.Model):
    """
    Detail item kontrak (opsional):
    - bisa digunakan untuk daftar layanan / paket / ketentuan biaya.
    """
    _name = "fleetone.vendor.contract.line"
    _description = "FleetOne Vendor Contract Line"
    _order = "sequence, id"

    sequence = fields.Integer(default=10)

    contract_id = fields.Many2one(
        "fleetone.vendor.contract",
        string="Contract",
        required=True,
        index=True,
        ondelete="cascade",
    )

    company_id = fields.Many2one(
        related="contract_id.company_id",
        store=True,
        readonly=True,
    )

    name = fields.Char(
        string="Description",
        required=True,
        help="Deskripsi item kontrak: jenis layanan, paket, atau klausul biaya.",
    )

    service_scope = fields.Selection(
        related="contract_id.service_scope",
        store=True,
        readonly=True,
    )

    qty = fields.Float(
        string="Quantity",
        digits=(16, 2),
        default=1.0,
    )

    uom_text = fields.Char(
        string="UoM",
        help="Satuan teks (mis. 'job', 'hour', 'visit').",
    )

    price_unit = fields.Monetary(
        string="Unit Price",
        currency_field="currency_id",
        help="Harga satuan untuk item kontrak (opsional).",
    )

    currency_id = fields.Many2one(
        related="contract_id.currency_id",
        store=True,
        readonly=True,
    )

    subtotal = fields.Monetary(
        string="Subtotal",
        currency_field="currency_id",
        compute="_compute_subtotal",
        store=True,
    )

    note = fields.Text(string="Notes")

    @api.depends("qty", "price_unit")
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = (line.qty or 0.0) * (line.price_unit or 0.0)

