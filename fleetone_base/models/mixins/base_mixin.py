
# -*- coding: utf-8 -*-
# File: models/mixins/base_mixin.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Berisi mixin dasar FleetOne yang dipakai lintas domain:
# - FleetOneMasterCodeMixin   : Pola Master Tables (Code/Name/Active/Company).
# - FleetOneCompanyMixin      : company_id & helper multi company.
# - FleetOneDateRangeMixin    : Periode berlaku (date_start / date_end).
# - FleetOnePDFDocumentMixin  : Helper generik untuk lampiran PDF.
#
# Mixin ini adalah fondasi semua master table & reference table FleetOne
# (department, location, cost code, tax code, terms code, PM group, dsb.)
# sehingga perilaku master code konsisten di seluruh 40 addon.

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


def normalize_master_code(value):
    """Return the canonical FleetOne code used by all master tables."""
    return (value or "").strip().upper()


class FleetOneCompanyMixin(models.AbstractModel):
    """
    Mixin sederhana untuk menambahkan company_id pada model-model FleetOne.

    Semua master & transaksi FleetOne secara default bersifat company-dependent,
    tapi beberapa master global boleh mengosongkan company_id (shared).

    Dipakai oleh:
    - Seluruh master code (department, location, cost, tax, terms, dll).
    - Master operasional (vehicle class, unit status, tire definition, dsb).
    - Model lain yang butuh pemisahan data berdasarkan perusahaan.
    """

    _name = "fleetone.company.mixin"
    _description = "FleetOne Company Mixin"
    _abstract = True

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        help=(
            "Perusahaan pemilik data ini. Secara default diisi dengan "
            "perusahaan aktif di environment. "
            "Beberapa tabel referensi boleh dikosongkan untuk dipakai global."
        ),
    )

    @api.model
    def _fleetone_default_company(self):
        """Hook jika di kemudian hari butuh logika default company yang lebih kompleks."""
        return self.env.company


