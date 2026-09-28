
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneVendorZipCoverage(models.Model):
    _name = "fleetone.vendor.zip.coverage"
    _description = "FleetOne Vendor ZIP Coverage"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "priority desc, zip_from, zip_to, zip"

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
        index=True,
        ondelete="cascade",
        tracking=True,
    )

    vendor_partner_id = fields.Many2one(
        "res.partner",
        string="Vendor Partner",
        related="vendor_id.partner_id",
        store=True,
        readonly=True,
        help="Partner utama vendor (read-only).",
    )

    # -------------------------------------------------------------------------
    # Coverage Type (single ZIP, range ZIP, radius)
    # -------------------------------------------------------------------------
    coverage_type = fields.Selection(
        [
            ("zip_single", "Single ZIP"),
            ("zip_range", "ZIP Range"),
            ("radius", "Radius Coverage"),
        ],
        string="Coverage Type",
        default="zip_single",
        required=True,
        tracking=True,
        index=True,
    )

    # Single ZIP
    zip = fields.Char(
        string="ZIP / Postal",
        index=True,
        tracking=True,
        help="ZIP/Postal code tunggal.",
    )

    # Range ZIP
    zip_from = fields.Char(
        string="ZIP From",
        index=True,
        tracking=True,
        help="Batas bawah ZIP (range).",
    )
    zip_to = fields.Char(
        string="ZIP To",
        index=True,
        tracking=True,
        help="Batas atas ZIP (range).",
    )

    # Radius Coverage (center point as ZIP/city + radius km)
    center_zip = fields.Char(
        string="Center ZIP",
        index=True,
        tracking=True,
        help="ZIP pusat untuk radius coverage (opsional).",
    )
    radius_km = fields.Float(
        string="Radius (KM)",
        digits=(16, 2),
        tracking=True,
        help="Radius jangkauan layanan dalam KM (opsional).",
    )

    # -------------------------------------------------------------------------
    # Geo / Location Info (for reporting & filtering)
    # -------------------------------------------------------------------------
    city = fields.Char(string="City", tracking=True)
    state_id = fields.Many2one("res.country.state", string="State", tracking=True)
    country_id = fields.Many2one("res.country", string="Country", tracking=True)

    # Optional geo-coordinates (enterprise - if you later integrate geocoding)
    latitude = fields.Float(string="Latitude", digits=(16, 7), tracking=False)
    longitude = fields.Float(string="Longitude", digits=(16, 7), tracking=False)

    # -------------------------------------------------------------------------
    # Business metadata
    # -------------------------------------------------------------------------
    priority = fields.Integer(
        string="Priority",
        default=10,
        tracking=True,
        help="Prioritas coverage. Lebih tinggi akan diprioritaskan saat pencarian vendor by ZIP.",
    )

    service_notes = fields.Text(
        string="Service Notes",
        tracking=True,
        help="Catatan layanan untuk area ini: jam operasional, batasan layanan, dll.",
    )

    # Quick classification
    service_level = fields.Selection(
        [
            ("standard", "Standard"),
            ("express", "Express"),
            ("premium", "Premium"),
        ],
        string="Service Level",
        default="standard",
        tracking=True,
        help="Level layanan yang disediakan pada coverage ini.",
    )

    # Availability / exceptions
    available_weekdays = fields.Selection(
        [
            ("mon_fri", "Mon–Fri"),
            ("mon_sat", "Mon–Sat"),
            ("daily", "Daily"),
            ("custom", "Custom"),
        ],
        string="Availability",
        default="mon_fri",
        tracking=True,
    )

    available_time_start = fields.Float(
        string="Time Start",
        digits=(16, 2),
        tracking=True,
        help="Jam mulai layanan (format float, mis. 8.5 = 08:30).",
    )
    available_time_end = fields.Float(
        string="Time End",
        digits=(16, 2),
        tracking=True,
        help="Jam akhir layanan (format float).",
    )

    custom_availability_note = fields.Char(
        string="Custom Availability Note",
        tracking=True,
        help="Catatan jika availability=Custom.",
    )

    # -------------------------------------------------------------------------
    # Display helpers
    # -------------------------------------------------------------------------
    name = fields.Char(
        string="Coverage Name",
        compute="_compute_name",
        store=True,
        index=True,
    )

    normalized_zip = fields.Char(
        string="Normalized ZIP",
        compute="_compute_normalized_zip",
        store=True,
        index=True,
        help="ZIP disanitasi untuk pencarian (hapus spasi/dash).",
    )

    normalized_zip_from = fields.Char(
        string="Normalized ZIP From",
        compute="_compute_normalized_zip",
        store=True,
        index=True,
    )

    normalized_zip_to = fields.Char(
        string="Normalized ZIP To",
        compute="_compute_normalized_zip",
        store=True,
        index=True,
    )

    # -------------------------------------------------------------------------
    # SQL constraints (light)
    # -------------------------------------------------------------------------
    _zip_priority_nonnegative = models.Constraint(
        "CHECK (priority >= 0)",
        "Priority must be >= 0.",
    )
    _zip_radius_nonnegative = models.Constraint(
        "CHECK (radius_km >= 0)",
        "Radius must be >= 0.",
    )

    # -------------------------------------------------------------------------
    # Compute
    # -------------------------------------------------------------------------
    @api.depends(
        "coverage_type",
        "zip",
        "zip_from",
        "zip_to",
        "center_zip",
        "radius_km",
        "city",
        "state_id",
        "country_id",
        "vendor_id",
    )
    def _compute_name(self):
        for rec in self:
            vendor_name = rec.vendor_id.display_name or rec.vendor_id.name or ""
            loc = ", ".join([p for p in [rec.city, rec.state_id.name if rec.state_id else "", rec.country_id.name if rec.country_id else ""] if p])

            if rec.coverage_type == "zip_single":
                base = rec.zip or ""
                rec.name = f"{vendor_name} - ZIP {base}" + (f" ({loc})" if loc else "")
            elif rec.coverage_type == "zip_range":
                base = f"{rec.zip_from or ''} - {rec.zip_to or ''}".strip()
                rec.name = f"{vendor_name} - ZIP Range {base}" + (f" ({loc})" if loc else "")
            else:
                base = f"{rec.center_zip or ''} / {rec.radius_km or 0.0:.0f} KM".strip()
                rec.name = f"{vendor_name} - Radius {base}" + (f" ({loc})" if loc else "")

    @api.depends("zip", "zip_from", "zip_to")
    def _compute_normalized_zip(self):
        for rec in self:
            def norm(z):
                z = (z or "").strip()
                z = z.replace(" ", "").replace("-", "")
                return z or False

            rec.normalized_zip = norm(rec.zip)
            rec.normalized_zip_from = norm(rec.zip_from)
            rec.normalized_zip_to = norm(rec.zip_to)

    # -------------------------------------------------------------------------
    # Constraints / validation
    # -------------------------------------------------------------------------
    @api.constrains("coverage_type", "zip", "zip_from", "zip_to", "center_zip", "radius_km")
    def _check_coverage_fields(self):
        for rec in self:
            if rec.coverage_type == "zip_single":
                if not rec.zip:
                    raise ValidationError(_("For Single ZIP, ZIP / Postal is required."))
                if rec.zip_from or rec.zip_to:
                    raise ValidationError(_("For Single ZIP, ZIP From/To must be empty."))
                if rec.center_zip or rec.radius_km:
                    raise ValidationError(_("For Single ZIP, Center ZIP/Radius must be empty."))
            elif rec.coverage_type == "zip_range":
                if not rec.zip_from or not rec.zip_to:
                    raise ValidationError(_("For ZIP Range, ZIP From and ZIP To are required."))
                # Simple lexical compare; works best if ZIPs are standardized/padded
                if rec.zip_from > rec.zip_to:
                    raise ValidationError(_("ZIP From must be <= ZIP To."))
                if rec.zip:
                    raise ValidationError(_("For ZIP Range, ZIP field must be empty."))
                if rec.center_zip or rec.radius_km:
                    raise ValidationError(_("For ZIP Range, Center ZIP/Radius must be empty."))
            else:  # radius
                if not rec.center_zip:
                    raise ValidationError(_("For Radius Coverage, Center ZIP is required."))
                if rec.radius_km is None or rec.radius_km <= 0:
                    raise ValidationError(_("For Radius Coverage, Radius (KM) must be > 0."))
                if rec.zip or rec.zip_from or rec.zip_to:
                    raise ValidationError(_("For Radius Coverage, ZIP and ZIP From/To must be empty."))

    @api.constrains("available_time_start", "available_time_end")
    def _check_available_time(self):
        for rec in self:
            if rec.available_time_start and (rec.available_time_start < 0 or rec.available_time_start > 24):
                raise ValidationError(_("Time Start must be between 0 and 24."))
            if rec.available_time_end and (rec.available_time_end < 0 or rec.available_time_end > 24):
                raise ValidationError(_("Time End must be between 0 and 24."))
            if rec.available_time_start and rec.available_time_end and rec.available_time_end < rec.available_time_start:
                raise ValidationError(_("Time End must be greater than or equal to Time Start."))

    @api.constrains("available_weekdays", "custom_availability_note")
    def _check_custom_availability_note(self):
        for rec in self:
            if rec.available_weekdays == "custom" and not rec.custom_availability_note:
                raise ValidationError(_("Custom Availability Note is required when Availability is Custom."))

    # -------------------------------------------------------------------------
    # Search helper: check if ZIP matches this coverage
    # -------------------------------------------------------------------------
    def match_zip(self, zip_code):
        """
        Helper untuk dipakai oleh vendor.find_vendors_by_zip().
        - ZIP single: exact/contains match (normalized)
        - ZIP range: zip_from <= zip_code <= zip_to (lexical; best when padded)
        - Radius: (optional) requires geo logic later (currently center_zip match + radius_km presence)
        """
        self.ensure_one()
        z = (zip_code or "").strip().replace(" ", "").replace("-", "")
        if not z:
            return False

        if self.coverage_type == "zip_single":
            return bool(self.normalized_zip and (self.normalized_zip == z or z in self.normalized_zip or self.normalized_zip in z))

        if self.coverage_type == "zip_range":
            if not self.normalized_zip_from or not self.normalized_zip_to:
                return False
            return self.normalized_zip_from <= z <= self.normalized_zip_to

        # radius: placeholder - enterprise extension can compute distance using lat/lon
        # For now, minimal match: center_zip equals
        center = (self.center_zip or "").strip().replace(" ", "").replace("-", "")
        return bool(center and center == z)

