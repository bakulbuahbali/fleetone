# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from odoo.fields import Domain


class FleetOneVendor(models.Model):
    _name = "fleetone.vendor"
    _description = "FleetOne Vendor Profile"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.integration.mixin"]
    _order = "code, name"

    # -------------------------------------------------------------------------
    # Core Identity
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

    code = fields.Char(
        string="Vendor Code",
        required=True,
        copy=False,
        default="New",
        index=True,
        tracking=True,
        help="Kode unik vendor untuk internal FleetOne.",
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Vendor (Contact)",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('is_company','=',True)]",
        help="Kontak vendor utama. Informasi alamat/telepon/email mengikuti partner ini.",
    )

    name = fields.Char(
        string="Vendor Name",
        compute="_compute_name",
        store=True,
        index=True,
    )

    display_name = fields.Char(
        compute="_compute_display_name",
        store=True,
        index=True,
    )
    _vendor_code_company_unique = models.Constraint(
        "UNIQUE (code, company_id)",
        "Vendor Code must be unique per company.",
    )
    _vendor_partner_company_unique = models.Constraint(
        "UNIQUE (partner_id, company_id)",
        "A partner can only have one vendor profile per company.",
    )

    # -------------------------------------------------------------------------
    # Partner Fields (Related/Stored - ONLY for fields guaranteed to exist)
    # -------------------------------------------------------------------------
    partner_ref = fields.Char(related="partner_id.ref", string="Vendor Reference", store=True, readonly=False)
    vat = fields.Char(related="partner_id.vat", string="Tax ID", store=True, readonly=False)

    phone = fields.Char(related="partner_id.phone", store=True, readonly=False)

    # IMPORTANT:
    # Odoo 19 CE di environment kamu: res.partner tidak punya field 'mobile'.
    # Maka kita TIDAK boleh pakai related partner_id.mobile.
    # Kita gunakan compute+inverse yang aman dengan cek _fields.
    # mobile = fields.Char(
    #     string="Mobile",
    #     compute="_compute_mobile",
    #     inverse="_inverse_mobile",
    #     store=True,
    #     readonly=False,
    #     help="Nomor mobile vendor. Disimpan ke field partner yang tersedia (mobile / mobile_phone / phone).",
    # )
    # mobile_phone = fields.Char(
    #     string="Mobile",
    #     compute="_compute_mobile_phone",
    #     inverse="_inverse_mobile_phone",
    #     store=True,
    #     index=True,
    #     tracking=True,
    #     help="Nomor HP vendor. Aman untuk DB yang tidak memiliki res.partner.mobile.",
    # )
    mobile = fields.Char(
        string="Mobile",
        store=True,
        index=True,
        tracking=True,
        help="Nomor HP vendor. Aman untuk DB yang tidak memiliki res.partner.mobile.",
    )

    email = fields.Char(related="partner_id.email", store=True, readonly=False)
    website = fields.Char(related="partner_id.website", store=True, readonly=False)

    street = fields.Char(related="partner_id.street", store=True, readonly=False)
    street2 = fields.Char(related="partner_id.street2", store=True, readonly=False)
    city = fields.Char(related="partner_id.city", store=True, readonly=False)
    zip = fields.Char(related="partner_id.zip", store=True, readonly=False, index=True)
    state_id = fields.Many2one(related="partner_id.state_id", store=True, readonly=False)
    country_id = fields.Many2one(related="partner_id.country_id", store=True, readonly=False)

    contact_ids = fields.One2many(
        "res.partner",
        "parent_id",
        string="Vendor Contacts",
        domain="[('type','in',('contact','other'))]",
        help="Kontak person di bawah perusahaan vendor (child contacts dari partner utama).",
    )

    # -------------------------------------------------------------------------
    # Commercial Preferences
    # -------------------------------------------------------------------------
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    price_level_id = fields.Many2one(
        "fleetone.vendor.price.level",
        string="Price Level",
        tracking=True,
        help="Skema harga vendor (labor rate & parts markup).",
    )

    terms_id = fields.Many2one(
        "fleetone.vendor.terms",
        string="Terms",
        tracking=True,
        help="Terms pembayaran vendor (mis. Net 30).",
    )

    tax_code_id = fields.Many2one(
        "fleetone.tax.code",
        string="Tax Code",
        tracking=True,
        help="Tax code/rate vendor untuk kalkulasi pajak pembelian/parts (PO/receipt/RO).",
    )

    labor_rate = fields.Monetary(
        string="Default Labor Rate",
        currency_field="currency_id",
        tracking=True,
        help="Tarif tenaga kerja default. Jika kosong, sistem dapat ambil dari Price Level.",
    )

    parts_markup_pct = fields.Float(
        string="Default Parts Markup (%)",
        digits=(16, 4),
        tracking=True,
        help="Markup parts default (persentase). Jika kosong, sistem dapat ambil dari Price Level.",
    )

    tax_rate = fields.Float(
        string="Tax Rate (%)",
        digits=(16, 6),
        tracking=True,
        help="Rate pajak ringkas untuk reporting. Nilai ini bisa diambil dari Tax Code.",
    )

    payment_method = fields.Selection(
        [
            ("bank", "Bank Transfer"),
            ("cash", "Cash"),
            ("card", "Card"),
            ("check", "Check"),
            ("other", "Other"),
        ],
        string="Preferred Payment Method",
        default="bank",
        tracking=True,
    )

    purchase_notes = fields.Text(
        string="Purchase Notes",
        help="Catatan default untuk pembelian/PO/Receipt terkait vendor.",
    )

    repair_notes = fields.Text(
        string="Repair Notes",
        help="Catatan default untuk pekerjaan repair order ke vendor ini (outside repairs).",
    )

    # -------------------------------------------------------------------------
    # Compliance & Capability
    # -------------------------------------------------------------------------
    is_outside_repair_vendor = fields.Boolean(
        string="Outside Repair Vendor",
        default=True,
        tracking=True,
    )

    is_parts_supplier = fields.Boolean(
        string="Parts Supplier",
        default=True,
        tracking=True,
    )

    is_vehicle_supplier = fields.Boolean(
        string="Vehicle/Asset Supplier",
        default=False,
        tracking=True,
    )

    lead_time_days = fields.Integer(
        string="Lead Time (Days)",
        default=0,
        tracking=True,
    )

    warranty_policy = fields.Text(string="Warranty Policy")

    compliance_status = fields.Selection(
        [
            ("unknown", "Unknown"),
            ("pending", "Pending Review"),
            ("approved", "Approved"),
            ("blocked", "Blocked"),
        ],
        string="Compliance Status",
        default="unknown",
        tracking=True,
    )

    compliance_notes = fields.Text(string="Compliance Notes")

    # -------------------------------------------------------------------------
    # Coverage
    # -------------------------------------------------------------------------
    zip_coverage_ids = fields.One2many(
        "fleetone.vendor.zip.coverage",
        "vendor_id",
        string="ZIP Coverage",
    )

    coverage_zip_min = fields.Char(string="ZIP Min")
    coverage_zip_max = fields.Char(string="ZIP Max")

    # -------------------------------------------------------------------------
    # Contracts / Ratings
    # -------------------------------------------------------------------------
    contract_ids = fields.One2many("fleetone.vendor.contract", "vendor_id", string="Contracts / SLA")

    rating_ids = fields.One2many("fleetone.vendor.rating", "vendor_id", string="Ratings")

    rating_avg = fields.Float(
        string="Average Rating",
        digits=(16, 2),
        compute="_compute_rating_stats",
        store=True,
    )

    rating_count = fields.Integer(
        string="Rating Count",
        compute="_compute_rating_stats",
        store=True,
    )

    # -------------------------------------------------------------------------
    # Integrations (purchase, stock) - smart counts
    # -------------------------------------------------------------------------
    purchase_order_count = fields.Integer(
        string="PO Count",
        compute="_compute_purchase_counts",
        store=False,
    )

    picking_count = fields.Integer(
        string="Receipts Count",
        compute="_compute_purchase_counts",
        store=False,
    )

    # -------------------------------------------------------------------------
    # Notes
    # -------------------------------------------------------------------------
    notes = fields.Html(string="Internal Notes")

    # -------------------------------------------------------------------------
    # Computes
    # -------------------------------------------------------------------------
    @api.depends("partner_id.name")
    def _compute_name(self):
        for rec in self:
            rec.name = (rec.partner_id.name or "").strip()

    @api.depends("code", "name")
    def _compute_display_name(self):
        for rec in self:
            if rec.code and rec.code != "New":
                rec.display_name = f"[{rec.code}] {rec.name or ''}".strip()
            else:
                rec.display_name = rec.name or ""

    @api.depends("rating_ids.score")
    def _compute_rating_stats(self):
        for rec in self:
            scores = rec.rating_ids.mapped("score")
            rec.rating_count = len(scores)
            rec.rating_avg = sum(scores) / len(scores) if scores else 0.0

    def _compute_purchase_counts(self):
        PurchaseOrder = self.env["purchase.order"]
        StockPicking = self.env["stock.picking"]
        for rec in self:
            partner = rec.partner_id
            if not partner:
                rec.purchase_order_count = 0
                rec.picking_count = 0
                continue
            rec.purchase_order_count = PurchaseOrder.search_count([("partner_id", "child_of", partner.id)])
            rec.picking_count = StockPicking.search_count([("partner_id", "child_of", partner.id)])

    # -------------------------------------------------------------------------
    # SAFE Mobile mapping (no hard dependency on partner.mobile)
    # -------------------------------------------------------------------------
    def _get_partner_mobile_field(self):
        """Return the best available mobile-like field name on res.partner in this DB."""
        self.ensure_one()
        partner = self.partner_id
        if not partner:
            return None
        # Priority order
        for fname in ("mobile", "mobile_phone", "phone"):
            if partner._fields.get(fname):
                return fname
        return None

    # @api.depends("partner_id", "partner_id.phone")
    # def _compute_mobile_phone(self):
    #     for rec in self:
    #         rec.mobile_phone = False
    #         partner = rec.partner_id
    #         if not partner:
    #             continue
    #         # prioritas: mobile -> mobile_phone -> phone
    #         for fname in ("mobile", "mobile_phone", "phone"):
    #             if partner._fields.get(fname):
    #                 rec.mobile_phone = getattr(partner, fname) or False
    #                 break

    # def _inverse_mobile_phone(self):
    # for rec in self:
    #     partner = rec.partner_id
    #     if not partner:
    #         continue
    #     # tulis ke field paling “mobile-like” yang tersedia
    #     for fname in ("mobile", "mobile_phone", "phone"):
    #         if partner._fields.get(fname):
    #             setattr(partner, fname, rec.mobile_phone or False)
    #             break

    # @api.depends("partner_id", "partner_id.phone")
    # def _compute_mobile(self):
    #     for rec in self:
    #         rec.mobile = False
    #         if not rec.partner_id:
    #             continue

    #         fname = rec._get_partner_mobile_field()
    #         if not fname:
    #             rec.mobile = False
    #             continue

    #         rec.mobile = rec.partner_id[fname] or False

    def _inverse_mobile(self):
        for rec in self:
            if not rec.partner_id:
                continue
            fname = rec._get_partner_mobile_field()
            if not fname:
                # Kalau benar-benar tidak ada field apapun, kita diam (tidak crash).
                continue
            rec.partner_id[fname] = rec.mobile or False

    # -------------------------------------------------------------------------
    # Onchange
    # -------------------------------------------------------------------------
    @api.onchange("tax_code_id")
    def _onchange_tax_code_id(self):
        for rec in self:
            if rec.tax_code_id:
                rec.tax_rate = rec.tax_code_id.tax_rate or 0.0

    @api.onchange("price_level_id")
    def _onchange_price_level_id(self):
        for rec in self:
            pl = rec.price_level_id
            if not pl:
                continue
            if hasattr(pl, "labor_rate") and not rec.labor_rate:
                rec.labor_rate = pl.labor_rate or 0.0
            if hasattr(pl, "parts_markup_pct") and not rec.parts_markup_pct:
                rec.parts_markup_pct = pl.parts_markup_pct or 0.0

    # -------------------------------------------------------------------------
    # Constraints
    # -------------------------------------------------------------------------
    @api.constrains("coverage_zip_min", "coverage_zip_max")
    def _check_zip_range(self):
        for rec in self:
            if rec.coverage_zip_min and rec.coverage_zip_max and rec.coverage_zip_min > rec.coverage_zip_max:
                raise ValidationError(_("ZIP Min must be <= ZIP Max."))

    @api.constrains("tax_rate")
    def _check_tax_rate(self):
        for rec in self:
            if rec.tax_rate < 0:
                raise ValidationError(_("Tax Rate cannot be negative."))

    @api.constrains("parts_markup_pct")
    def _check_markup(self):
        for rec in self:
            if rec.parts_markup_pct < 0:
                raise ValidationError(_("Parts Markup cannot be negative."))

    # -------------------------------------------------------------------------
    # CRUD Overrides
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if not vals.get("code") or vals.get("code") == "New":
                vals["code"] = seq.next_by_code("fleetone.vendor") or "New"
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()

        records = super().create(vals_list)

        # Ensure supplier_rank on partner (Odoo uses supplier_rank to mark vendor)
        for rec in records:
            if rec.partner_id:
                if not rec.partner_id.is_company:
                    rec.partner_id.is_company = True
                if (rec.partner_id.supplier_rank or 0) < 1:
                    rec.partner_id.supplier_rank = 1
        return records

    def write(self, vals):
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        res = super().write(vals)
        for rec in self:
            if rec.partner_id and (rec.partner_id.supplier_rank or 0) < 1:
                rec.partner_id.supplier_rank = 1
        return res

    # -------------------------------------------------------------------------
    # Search helpers
    # -------------------------------------------------------------------------
    def name_get(self):
        return [(rec.id, rec.display_name or rec.name or rec.code or "") for rec in self]

    @api.model
    def _search_display_name(self, operator, value):
        """Search Vendor Code plus the main contact attributes in Odoo 19.

        Odoo 19 routes relational display-name lookups through
        ``_search_display_name``.  Returning a Domain keeps the search
        composable with record rules and caller-provided domains.
        """
        if not value:
            return Domain.TRUE
        return Domain.OR([
            Domain("code", operator, value),
            Domain("name", operator, value),
            Domain("phone", operator, value),
            Domain("email", operator, value),
            Domain("zip", operator, value),
        ])

    @api.model
    def _name_search(self, name="", args=None, operator="ilike", limit=100, name_get_uid=None):
        """Backward-compatible helper for preserved FleetOne integrations.

        The active original addon exposed ``_name_search``.  Odoo 19 itself
        now uses ``_search_display_name``; this wrapper remains so older
        FleetOne callers do not lose their API contract.
        """
        target = self.with_user(name_get_uid) if name_get_uid else self
        domain = Domain(args or [])
        if name:
            domain &= target._search_display_name(operator, name)
        return target.search(domain, limit=limit).ids

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------
    def action_view_purchase_orders(self):
        self.ensure_one()
        action = self.env.ref("purchase.purchase_form_action").read()[0]
        action["domain"] = [("partner_id", "child_of", self.partner_id.id)]
        action["context"] = dict(self.env.context, default_partner_id=self.partner_id.id)
        return action

    def action_view_receipts(self):
        self.ensure_one()
        action = self.env.ref("stock.action_picking_tree_all").read()[0]
        action["domain"] = [
            ("partner_id", "child_of", self.partner_id.id),
            ("picking_type_id.code", "=", "incoming"),
        ]
        action["context"] = dict(self.env.context, default_partner_id=self.partner_id.id)
        return action

    # -------------------------------------------------------------------------
    # Business helper
    # -------------------------------------------------------------------------
    @api.model
    def _zip_locator_domain(self, zip_code):
        """One domain allows company/capability/history filters BEFORE limit."""
        return [
            ("active", "=", True),
            "|", "|",
            ("zip", "=ilike", zip_code + "%"),
            ("zip_coverage_ids.zip", "=ilike", zip_code + "%"),
            "&", "&",
            ("coverage_zip_min", "!=", False),
            ("coverage_zip_max", "!=", False),
            "&",
            ("coverage_zip_min", "<=", zip_code),
            ("coverage_zip_max", ">=", zip_code),
        ]

    @api.model
    def find_vendors_by_zip(self, zip_code, limit=50, domain=None):
        zip_code = (zip_code or "").strip()
        if not zip_code:
            return self.browse()
        if not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ValidationError(_("Result limit must be between 1 and 500."))
        return self.search(self._zip_locator_domain(zip_code) + list(domain or []),
                           limit=limit, order="code, id")



class FleetOneVendorZipCoverageCompatibility(models.Model):
    """Compatibility extension for the original duplicate ZIP model declaration.

    The full model is owned by vendor_zip_coverage.py; keeping this extension
    preserves the original Python import surface without registering a second
    independent model definition.
    """
    _inherit = "fleetone.vendor.zip.coverage"



class FleetOneVendorRating(models.Model):
    _name = "fleetone.vendor.rating"
    _description = "FleetOne Vendor Rating"
    _inherit = ["mail.thread"]
    _order = "date desc, id desc"

    vendor_id = fields.Many2one("fleetone.vendor", required=True, ondelete="cascade", index=True)
    date = fields.Date(default=fields.Date.context_today, required=True)
    score = fields.Float(string="Score", digits=(16, 2), required=True, tracking=True)
    reviewer_id = fields.Many2one("res.users", string="Reviewer", default=lambda self: self.env.user, required=True)
    notes = fields.Text(string="Notes")

    @api.constrains("score")
    def _check_score(self):
        for rec in self:
            if rec.score < 0 or rec.score > 5:
                raise ValidationError(_("Score must be between 0 and 5."))

