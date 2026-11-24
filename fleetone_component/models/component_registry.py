# -*- coding: utf-8 -*-
# Part of FleetOne. See LICENSE file for full copyright and licensing details.

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneComponentRegistry(models.Model):
    _name = "fleetone.component.registry"
    _description = "FleetOne Component Registry"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    # -------------------------------------------------------------------------
    # Core Identity
    # -------------------------------------------------------------------------
    active = fields.Boolean(
        default=True,
        tracking=True,
        help="Nonaktifkan registry jika sudah tidak digunakan, tanpa menghapus data historis.",
    )

    name = fields.Char(
        string="Registry No.",
        required=True,
        copy=False,
        default=lambda self: _("New"),
        index=True,
        tracking=True,
        help="Nomor registry unik (auto dari sequence).",
    )

    display_name_full = fields.Char(
        string='Full Component Reference',
        compute="_compute_display_name_full",
        store=True,
        index=True,
        help="Nama tampilan gabungan: [REG] Template / Serial / Vehicle.",
    )

    # -------------------------------------------------------------------------
    # Company / Ownership
    # -------------------------------------------------------------------------
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
        required=True,
        help="Company pemilik komponen ini.",
    )

    owner_partner_id = fields.Many2one(
        "res.partner",
        string="Owner / Vendor",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Opsional: pihak pemilik komponen atau vendor/manufacturer terkait klaim garansi.",
    )

    # -------------------------------------------------------------------------
    # Template / Classification
    # -------------------------------------------------------------------------
    template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        help="Template komponen yang menjadi standar untuk registry ini.",
    )

    category_id = fields.Many2one(
        "fleetone.component.category",
        string="Category",
        related="template_id.category_id",
        store=True,
        index=True,
        readonly=True,
        help="Kategori komponen mengikuti template.",
    )

    assembly_code_id = fields.Many2one(
        "fleetone.assembly.code",
        string="Assembly Code",
        related="template_id.assembly_code_id",
        store=True,
        index=True,
        readonly=True,
        help="Canonical Assembly follows the Component Template and is distinct from Component Category.",
    )

    brand_id = fields.Many2one(
        "fleetone.component.brand",
        string="Brand",
        related="template_id.brand_id",
        store=True,
        index=True,
        readonly=True,
        help="Brand mengikuti template (bisa kosong jika template tidak set).",
    )

    model_id = fields.Many2one(
        "fleetone.component.model",
        string="Model",
        related="template_id.model_id",
        store=True,
        index=True,
        readonly=True,
        help="Model mengikuti template (bisa kosong).",
    )

    product_id = fields.Many2one(
        "product.product",
        string="Reference Product",
        related="template_id.product_id",
        store=True,
        index=True,
        readonly=True,
        help="Product mengikuti template (untuk integrasi inventory/purchase/cost di modul lain).",
    )

    # -------------------------------------------------------------------------
    # Serial / Identification
    # -------------------------------------------------------------------------
    serial_no = fields.Char(
        string="Serial Number",
        index=True,
        tracking=True,
        help="Serial number unit komponen. Wajib jika template mengharuskan serial.",
    )

    manufacturer_part_no = fields.Char(
        string="Manufacturer Part No.",
        index=True,
        tracking=True,
        help="Nomor part pabrikan (opsional, bisa diwarisi dari template bila perlu).",
    )

    internal_part_no = fields.Char(
        string="Internal Part No.",
        index=True,
        tracking=True,
        help="Nomor part internal (opsional).",
    )

    barcode = fields.Char(
        string="Barcode/QR",
        index=True,
        tracking=False,
        help="Kode barcode/QR untuk scanning (opsional).",
    )

    # -------------------------------------------------------------------------
    # Lifecycle / Installation
    # -------------------------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("in_stock", "In Stock"),
            ("installed", "Installed"),
            ("removed", "Removed"),
            ("scrapped", "Scrapped"),
        ],
        string="Status",
        default="draft",
        required=True,
        index=True,
        tracking=True,
        help="Status lifecycle komponen: draft → in_stock → installed → removed/scrapped.",
    )

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Installed On Vehicle",
        index=True,
        tracking=True,
        ondelete="set null",
        help="Kendaraan tempat komponen terpasang saat ini (jika status installed).",
    )

    install_date = fields.Date(
        string="Install Date",
        tracking=True,
        help="Tanggal pemasangan komponen ke kendaraan.",
    )

    remove_date = fields.Date(
        string="Remove Date",
        tracking=True,
        help="Tanggal pelepasan komponen dari kendaraan.",
    )

    install_note = fields.Text(
        string="Install Note",
        help="Catatan pemasangan (opsional).",
    )

    remove_note = fields.Text(
        string="Remove Note",
        help="Catatan pelepasan (opsional).",
    )

    # -------------------------------------------------------------------------
    # Meter Readings (km & hours)
    # - km bisa diisi manual, atau dipandu wizard install/replace.
    # - current km diambil dari odometer kendaraan (fleet.vehicle.odometer) jika installed.
    # -------------------------------------------------------------------------
    install_odometer_km = fields.Float(
        string="Install Odometer (km)",
        tracking=True,
        help="Odometer (km) saat komponen dipasang.",
    )

    remove_odometer_km = fields.Float(
        string="Remove Odometer (km)",
        tracking=True,
        help="Odometer (km) saat komponen dilepas.",
    )

    install_hours = fields.Float(
        string="Install Hour Meter",
        tracking=True,
        help="Hour meter saat komponen dipasang (opsional).",
    )

    remove_hours = fields.Float(
        string="Remove Hour Meter",
        tracking=True,
        help="Hour meter saat komponen dilepas (opsional).",
    )

    current_vehicle_odometer_km = fields.Float(
        string="Current Vehicle Odometer (km)",
        compute="_compute_current_vehicle_odometer_km",
        help="Odometer kendaraan terkini (diambil dari fleet.vehicle.odometer) saat komponen installed.",
    )

    usage_km = fields.Float(
        string="Usage (km)",
        compute="_compute_usage",
        store=True,
        help="Pemakaian km komponen sejak install sampai sekarang (atau sampai remove).",
    )

    usage_hours = fields.Float(
        string="Usage (hours)",
        compute="_compute_usage",
        store=True,
        help="Pemakaian jam komponen sejak install sampai sekarang (atau sampai remove).",
    )

    # -------------------------------------------------------------------------
    # Warranty (defaults can follow template; stored on registry for lifecycle accuracy)
    # -------------------------------------------------------------------------
    warranty_policy_id = fields.Many2one(
        "fleetone.component.warranty",
        string="Warranty Policy",
        tracking=True,
        ondelete="set null",
        help="Policy garansi (opsional). Jika kosong, gunakan angka default di bawah.",
    )

    warranty_start_date = fields.Date(
        string="Warranty Start",
        tracking=True,
        help="Tanggal mulai garansi. Umumnya sama dengan install_date atau purchase date.",
    )

    warranty_end_date = fields.Date(
        string="Warranty End",
        compute="_compute_warranty_end_date",
        store=True,
        help="Tanggal akhir garansi (berdasarkan warranty_start_date + warranty_months).",
    )

    warranty_months = fields.Integer(
        string="Warranty Months",
        default=0,
        tracking=True,
        help="Masa garansi (bulan). Jika 0, bisa mengikuti template/policy atau dianggap tidak ditentukan.",
    )

    warranty_limit_km = fields.Integer(
        string="Warranty Limit (km)",
        default=0,
        tracking=True,
        help="Batas km garansi. 0 berarti tidak ditentukan.",
    )

    warranty_limit_hours = fields.Integer(
        string="Warranty Limit (hours)",
        default=0,
        tracking=True,
        help="Batas jam garansi. 0 berarti tidak ditentukan.",
    )

    warranty_status = fields.Selection(
        [
            ("unknown", "Unknown"),
            ("in_warranty", "In Warranty"),
            ("expired", "Expired"),
        ],
        string="Warranty Status",
        compute="_compute_warranty_status",
        store=True,
        index=True,
        help="Status garansi berdasarkan tanggal dan batas meter (jika diisi).",
    )

    warranty_expiry_reason = fields.Char(
        string="Warranty Expiry Reason",
        compute="_compute_warranty_status",
        store=True,
        help="Alasan expired (date/km/hours) untuk audit & troubleshooting klaim.",
    )

    # -------------------------------------------------------------------------
    # Links / Audit
    # -------------------------------------------------------------------------
    event_ids = fields.One2many(
        "fleetone.component.event",
        "registry_id",
        string="Events",
        help="Lifecycle events terkait komponen ini (install/replace/overhaul/failure/recall).",
    )

    event_count = fields.Integer(
        string="Event Count",
        compute="_compute_event_count",
        help="Jumlah event lifecycle untuk registry ini.",
    )

    attachment_ids = fields.One2many(
        "fleetone.component.attachment",
        "registry_id",
        string="Attachments",
        help="Dokumen/foto terkait komponen ini.",
    )

    attachment_count = fields.Integer(
        string='Linked Document Attachments',
        compute="_compute_attachment_count",
        help="Jumlah lampiran untuk registry ini.",
    )

    # -------------------------------------------------------------------------
    # SQL Constraints
    # -------------------------------------------------------------------------
    _fleetone_component_registry_name_company_uniq = models.Constraint(
        'UNIQUE (company_id, name)',
        'Registry No. harus unik per Company.',
    )
    _fleetone_component_registry_serial_company_uniq = models.Constraint(
        'UNIQUE (company_id, serial_no)',
        'Serial Number harus unik per Company.',
    )

    # -------------------------------------------------------------------------
    # Compute Methods
    # -------------------------------------------------------------------------
    @api.depends("name", "template_id.name", "serial_no", "vehicle_id.name")
    def _compute_display_name_full(self):
        for rec in self:
            parts = []
            if rec.name and rec.name != _("New"):
                parts.append(f"[{rec.name}]")
            if rec.template_id and rec.template_id.name:
                parts.append(rec.template_id.name)
            if rec.serial_no:
                parts.append(f"SN:{rec.serial_no}")
            if rec.vehicle_id:
                parts.append(f"@ {rec.vehicle_id.name}")
            rec.display_name_full = " / ".join([p for p in parts if p]).strip() or (rec.name or "")

    def _compute_event_count(self):
        Event = self.env["fleetone.component.event"]
        for rec in self:
            rec.event_count = Event.search_count([("registry_id", "=", rec.id)])

    def _compute_attachment_count(self):
        Attachment = self.env["fleetone.component.attachment"]
        for rec in self:
            rec.attachment_count = Attachment.search_count([("registry_id", "=", rec.id)])

    def _compute_current_vehicle_odometer_km(self):
        """
        Ambil odometer terbaru dari modul Fleet Odoo (fleet.vehicle.odometer),
        agar registry bisa menghitung usage_km saat komponen masih installed.
        """
        Odometer = self.env["fleet.vehicle.odometer"]
        for rec in self:
            if rec.state == "installed" and rec.vehicle_id:
                odo = Odometer.search(
                    [("vehicle_id", "=", rec.vehicle_id.id)],
                    order="date desc, id desc",
                    limit=1,
                )
                rec.current_vehicle_odometer_km = odo.value if odo else 0.0
            else:
                rec.current_vehicle_odometer_km = 0.0

    @api.depends(
        "state",
        "install_odometer_km",
        "remove_odometer_km",
        "install_hours",
        "remove_hours",
        "current_vehicle_odometer_km",
    )
    def _compute_usage(self):
        """
        - Jika installed: usage_km = current_vehicle_odometer_km - install_odometer_km
        - Jika removed/scrapped: usage_km = remove_odometer_km - install_odometer_km
        Untuk hours: gunakan remove_hours/install_hours (hours current belum diambil otomatis agar tidak
        membuat hard-depend ke modul meter lain).
        """
        for rec in self:
            usage_km = 0.0
            if rec.install_odometer_km:
                if rec.state == "installed":
                    usage_km = (rec.current_vehicle_odometer_km or 0.0) - (rec.install_odometer_km or 0.0)
                elif rec.state in ("removed", "scrapped"):
                    usage_km = (rec.remove_odometer_km or 0.0) - (rec.install_odometer_km or 0.0)
            rec.usage_km = max(0.0, usage_km)

            usage_hours = 0.0
            if rec.install_hours:
                if rec.state in ("removed", "scrapped"):
                    usage_hours = (rec.remove_hours or 0.0) - (rec.install_hours or 0.0)
                else:
                    # tanpa hard-depend ke meter module, kita tidak hitung current hours otomatis
                    usage_hours = 0.0
            rec.usage_hours = max(0.0, usage_hours)

    @api.depends("warranty_start_date", "warranty_months")
    def _compute_warranty_end_date(self):
        for rec in self:
            if rec.warranty_start_date and rec.warranty_months and rec.warranty_months > 0:
                rec.warranty_end_date = rec.warranty_start_date + relativedelta(months=rec.warranty_months)
            else:
                rec.warranty_end_date = False

    @api.depends(
        "warranty_start_date",
        "warranty_end_date",
        "warranty_limit_km",
        "warranty_limit_hours",
        "install_odometer_km",
        "install_hours",
        "usage_km",
        "usage_hours",
    )
    def _compute_warranty_status(self):
        """
        Status expired jika:
        - Melewati warranty_end_date (jika ada), atau
        - Melewati batas km (install_odometer + limit_km), atau
        - Melewati batas hours (install_hours + limit_hours)
        Jika tidak ada semua parameter, status unknown.
        """
        today = fields.Date.context_today(self)
        for rec in self:
            reasons = []
            has_any_rule = bool(rec.warranty_end_date or rec.warranty_limit_km or rec.warranty_limit_hours)

            if not has_any_rule:
                rec.warranty_status = "unknown"
                rec.warranty_expiry_reason = False
                continue

            # Date-based rule
            if rec.warranty_end_date and today > rec.warranty_end_date:
                reasons.append("date")

            # KM-based rule
            if rec.warranty_limit_km and rec.warranty_limit_km > 0:
                # need install_odometer_km to make it meaningful
                if rec.install_odometer_km and rec.usage_km >= rec.warranty_limit_km:
                    reasons.append("km")

            # Hours-based rule
            if rec.warranty_limit_hours and rec.warranty_limit_hours > 0:
                if rec.install_hours and rec.usage_hours >= rec.warranty_limit_hours:
                    reasons.append("hours")

            if reasons:
                rec.warranty_status = "expired"
                rec.warranty_expiry_reason = ",".join(reasons)
            else:
                rec.warranty_status = "in_warranty"
                rec.warranty_expiry_reason = False

    def fleetone_evaluate_warranty_at(self, as_of=None, odometer=None, hours=None):
        """Evaluate physical-component warranty against repair-time evidence.

        ``warranty_limit_km`` and ``warranty_limit_hours`` are usage limits from
        the installation baselines. Missing required evidence returns ``review``
        instead of making a false in-warranty claim.
        """
        self.ensure_one()
        as_of = fields.Date.to_date(as_of) if as_of else fields.Date.context_today(self)

        def _number(value):
            if value is None or value is False or value == "":
                return None
            return float(value)

        current_odometer = _number(odometer)
        current_hours = _number(hours)
        configured = bool(self.warranty_end_date or self.warranty_limit_km or self.warranty_limit_hours)
        if not configured:
            return {
                "state": "unknown",
                "message": _("No component warranty limits are configured."),
                "reasons": ["not_configured"],
                "reference": self.warranty_policy_id.display_name if self.warranty_policy_id else "",
            }

        expired = []
        review = []
        if self.warranty_start_date and as_of < self.warranty_start_date:
            expired.append(_("coverage starts on %s") % self.warranty_start_date)
        if self.warranty_end_date and as_of > self.warranty_end_date:
            expired.append(_("date limit %s passed") % self.warranty_end_date)

        if self.warranty_limit_km and self.warranty_limit_km > 0:
            install_odo = _number(self.install_odometer_km)
            if install_odo is None or current_odometer is None:
                review.append(_("odometer evidence is incomplete"))
            elif current_odometer < install_odo:
                review.append(_("odometer is below the installation baseline"))
            elif (current_odometer - install_odo) >= self.warranty_limit_km:
                expired.append(_("distance limit %s km reached") % self.warranty_limit_km)

        if self.warranty_limit_hours and self.warranty_limit_hours > 0:
            install_hours = _number(self.install_hours)
            if install_hours is None or current_hours is None:
                review.append(_("hour-meter evidence is incomplete"))
            elif current_hours < install_hours:
                review.append(_("hour meter is below the installation baseline"))
            elif (current_hours - install_hours) >= self.warranty_limit_hours:
                expired.append(_("hour limit %s reached") % self.warranty_limit_hours)

        if expired:
            state = "expired"
            detail = expired
        elif review:
            state = "review"
            detail = review
        else:
            state = "in_warranty"
            detail = [_('coverage limits are satisfied')]
        return {
            "state": state,
            "message": _("Component warranty: %s") % "; ".join(detail),
            "reasons": detail,
            "reference": self.warranty_policy_id.display_name if self.warranty_policy_id else "",
            "as_of": as_of,
            "odometer": current_odometer,
            "hours": current_hours,
        }

    # -------------------------------------------------------------------------
    # Display Helpers
    # -------------------------------------------------------------------------
    def name_get(self):
        return [(rec.id, rec.display_name_full or rec.name or "") for rec in self]

    # -------------------------------------------------------------------------
    # Constraints / Validations
    # -------------------------------------------------------------------------
    @api.constrains("template_id", "company_id")
    def _check_template_company(self):
        for rec in self:
            if rec.template_id and rec.template_id.company_id and rec.template_id.company_id != rec.company_id:
                raise ValidationError(_("Component Template must belong to the same Company as the Registry."))

    @api.constrains("template_id", "serial_no")
    def _check_serial_required(self):
        for rec in self:
            if rec.template_id and rec.template_id.serial_required and not rec.serial_no:
                raise ValidationError(_("Serial Number wajib diisi karena template mengharuskan serial."))

    @api.constrains("install_date", "remove_date")
    def _check_install_remove_dates(self):
        for rec in self:
            if rec.install_date and rec.remove_date and rec.remove_date < rec.install_date:
                raise ValidationError(_("Remove Date tidak boleh lebih kecil dari Install Date."))

    @api.constrains("install_odometer_km", "remove_odometer_km")
    def _check_odometer_values(self):
        for rec in self:
            if rec.install_odometer_km and rec.install_odometer_km < 0:
                raise ValidationError(_("Install Odometer (km) tidak boleh negatif."))
            if rec.remove_odometer_km and rec.remove_odometer_km < 0:
                raise ValidationError(_("Remove Odometer (km) tidak boleh negatif."))
            if rec.install_odometer_km and rec.remove_odometer_km:
                if rec.remove_odometer_km < rec.install_odometer_km:
                    raise ValidationError(_("Remove Odometer (km) tidak boleh lebih kecil dari Install Odometer (km)."))

    @api.constrains("install_hours", "remove_hours")
    def _check_hours_values(self):
        for rec in self:
            if rec.install_hours and rec.install_hours < 0:
                raise ValidationError(_("Install Hour Meter tidak boleh negatif."))
            if rec.remove_hours and rec.remove_hours < 0:
                raise ValidationError(_("Remove Hour Meter tidak boleh negatif."))
            if rec.install_hours and rec.remove_hours:
                if rec.remove_hours < rec.install_hours:
                    raise ValidationError(_("Remove Hour Meter tidak boleh lebih kecil dari Install Hour Meter."))

    @api.constrains("warranty_months", "warranty_limit_km", "warranty_limit_hours")
    def _check_warranty_values(self):
        for rec in self:
            if rec.warranty_months and rec.warranty_months < 0:
                raise ValidationError(_("Warranty Months tidak boleh negatif."))
            if rec.warranty_limit_km and rec.warranty_limit_km < 0:
                raise ValidationError(_("Warranty Limit (km) tidak boleh negatif."))
            if rec.warranty_limit_hours and rec.warranty_limit_hours < 0:
                raise ValidationError(_("Warranty Limit (hours) tidak boleh negatif."))

    # -------------------------------------------------------------------------
    # Onchange
    # -------------------------------------------------------------------------
    @api.onchange("template_id")
    def _onchange_template_id(self):
        """
        Saat memilih template, isi default warranty dari template agar konsisten.
        """
        for rec in self:
            if not rec.template_id:
                continue

            # Default warranty values (copy from template)
            rec.warranty_policy_id = rec.template_id.warranty_policy_id
            rec.warranty_months = rec.template_id.warranty_months or 0
            rec.warranty_limit_km = rec.template_id.warranty_km or 0
            rec.warranty_limit_hours = rec.template_id.warranty_hours or 0

            # Default part numbers (optional)
            rec.manufacturer_part_no = rec.template_id.manufacturer_part_no or rec.manufacturer_part_no
            rec.internal_part_no = rec.template_id.internal_part_no or rec.internal_part_no

    # -------------------------------------------------------------------------
    # CRUD Overrides
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("name") in (False, None, _("New"), "New"):
                company = self.env["res.company"].browse(vals.get("company_id") or self.env.company.id)
                number = seq.with_company(company).next_by_code("fleetone.component.registry")
                if not number or number in (_("New"), "New"):
                    raise ValidationError(_("Sequence fleetone.component.registry is missing, inactive or returned a placeholder. No record was created with a fallback New."))
                vals["name"] = number

            # Normalize strings
            for k in ("serial_no", "manufacturer_part_no", "internal_part_no", "barcode"):
                if vals.get(k):
                    vals[k] = vals[k].strip()

            # If warranty_start_date is not provided but install_date is provided, default it.
            if not vals.get("warranty_start_date") and vals.get("install_date"):
                vals["warranty_start_date"] = vals["install_date"]

            # If state not set, default to draft; if vehicle is set, state should be installed
            if vals.get("vehicle_id") and vals.get("state") in (False, None):
                vals["state"] = "installed"

        return super().create(vals_list)

    def write(self, vals):
        for k in ("serial_no", "manufacturer_part_no", "internal_part_no", "barcode"):
            if vals.get(k):
                vals[k] = vals[k].strip()

        # Keep warranty_start_date aligned if user sets install_date and warranty_start_date not set
        if "install_date" in vals and "warranty_start_date" not in vals:
            for rec in self:
                if not rec.warranty_start_date and vals.get("install_date"):
                    # apply per record (avoid forcing for those already having warranty_start_date)
                    super(FleetOneComponentRegistry, rec).write({"warranty_start_date": vals.get("install_date")})

        return super().write(vals)

    # -------------------------------------------------------------------------
    # Actions (Smart Buttons)
    # -------------------------------------------------------------------------
    def action_view_events(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Events"),
            "res_model": "fleetone.component.event",
            "view_mode": "list,form",
            "domain": [("registry_id", "=", self.id)],
            "context": {"default_registry_id": self.id, "default_template_id": self.template_id.id},
            "target": "current",
        }

    def action_view_attachments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Attachments"),
            "res_model": "fleetone.component.attachment",
            "view_mode": "list,form",
            "domain": [("registry_id", "=", self.id)],
            "context": {"default_registry_id": self.id, "default_template_id": self.template_id.id},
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

    # -------------------------------------------------------------------------
    # Basic State Helpers (optional; wizard install/replace biasanya dipakai)
    # -------------------------------------------------------------------------
    def action_set_in_stock(self):
        """
        Set registry menjadi in_stock (komponen tersedia).
        """
        for rec in self:
            rec.write(
                {
                    "state": "in_stock",
                    "vehicle_id": False,
                    "install_date": False,
                    "remove_date": False,
                    "install_note": False,
                    "remove_note": False,
                }
            )

    def action_mark_scrapped(self):
        """
        Set registry sebagai scrapped.
        """
        for rec in self:
            rec.write({"state": "scrapped", "vehicle_id": False})




