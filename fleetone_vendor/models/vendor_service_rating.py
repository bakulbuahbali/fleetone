# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneVendorServiceRating(models.Model):
    _name = "fleetone.vendor.service.rating"
    _description = "FleetOne Vendor Service Rating"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    active = fields.Boolean(default=True, tracking=True)

    # -------------------------------------------------------------------------
    # Company / Vendor
    # -------------------------------------------------------------------------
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

    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    # -------------------------------------------------------------------------
    # Identity / Reference
    # -------------------------------------------------------------------------
    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        default="New",
        index=True,
        tracking=True,
        help="Nomor referensi internal untuk penilaian layanan vendor.",
    )

    date = fields.Date(
        string="Rating Date",
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )

    period_month = fields.Selection(
        [(str(i), str(i)) for i in range(1, 13)],
        string="Period Month",
        tracking=True,
        help="Opsional untuk pelaporan periodik (bulan).",
    )

    period_year = fields.Integer(
        string="Period Year",
        tracking=True,
        help="Opsional untuk pelaporan periodik (tahun).",
    )

    source = fields.Selection(
        [
            ("internal", "Internal Assessment"),
            ("driver", "Driver Feedback"),
            ("fleet_admin", "Fleet Admin Feedback"),
            ("finance", "Finance Review"),
            ("other", "Other"),
        ],
        string="Source",
        default="internal",
        required=True,
        tracking=True,
    )

    service_category = fields.Selection(
        [
            ("maintenance", "Maintenance"),
            ("repair", "Repair"),
            ("tire", "Tire Service"),
            ("battery", "Battery Service"),
            ("body_paint", "Body & Paint"),
            ("towing", "Towing"),
            ("inspection", "Inspection"),
            ("parts", "Parts Supply"),
            ("other", "Other"),
        ],
        string="Service Category",
        default="repair",
        required=True,
        tracking=True,
    )

    document_ref = fields.Char(
        string="Document Reference",
        tracking=True,
        help="Referensi dokumen sumber (mis. PO/Receipt/Bill/RO) jika ada. Disimpan sebagai teks agar aman lintas-modul.",
    )

    vehicle_ref = fields.Char(
        string="Vehicle Reference",
        tracking=True,
        help="Identitas kendaraan/unit (plat/asset code) sebagai teks agar tidak bergantung pada model kendaraan tertentu.",
    )

    odometer = fields.Float(
        string="Odometer",
        digits=(16, 2),
        tracking=True,
        help="Kilometer/odometer saat layanan dilakukan (opsional).",
    )

    amount_total = fields.Monetary(
        string="Amount",
        currency_field="currency_id",
        tracking=True,
        help="Nilai biaya layanan (opsional) untuk analisa value-for-money.",
    )

    lead_time_days = fields.Integer(
        string="Lead Time (Days)",
        tracking=True,
        help="Berapa hari dari permintaan sampai pengerjaan dimulai (opsional).",
    )

    completion_days = fields.Integer(
        string="Completion (Days)",
        tracking=True,
        help="Berapa hari dari mulai sampai selesai (opsional).",
    )

    is_warranty_claim = fields.Boolean(
        string="Warranty Claim",
        default=False,
        tracking=True,
        help="Centang jika layanan terkait klaim garansi.",
    )

    reviewer_id = fields.Many2one(
        "res.users",
        string="Reviewer",
        default=lambda self: self.env.user,
        required=True,
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # Rating Summary
    # -------------------------------------------------------------------------
    line_ids = fields.One2many(
        "fleetone.vendor.service.rating.line",
        "rating_id",
        string="Criteria",
        copy=True,
    )

    overall_score = fields.Float(
        string="Overall Score",
        digits=(16, 2),
        compute="_compute_overall_score",
        store=True,
        tracking=True,
        help="Skor total (weighted average) dari seluruh kriteria.",
    )

    score = fields.Integer(
        string="Score",
        default=0,
        tracking=True,
        help="Nilai rating yang diberikan untuk vendor pada event/pekerjaan tertentu.",
    )

    max_score = fields.Integer(
        string="Max Score",
        default=5,
        tracking=True,
        help="Batas maksimum score (mis. 5, 10, atau 100).",
    )

    score_pct = fields.Float(
        string="Score (%)",
        compute="_compute_score_pct",
        store=True,
        readonly=True,
        help="Persentase score terhadap max_score.",
    )

    notes = fields.Html(string="Notes / Evidence")

    # -------------------------------------------------------------------------
    # Workflow
    # -------------------------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        index=True,
    )

    rejection_reason = fields.Text(string="Rejection Reason")

    # Optional: sinkronkan ke model ringkas vendor rating (fleetone.vendor.rating)
    create_vendor_rating = fields.Boolean(
        string="Create Vendor Rating Record",
        default=True,
        tracking=True,
        help="Jika aktif, saat Approved kita bisa membuat record ringkas di fleetone.vendor.rating agar terbaca di profil vendor.",
    )

    vendor_rating_id = fields.Many2one(
        "fleetone.vendor.rating",
        string="Vendor Rating (Linked)",
        readonly=True,
        copy=False,
        help="Record ringkas yang dibuat saat Approved (opsional).",
    )

    reference = fields.Char(
        string="External Service Reference",
        index=True,
        tracking=True,
        help="Referensi dokumen/aktivitas yang menjadi dasar rating (mis. WO/SO/Invoice/Ticket).",
    )

    source_model = fields.Char(
        string="Source Model",
        index=True,
        tracking=True,
        help="Model sumber (mis. fleetone.work.order, sale.order, helpdesk.ticket).",
    )

    source_res_id = fields.Integer(
        string="Source Record ID",
        index=True,
        tracking=True,
        help="ID record sumber pada model di atas.",
    )

    vehicle_id = fields.Many2one(
        comodel_name="fleet.vehicle",
        string="Vehicle",
        ondelete="set null",
        index=True,
        tracking=True,
        help="Kendaraan terkait rating ini (jika rating berasal dari pekerjaan/servis kendaraan tertentu).",
    )
    _service_rating_name_company_unique = models.Constraint(
        "UNIQUE (name, company_id)",
        "Reference must be unique per company.",
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends("score", "max_score")
    def _compute_score_pct(self):
        for rec in self:
            if rec.max_score and rec.max_score > 0:
                rec.score_pct = (rec.score / rec.max_score) * 100.0
            else:
                rec.score_pct = 0.0
    
    @api.constrains("score", "max_score")
    def _check_score_range(self):
        for rec in self:
            if rec.max_score is not None and rec.max_score <= 0:
                raise ValidationError(_("Max Score must be greater than 0."))
            if rec.score is not None and rec.score < 0:
                raise ValidationError(_("Score cannot be negative."))
            if rec.max_score and rec.score and rec.score > rec.max_score:
                raise ValidationError(_("Score cannot be greater than Max Score."))

    @api.depends("line_ids.score", "line_ids.weight")
    def _compute_overall_score(self):
        for rec in self:
            total_weight = 0.0
            total_value = 0.0
            for line in rec.line_ids:
                w = float(line.weight or 0.0)
                s = float(line.score or 0.0)
                if w <= 0:
                    continue
                total_weight += w
                total_value += (s * w)
            rec.overall_score = (total_value / total_weight) if total_weight else 0.0

    # -------------------------------------------------------------------------
    # Defaults (criteria template)
    # -------------------------------------------------------------------------
    def _default_criteria_lines(self):
        """Template kriteria enterprise (bisa diubah sesuai kebijakan FleetOne)."""
        return [
            ("quality", _("Quality of Work"), 5.0),
            ("timeliness", _("Timeliness / On-time Delivery"), 4.0),
            ("communication", _("Communication"), 3.0),
            ("responsiveness", _("Responsiveness"), 3.0),
            ("cost_fairness", _("Cost Fairness / Value"), 4.0),
            ("documentation", _("Documentation / Transparency"), 2.0),
            ("warranty", _("Warranty Handling"), 2.0),
            ("safety", _("Safety & Compliance"), 2.0),
            ("cleanliness", _("Cleanliness / Care"), 1.0),
        ]

    def action_load_default_criteria(self):
        for rec in self:
            rec.line_ids = [(5, 0, 0)]
            lines = []
            for code, title, weight in rec._default_criteria_lines():
                lines.append((0, 0, {
                    "code": code,
                    "name": title,
                    "weight": weight,
                    "score": 0.0,
                }))
            rec.line_ids = lines

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("max_score")
    def _check_max_score(self):
        for rec in self:
            if rec.max_score <= 0:
                raise ValidationError(_("Max Score must be greater than 0."))

    @api.constrains("lead_time_days", "completion_days")
    def _check_days(self):
        for rec in self:
            if rec.lead_time_days and rec.lead_time_days < 0:
                raise ValidationError(_("Lead Time (Days) cannot be negative."))
            if rec.completion_days and rec.completion_days < 0:
                raise ValidationError(_("Completion (Days) cannot be negative."))

    @api.constrains("line_ids")
    def _check_line_scores(self):
        for rec in self:
            for line in rec.line_ids:
                if line.score < 0 or line.score > (rec.max_score or 5.0):
                    raise ValidationError(
                        _("Score for '%s' must be between 0 and %s.") % (line.name, rec.max_score or 5.0)
                    )
                if line.weight < 0:
                    raise ValidationError(_("Weight cannot be negative."))

    # -------------------------------------------------------------------------
    # CRUD / Sequence
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if not vals.get("name") or vals.get("name") == "New":
                vals["name"] = seq.next_by_code("fleetone.vendor.service.rating") or "New"
        records = super().create(vals_list)

        # Auto-load default criteria if user didn't provide any lines
        for rec in records:
            if not rec.line_ids:
                rec.action_load_default_criteria()

        return records

    # -------------------------------------------------------------------------
    # Workflow Actions
    # -------------------------------------------------------------------------
    def action_submit(self):
        for rec in self:
            if rec.state != "draft":
                continue
            rec.state = "submitted"

    def action_approve(self):
        for rec in self:
            if rec.state not in ("draft", "submitted"):
                continue
            rec.rejection_reason = False
            rec.state = "approved"

            # Optional: create a linked simple rating on vendor profile
            if rec.create_vendor_rating and not rec.vendor_rating_id:
                rec._create_linked_vendor_rating()

    def action_reject(self):
        for rec in self:
            if rec.state not in ("submitted",):
                continue
            if not rec.rejection_reason:
                raise ValidationError(_("Please provide Rejection Reason before rejecting."))
            rec.state = "rejected"

    # -------------------------------------------------------------------------
    # Link to fleetone.vendor.rating (ringkas)
    # -------------------------------------------------------------------------
    def _create_linked_vendor_rating(self):
        """Buat record ringkas di fleetone.vendor.rating agar terbaca di profil vendor."""
        self.ensure_one()
        if not self.vendor_id:
            return

        # Model ringkas sudah ada di vendor.py
        Rating = self.env["fleetone.vendor.rating"].sudo()

        # Batas skor: ringkas 0..5, overall sudah 0..5 by design
        vals = {
            "vendor_id": self.vendor_id.id,
            "date": self.date or fields.Date.context_today(self),
            "score": float(self.overall_score or 0.0),
            "reviewer_id": self.reviewer_id.id if self.reviewer_id else self.env.user.id,
            "notes": _("Service Rating: %s\nCategory: %s\nDocument: %s\nVehicle: %s") % (
                self.name or "",
                dict(self._fields["service_category"].selection).get(self.service_category, self.service_category),
                self.document_ref or "-",
                self.vehicle_ref or "-",
            ),
        }
        self.vendor_rating_id = Rating.create(vals).id


class FleetOneVendorServiceRatingLine(models.Model):
    _name = "fleetone.vendor.service.rating.line"
    _description = "FleetOne Vendor Service Rating Criteria Line"
    _order = "sequence, id"

    rating_id = fields.Many2one(
        "fleetone.vendor.service.rating",
        required=True,
        ondelete="cascade",
        index=True,
    )

    sequence = fields.Integer(default=10)
    code = fields.Char(
        string="Code",
        index=True,
        help="Kode teknis kriteria (mis. quality, timeliness).",
    )

    name = fields.Char(string="Criteria", required=True)

    weight = fields.Float(
        string="Weight",
        digits=(16, 4),
        default=1.0,
        help="Bobot pengaruh kriteria terhadap skor total.",
    )

    score = fields.Float(
        string="Score",
        digits=(16, 2),
        default=0.0,
        help="Skor kriteria (0..Max Score).",
    )

    comment = fields.Char(string="Comment")

    @api.constrains("weight")
    def _check_weight(self):
        for rec in self:
            if rec.weight < 0:
                raise ValidationError(_("Weight cannot be negative."))

