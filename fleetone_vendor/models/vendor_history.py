# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneVendorHistory(models.Model):
    _name = "fleetone.vendor.history"
    _description = "FleetOne Vendor History"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"
    _rec_name = "display_name"

    # -------------------------------------------------------------------------
    # Core
    # -------------------------------------------------------------------------
    active = fields.Boolean(default=True, tracking=True)

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )

    vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Vendor",
        required=True,
        ondelete="cascade",
        index=True,
        tracking=True,
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Vendor Contact",
        compute="_compute_partner_id",
        store=True,
        index=True,
        help="Partner utama vendor (diambil dari vendor.partner_id).",
    )

    date = fields.Datetime(
        string="Date",
        required=True,
        default=fields.Datetime.now,
        index=True,
        tracking=True,
    )

    event_type = fields.Selection(
        [
            ("communication", "Communication"),
            ("note", "Internal Note"),
            ("compliance", "Compliance"),
            ("contract", "Contract / SLA"),
            ("rating", "Service Rating"),
            ("coverage", "ZIP Coverage"),
            ("terms", "Terms"),
            ("price_level", "Price Level"),
            ("tax", "Tax / Tax Code"),
            ("purchase", "Purchase (PO/RFQ)"),
            ("receipt", "Receipt (Incoming)"),
            ("bill", "Vendor Bill"),
            ("payment", "Payment"),
            ("service", "Service / Repair"),
            ("other", "Other"),
        ],
        string="Event Type",
        required=True,
        default="other",
        index=True,
        tracking=True,
    )

    direction = fields.Selection(
        [
            ("in", "Incoming"),
            ("out", "Outgoing"),
            ("na", "N/A"),
        ],
        string="Direction",
        default="na",
        index=True,
        tracking=True,
        help="Arah interaksi/dokumen: masuk/keluar/tidak berlaku.",
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="confirmed",
        index=True,
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # Reference / Source document (generic, safe)
    # -------------------------------------------------------------------------
    reference = fields.Char(
        string="Reference",
        index=True,
        tracking=True,
        help="Nomor dokumen / referensi eksternal (PO, invoice, ticket, dsb).",
    )

    source_model = fields.Char(
        string="Source Model",
        index=True,
        help="Nama model sumber (mis: purchase.order, stock.picking, fleet.vehicle.log.services).",
    )

    source_res_id = fields.Integer(
        string="Source Record ID",
        index=True,
        help="ID record pada model sumber.",
    )

    source_display = fields.Char(
        string="Source",
        compute="_compute_source_display",
        store=False,
        help="Tampilan cepat 'model,id' untuk debugging & audit trail.",
    )

    # -------------------------------------------------------------------------
    # Optional context fields (enterprise-friendly)
    # -------------------------------------------------------------------------
    user_id = fields.Many2one(
        "res.users",
        string="Created By",
        default=lambda self: self.env.user,
        index=True,
        readonly=True,
    )

    responsible_id = fields.Many2one(
        "res.users",
        string="Responsible",
        tracking=True,
        help="PIC internal untuk follow-up / eksekusi.",
    )

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle",
        tracking=True,
        help="Opsional: jika history terkait kendaraan tertentu.",
    )

    odometer = fields.Float(
        string="Odometer",
        digits=(16, 2),
        tracking=True,
        help="Opsional: odometer saat kejadian (jika terkait kendaraan).",
    )

    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    amount_total = fields.Monetary(
        string="Amount",
        currency_field="currency_id",
        tracking=True,
        help="Opsional: nilai transaksi (PO/bill/payment).",
    )

    summary = fields.Char(
        string="Summary",
        tracking=True,
        help="Ringkasan singkat untuk timeline vendor.",
    )

    details = fields.Html(
        string="Details",
        help="Detail event (boleh HTML sederhana). Hindari karakter & mentah pada XML data, gunakan &amp;.",
    )

    notes = fields.Text(
        string="Notes",
        help="Catatan tambahan (plain text).",
    )

    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        index=True,
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends("vendor_id.partner_id")
    def _compute_partner_id(self):
        for rec in self:
            rec.partner_id = rec.vendor_id.partner_id.id if rec.vendor_id and rec.vendor_id.partner_id else False

    def _compute_source_display(self):
        for rec in self:
            if rec.source_model and rec.source_res_id:
                rec.source_display = "%s,%s" % (rec.source_model, rec.source_res_id)
            else:
                rec.source_display = False

    @api.depends("vendor_id", "event_type", "reference", "date")
    def _compute_display_name(self):
        for rec in self:
            vendor = rec.vendor_id.display_name or rec.vendor_id.name or _("Vendor")
            ev = dict(self._fields["event_type"].selection).get(rec.event_type, rec.event_type or "")
            ref = rec.reference or ""
            if ref:
                rec.display_name = "%s - %s (%s)" % (vendor, ev, ref)
            else:
                rec.display_name = "%s - %s" % (vendor, ev)

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    @api.constrains("vendor_id", "company_id", "vehicle_id")
    def _check_history_company(self):
        for record in self:
            if record.vendor_id.company_id != record.company_id:
                raise ValidationError(_("Vendor history must belong to the vendor's company."))
            if record.vehicle_id.company_id and record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Service history and Unit must belong to the same company."))

    @api.constrains("source_res_id")
    def _check_source_res_id(self):
        for rec in self:
            if rec.source_res_id and rec.source_res_id < 0:
                raise ValidationError(_("Source Record ID cannot be negative."))

    @api.constrains("date")
    def _check_date(self):
        for rec in self:
            if not rec.date:
                raise ValidationError(_("Date is required."))

    # -------------------------------------------------------------------------
    # Helpers (safe integration points)
    # -------------------------------------------------------------------------
    @api.model
    def log_event(
        self,
        vendor,
        event_type="other",
        summary=None,
        reference=None,
        source_model=None,
        source_res_id=None,
        amount_total=0.0,
        vehicle=None,
        odometer=0.0,
        details_html=None,
        notes=None,
        responsible=None,
        state="confirmed",
        direction="na",
        company=None,
    ):
        """
        Helper aman untuk membuat history dari modul lain.
        - vendor bisa record fleetone.vendor atau id.
        - source_model/source_res_id sifatnya opsional, tidak memaksa dependency model tertentu.
        """
        vendor_rec = vendor if isinstance(vendor, models.BaseModel) else self.env["fleetone.vendor"].browse(int(vendor))
        if not vendor_rec or not vendor_rec.exists():
            raise ValidationError(_("Vendor is required to log history."))

        company_rec = company if isinstance(company, models.BaseModel) else (self.env["res.company"].browse(company) if company else vendor_rec.company_id)
        vals = {
            "company_id": company_rec.id,
            "vendor_id": vendor_rec.id,
            "event_type": event_type or "other",
            "summary": summary or False,
            "reference": reference or False,
            "source_model": source_model or False,
            "source_res_id": int(source_res_id) if source_res_id else 0,
            "amount_total": amount_total or 0.0,
            "vehicle_id": vehicle.id if isinstance(vehicle, models.BaseModel) else (int(vehicle) if vehicle else False),
            "odometer": odometer or 0.0,
            "details": details_html or False,
            "notes": notes or False,
            "responsible_id": responsible.id if isinstance(responsible, models.BaseModel) else (int(responsible) if responsible else False),
            "state": state or "confirmed",
            "direction": direction or "na",
        }
        return self.create(vals)

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------
    def action_open_source(self):
        """
        Buka dokumen sumber jika source_model & source_res_id valid.
        Aman: cek model ada di registry.
        """
        self.ensure_one()
        if not self.source_model or not self.source_res_id:
            raise ValidationError(_("No source document is linked to this history line."))

        if self.source_model not in self.env.registry.models:
            raise ValidationError(_("Source model '%s' is not available in this database.") % (self.source_model,))

        record = self.env[self.source_model].browse(self.source_res_id)
        if not record.exists():
            raise ValidationError(_("Source record does not exist (model: %s, id: %s).") % (self.source_model, self.source_res_id))

        # Default action: open form view
        return {
            "type": "ir.actions.act_window",
            "name": _("Source Document"),
            "res_model": self.source_model,
            "res_id": record.id,
            "view_mode": "form",
            "target": "current",
        }

    # -------------------------------------------------------------------------
    # Housekeeping: simple domain helper for vendor timeline
    # -------------------------------------------------------------------------
    @api.model
    def get_vendor_timeline_domain(self, vendor_id, date_from=None, date_to=None, event_types=None):
        """
        Utility domain builder untuk dipakai di action atau wizard filter timeline.
        """
        domain = [("vendor_id", "=", int(vendor_id))]
        if date_from:
            domain.append(("date", ">=", date_from))
        if date_to:
            domain.append(("date", "<=", date_to))
        if event_types:
            domain.append(("event_type", "in", list(event_types)))
        return domain