class FleetOneMasterCodeMixin(models.AbstractModel):
    """
    Mixin untuk seluruh *Master Tables* ala FleetWise yang mempunyai:

    - code        : Kode unik (short key).
    - name        : Nama / deskripsi singkat.
    - active      : Penanda aktif / non-aktif.
    - sequence    : Urutan tampilan default.
    - description : Deskripsi panjang opsional.
    - company_id  : (via FleetOneCompanyMixin) bila master company-dependent.

    Di FleetWise, master tables seperti Department, Location, Cost Code, Tax
    Code, Terms Code, Class Code, PM Group, dsb. di-setup sekali, lalu dipakai
    di banyak form (Unit Master, Repair Orders, Inventory, Fluid Tickets, dll).

    Selain field di atas, mixin ini juga menyediakan:
    - name_get   : Format tampilan "[CODE] Name".
    - name_search: Pencarian berdasarkan code & name.
    - action_merge_master_code: Fitur pengganti 'Delete Master Code' di
      FleetWise → ganti referensi ke record lain lalu hapus record lama.
    """

    _name = "fleetone.master.code.mixin"
    _description = "FleetOne Master Code Mixin"
    _inherit = ["fleetone.company.mixin"]
    _abstract = True

    code = fields.Char(
        string="Code",
        required=True,
        index=True,
        help=(
            "Kode unik master. Biasanya pendek (maks ~10–12 karakter) dan "
            "dipakai sebagai key utama di laporan & pencarian, "
            "mirip Code pada Master Tables FleetWise."
        ),
    )
    name = fields.Char(
        string="Name",
        required=True,
        help="Nama / deskripsi singkat master record.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help=(
            "Non-aktifkan (tanpa menghapus) jika kode ini tidak boleh dipakai "
            "pada transaksi baru, tetapi masih diperlukan untuk histori."
        ),
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Urutan tampilan di list & many2one. Angka lebih kecil tampil lebih awal.",
    )
    description = fields.Text(
        string="Description",
        help="Deskripsi tambahan atau catatan internal terkait kode ini.",
    )

    _code_company_unique = models.Constraint(
        "UNIQUE (code, company_id)",
        "Code must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        clean_vals = []
        for vals in vals_list:
            vals = dict(vals)
            if "code" in vals:
                vals["code"] = normalize_master_code(vals.get("code"))
            clean_vals.append(vals)
        return super().create(clean_vals)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = normalize_master_code(vals.get("code"))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_unique_business_scope(self):
        """Backstop global/shared codes, which SQL UNIQUE treats specially for NULL."""
        for rec in self:
            if not rec.code:
                raise ValidationError(_("Code is required."))
            domain = [
                ("id", "!=", rec.id),
                ("code", "=", rec.code),
                ("company_id", "=", rec.company_id.id if rec.company_id else False),
            ]
            if self.with_context(active_test=False).search_count(domain):
                raise ValidationError(_("Code must be unique per company."))

    # -------------------------------------------------------------------------
    # DISPLAY HELPERS
    # -------------------------------------------------------------------------
    def _fleetone_display_name_fields(self):
        """
        Hook kecil jika ada master yang butuh format khusus.
        Default: [code] name
        """
        return ["code", "name"]

    @api.depends("code", "name")
    def _compute_display_name(self):
        """Use the Odoo 19 display-name API while keeping FleetOne's [CODE] Name label."""
        for record in self:
            code = record.code or ""
            name = record.name or ""
            record.display_name = "[%s] %s" % (code, name) if code and name else (code or name)

    def name_get(self):
        """Compatibility helper for older FleetOne callers that still request name_get()."""
        return [(record.id, record.display_name) for record in self]

    @api.model
    @api.readonly
    def name_search(self, name="", domain=None, operator="ilike", limit=100, **kwargs):
        """Search code or name with the Odoo 19 ``domain`` signature.

        ``args=`` is still accepted as a narrow compatibility alias for older
        FleetOne callers, but new code should pass ``domain``.
        """
        if domain is None:
            domain = kwargs.pop("args", None) or []
        search_domain = list(domain)
        if name:
            search_domain = ["|", ("code", operator, name), ("name", operator, name)] + search_domain
        records = self.search(search_domain, limit=limit)
        return [(record.id, record.display_name) for record in records]

    # -------------------------------------------------------------------------
    # MASTER CODE MERGE / REPLACE (DELETE MASTER CODE BEHAVIOR)
    # -------------------------------------------------------------------------
    def _fleetone_require_master_manager(self):
        """Require the FleetOne Manager role for destructive master maintenance."""
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only FleetOne Managers can replace/delete master codes."))

    def _check_can_merge_master_code(self, replacement):
        """Validate a FleetWise-style replacement before moving references."""
        self.ensure_one()
        self._fleetone_require_master_manager()
        if not replacement:
            raise UserError(_("You must select a replacement code."))
        replacement.ensure_one()
        if replacement._name != self._name:
            raise UserError(_("Replacement record must be of the same model."))
        if replacement.id == self.id:
            raise UserError(_("Replacement record must be different from the current one."))
        if "active" in replacement._fields and not replacement.active:
            raise UserError(_("The replacement code must be active."))
        if "company_id" in self._fields:
            source_company = self.company_id
            target_company = replacement.company_id
            if source_company and target_company and source_company != target_company:
                raise UserError(_("Source and replacement codes must belong to the same company."))

    @api.model
    def _get_fleetone_merge_blacklist_models(self):
        """Technical models that must never be mass-rewritten by the generic merger."""
        return [
            "ir.model",
            "ir.model.fields",
            "ir.model.data",
            "ir.rule",
            "ir.ui.view",
            "ir.actions.act_window",
        ]

    def action_merge_master_code(self, replacement):
        """Replace all Many2one references, then delete the retired code atomically.

        FleetWise allowed deleting a master code only after choosing a replacement.
        In Odoo we keep relational integrity by rewriting ORM references inside the
        same database transaction. Any real failure aborts the whole operation.
        """
        self.ensure_one()
        self._check_can_merge_master_code(replacement)

        fields_m2o = self.env["ir.model.fields"].sudo().search([
            ("ttype", "=", "many2one"),
            ("relation", "=", self._name),
        ])
        blacklist = set(self._get_fleetone_merge_blacklist_models())
        moved = 0
        for field in fields_m2o:
            if field.model in blacklist or field.model not in self.env:
                continue
            target_model = self.env[field.model].sudo().with_context(active_test=False)
            if field.name not in target_model._fields:
                continue
            records = target_model.search([(field.name, "=", self.id)])
            if records:
                records.write({field.name: replacement.id})
                moved += len(records)

        if "fleetone.audit.log" in self.env:
            self.env["fleetone.audit.log"].with_context(
                fleetone_internal_audit_create=True
            ).sudo().create({
                "name": _("Master code replaced: %(old)s -> %(new)s") % {
                    "old": self.display_name,
                    "new": replacement.display_name,
                },
                "company_id": (self.company_id or self.env.company).id,
                "model": self._name,
                "res_id": self.id,
                "operation": "other",
                "user_id": self.env.user.id,
                "audit_source": "manual",
                "change_values": {
                    "replacement_id": {"old": self.id, "new": replacement.id},
                    "references_moved": {"old": 0, "new": moved},
                },
            })

        # sudo is deliberately scoped to the final delete after explicit manager
        # authorization and after all cross-model references were moved.
        self.sudo().unlink()
        return True

    def action_merge_master_code_wizard(self):
        """Open the controlled Replace & Delete wizard for this master record."""
        self.ensure_one()
        self._fleetone_require_master_manager()
        return {
            "type": "ir.actions.act_window",
            "name": _("Replace & Delete Master Code"),
            "res_model": "fleetone.master.merge.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_source_ref": "%s,%s" % (self._name, self.id),
            },
        }


class FleetOneDateRangeMixin(models.AbstractModel):
    """
    Mixin untuk model yang memiliki periode berlaku,
    misalnya:
    - Kontrak (fleetone_contract)
    - Asuransi, sertifikasi, lisensi
    - Tarif / price level yang punya masa berlaku.

    Menyediakan:
    - date_start, date_end         : periode
    - active_range                 : computed, apakah saat ini masih aktif
    - helper method untuk validasi overlap (bila perlu override).
    """

    _name = "fleetone.date.range.mixin"
    _description = "FleetOne Date Range Mixin"
    _abstract = True

    date_start = fields.Date(
        string="Start Date",
        help="Tanggal mulai berlakunya record ini.",
    )
    date_end = fields.Date(
        string="End Date",
        help=(
            "Tanggal akhir berlakunya record ini. "
            "Biarkan kosong jika berlaku tanpa batas."
        ),
    )
    active_range = fields.Boolean(
        string="Active in Date Range",
        compute="_compute_active_range",
        store=True,
        help="True jika tanggal hari ini berada di antara Start dan End Date.",
    )

    @api.depends("date_start", "date_end")
    def _compute_active_range(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.date_start and rec.date_start > today:
                rec.active_range = False
            elif rec.date_end and rec.date_end < today:
                rec.active_range = False
            else:
                rec.active_range = True

    # Hook simple untuk validasi overlap bila dibutuhkan oleh subclass
    def _check_date_overlap(self, domain=None):
        """
        Validasi sederhana: apakah ada record lain dengan rentang tanggal
        yang overlap. Subclass boleh override atau extend logic ini.

        Param `domain` bisa ditambahkan jika perlu filter per-entity
        (misal per vehicle, per driver, dsb).
        """
        for rec in self:
            if not rec.date_start and not rec.date_end:
                continue

            dom = [
                ("id", "!=", rec.id),
            ]
            if domain:
                dom += domain

            # Overlap rules klasik
            if rec.date_start and rec.date_end:
                dom += [
                    ("date_start", "<=", rec.date_end),
                    ("date_end", ">=", rec.date_start),
                ]
            elif rec.date_start and not rec.date_end:
                dom += [("date_end", "=", False), ("date_start", "<=", rec.date_start)]
            elif rec.date_end and not rec.date_start:
                dom += [("date_start", "=", False), ("date_end", ">=", rec.date_end)]

            overlapping = self.search(dom, limit=1)
            if overlapping:
                raise UserError(
                    _(
                        "There is already another record (%s) with overlapping "
                        "date range."
                    )
                    % overlapping.display_name
                )


class FleetOnePDFDocumentMixin(models.AbstractModel):
    """
    Mixin generik untuk model yang menyimpan referensi dokumen PDF
    terkait entitas tertentu (Unit, Repair Order, Contract, dsb).

    Di FleetWise, tab 'PDF Files' muncul di:
    - Unit Master Form
    - Repair Order Form
    dan menyimpan daftar file PDF terkait.

    Di Odoo, kita memakai ir.attachment dengan res_model/res_id, dan
    menyediakan helper:
    - pdf_attachment_ids: one2many ir.attachment dengan filter PDF.
    - action_view_pdf_attachments: membuka tree kanban/preview PDF.
    """

    _name = "fleetone.pdf.document.mixin"
    _description = "FleetOne PDF Document Mixin"
    _abstract = True

    pdf_attachment_ids = fields.One2many(
        "ir.attachment",
        "res_id",
        string="PDF Documents",
        domain=lambda self: [
            ("res_model", "=", self._name),
            ("mimetype", "=", "application/pdf"),
        ],
        help=(
            "Dokumen PDF terkait record ini (laporan, kontrak, klaim, foto "
            "yang dipindai, dll.)."
        ),
    )

    def action_view_pdf_attachments(self):
        """
        Buka jendela daftar ir.attachment yang terhubung dengan record ini.
        Biasanya dipanggil dari button 'View PDF Files' di form view,
        meniru perilaku tab PDF Files di FleetWise.
        """
        self.ensure_one()
        action = {
            "type": "ir.actions.act_window",
            "name": _("PDF Documents"),
            "res_model": "ir.attachment",
            "view_mode": "list,form",
            "domain": [
                ("res_model", "=", self._name),
                ("res_id", "=", self.id),
                ("mimetype", "=", "application/pdf"),
            ],
            "context": {
                "default_res_model": self._name,
                "default_res_id": self.id,
                "default_mimetype": "application/pdf",
            },
        }
        return action
