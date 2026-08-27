
# -*- coding: utf-8 -*-
# File: models/mixins/stage_mixin.py
# Addon: fleetone_base
# Target: Odoo 19 CE

from odoo import api, fields, models, _
from odoo.exceptions import UserError


# ============================================================================
# 1. DEFINISI MASTER STAGE
# ============================================================================

class FleetOneStageDefinitionMixin(models.AbstractModel):
    """
    Mixin untuk model master *stage/status*.

    Contoh model yang akan mewarisi:
    - fleetone.repair.order.stage
    - fleetone.pm.stage
    - fleetone.trip.stage
    - fleetone.alert.stage
    dst.
    """
    _name = "fleetone.stage.definition.mixin"
    _description = "FleetOne Stage Definition Mixin"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _abstract = True

    stage_category = fields.Selection(
        [
            ("draft", "Draft / New"),
            ("open", "Open / In Progress"),
            ("waiting", "Waiting / On Hold"),
            ("done", "Done / Completed"),
            ("cancelled", "Cancelled"),
        ],
        string="Stage Category",
        default="open",
        required=True,
        help=(
            "Kategori fungsional stage, digunakan untuk laporan dan logika "
            "otomatis. Misalnya: OPEN untuk proses aktif, DONE untuk selesai, "
            "CANCELLED untuk dibatalkan."
        ),
    )

    is_start = fields.Boolean(
        string="Default Start Stage",
        help=(
            "Tandai jika ini adalah stage awal default untuk dokumen baru "
            "yang memakai stage ini."
        ),
    )
    is_closed = fields.Boolean(
        string="Closed Stage",
        compute="_compute_is_closed",
        store=True,
        help=(
            "True jika stage ini dianggap 'closed' (DONE atau CANCELLED). "
            "Dipakai untuk filter seperti 'Open Only'."
        ),
    )
    is_cancelled = fields.Boolean(
        string="Cancelled Stage",
        help="Tandai jika stage ini mewakili status pembatalan.",
    )

    fold = fields.Boolean(
        string="Folded in Kanban",
        help=(
            "Jika dicentang, kolom stage ini akan ter-lipat (fold) secara "
            "default di tampilan kanban."
        ),
    )
    color = fields.Integer(
        string="Color Index",
        help=(
            "Index warna untuk tampilan Kanban. Biasanya di-set lewat UI "
            "kanban, tetapi disediakan di sini agar seragam."
        ),
    )

    legend = fields.Char(
        string="Stage Legend",
        help=(
            "Deskripsi singkat yang menjelaskan kondisi atau aturan di stage "
            "ini. Bisa ditampilkan di tooltip atau panduan user."
        ),
        translate=True,
    )

    _code_company_unique = models.Constraint(
        "UNIQUE (code, company_id)",
        "Stage Code must be unique per company.",
    )

    # ------------------------------------------------------------------ #
    # COMPUTE
    # ------------------------------------------------------------------ #
    @api.depends("stage_category", "is_cancelled")
    def _compute_is_closed(self):
        for stage in self:
            if stage.is_cancelled:
                stage.is_closed = True
            elif stage.stage_category in ("done", "cancelled"):
                stage.is_closed = True
            else:
                stage.is_closed = False

    # ------------------------------------------------------------------ #
    # HELPERS
    # ------------------------------------------------------------------ #
    @api.model
    def _fleetone_get_default_stage(self, company=None):
        """
        Cari stage default untuk dokumen baru.
        """
        dom = [("active", "=", True)]
        if company:
            dom.append(("company_id", "in", [company.id, False]))

        start_stage = self.search(dom + [("is_start", "=", True)], limit=1)
        if start_stage:
            return start_stage

        stage = self.search(
            dom + [("stage_category", "in", ["draft", "open"])],
            order="sequence asc, id asc",
            limit=1,
        )
        if stage:
            return stage

        stage = self.search(dom, order="sequence asc, id asc", limit=1)
        return stage

    def is_closed_stage(self):
        self.ensure_one()
        return bool(self.is_closed)

    def is_open_stage(self):
        self.ensure_one()
        return not self.is_closed


# ============================================================================
# 2. TRACKING STAGE DI DOKUMEN
# ============================================================================

class FleetOneStageTrackingMixin(models.AbstractModel):
    """
    Mixin untuk dokumen/transaksi yang menggunakan stage/status.

    KONTRAK PEMAKAIAN:
    -------------------
    - Model turunan WAJIB menyediakan field Many2one `stage_id` sendiri,
      mengarah ke model stage yang mewarisi FleetOneStageDefinitionMixin.
      Contoh:

        stage_id = fields.Many2one(
            "fleetone.repair.order.stage",
            string="Status",
            tracking=True,
        )

    - Model turunan juga wajib override:
        * _fleetone_get_stage_model_name()
      dan boleh override:
        * _fleetone_stage_fields_to_log()
    """
    _name = "fleetone.stage.tracking.mixin"
    _description = "FleetOne Stage Tracking Mixin"
    _abstract = True

    # Mirror field dari stage_id.* (TIDAK related, di-update manual)
    stage_category = fields.Selection(
        [
            ("draft", "Draft / New"),
            ("open", "Open / In Progress"),
            ("waiting", "Waiting / On Hold"),
            ("done", "Done / Completed"),
            ("cancelled", "Cancelled"),
        ],
        string="Stage Category",
        readonly=True,
        index=True,
        help="Kategori stage saat ini, disalin dari stage_id.stage_category.",
    )
    stage_is_closed = fields.Boolean(
        string="Is Closed Stage",
        readonly=True,
        index=True,
        help="True jika stage saat ini ditandai sebagai closed (dari stage_id.is_closed).",
    )
    stage_color = fields.Integer(
        string="Stage Color",
        readonly=True,
        help="Index warna stage saat ini (dari stage_id.color).",
    )
    stage_fold = fields.Boolean(
        string="Stage Fold",
        readonly=True,
        help="Fold flag dari stage saat ini (dari stage_id.fold).",
    )

    # Tracking waktu & jumlah perubahan stage
    date_stage_start = fields.Datetime(
        string="Stage Start Date",
        help="Tanggal/waktu ketika record masuk ke stage saat ini.",
    )
    date_stage_last_change = fields.Datetime(
        string="Last Stage Change",
        help="Tanggal/waktu terakhir kali stage diubah.",
    )
    stage_change_count = fields.Integer(
        string="Stage Change Count",
        default=0,
        help="Berapa kali stage sudah berubah untuk record ini.",
    )

    # ------------------------------------------------------------------ #
    # HOOKS WAJIB / OPSIONAL
    # ------------------------------------------------------------------ #
    @api.model
    def _fleetone_get_stage_model_name(self):
        """
        Wajib dioverride di model turunan.

        Contoh di Repair Order:
            def _fleetone_get_stage_model_name(self):
                return "fleetone.repair.order.stage"
        """
        return False

    @api.model
    def _fleetone_get_default_stage(self):
        """
        Ambil stage default menggunakan model stage terkait.
        """
        stage_model_name = self._fleetone_get_stage_model_name()
        if not stage_model_name:
            return False

        stage_model = self.env[stage_model_name].sudo()
        stage = stage_model._fleetone_get_default_stage(company=self.env.company)
        return stage

    def _fleetone_stage_fields_to_log(self):
        """
        Field mana saja yang penting untuk dicatat saat stage berubah.
        """
        return []

    def _fleetone_message_post_stage_change(self, old_stage, new_stage):
        """
        Catat perubahan stage di chatter (jika model mewarisi mail.thread).
        """
        if not hasattr(self, "message_post"):
            return

        self.ensure_one()
        if old_stage and new_stage:
            body = _(
                "Stage changed from <b>%(old)s</b> to <b>%(new)s</b>."
            ) % {"old": old_stage.display_name, "new": new_stage.display_name}
        elif new_stage:
            body = _("Stage set to <b>%s</b>.") % (new_stage.display_name,)
        else:
            body = _("Stage cleared.")

        extra_fields = self._fleetone_stage_fields_to_log()
        if extra_fields:
            details = []
            for field_name in extra_fields:
                if field_name not in self._fields:
                    continue
                val = self[field_name]
                if isinstance(val, models.BaseModel):
                    value_text = val.display_name
                else:
                    value_text = val
                details.append("%s: %s" % (self._fields[field_name].string, value_text))
            if details:
                body += "<br/>" + "<br/>".join(details)

        self.message_post(body=body)

    # ------------------------------------------------------------------ #
    # HELPER: update mirror field dari stage_id
    # ------------------------------------------------------------------ #
    def _fleetone_update_stage_mirrors(self):
        """
        Menyalin nilai dari stage_id ke field mirror:
        - stage_category
        - stage_is_closed
        - stage_color
        - stage_fold
        """
        for rec in self:
            stage = getattr(rec, "stage_id", False)
            vals = {}
            if stage:
                vals["stage_category"] = getattr(stage, "stage_category", False)
                vals["stage_is_closed"] = bool(getattr(stage, "is_closed", False))
                vals["stage_color"] = getattr(stage, "color", 0) or 0
                vals["stage_fold"] = bool(getattr(stage, "fold", False))
            else:
                vals["stage_category"] = False
                vals["stage_is_closed"] = False
                vals["stage_color"] = 0
                vals["stage_fold"] = False

            # gunakan super() untuk menghindari trigger write() lagi
            super(FleetOneStageTrackingMixin, rec).write(vals)

    # ------------------------------------------------------------------ #
    # OVERRIDE CREATE
    # ------------------------------------------------------------------ #
    @api.model_create_multi
    def create(self, vals_list):
        stage_model_name = self._fleetone_get_stage_model_name()
        default_stage = None

        if stage_model_name:
            default_stage = self._fleetone_get_default_stage()

        now = fields.Datetime.now()
        has_stage_field = "stage_id" in self._fields

        if has_stage_field and default_stage:
            for vals in vals_list:
                vals.setdefault("stage_id", default_stage.id)
                vals.setdefault("date_stage_start", now)
                vals.setdefault("date_stage_last_change", now)

        records = super(FleetOneStageTrackingMixin, self).create(vals_list)

        # Update mirror setelah create
        if has_stage_field:
            records._fleetone_update_stage_mirrors()

        return records

    # ------------------------------------------------------------------ #
    # OVERRIDE WRITE
    # ------------------------------------------------------------------ #
    def write(self, vals):
        has_stage_field = "stage_id" in self._fields
        stage_changed = has_stage_field and "stage_id" in vals

        old_stages = {}
        if stage_changed:
            for rec in self:
                old_stages[rec.id] = rec.stage_id

        result = super(FleetOneStageTrackingMixin, self).write(vals)

        if stage_changed:
            now = fields.Datetime.now()
            for rec in self:
                old_stage = old_stages.get(rec.id)
                new_stage = rec.stage_id
                if old_stage.id != new_stage.id:
                    # update timing & counter
                    super(FleetOneStageTrackingMixin, rec).write({
                        "date_stage_start": now,
                        "date_stage_last_change": now,
                        "stage_change_count": (rec.stage_change_count or 0) + 1,
                    })
                    rec._fleetone_update_stage_mirrors()
                    rec._fleetone_message_post_stage_change(old_stage, new_stage)

        return result

    # ------------------------------------------------------------------ #
    # AKSI HELPER UNTUK GANTI STAGE
    # ------------------------------------------------------------------ #
    def action_set_stage(self, stage_id):
        """
        Helper umum untuk ganti stage dari UI / server action / wizard.
        """
        if not stage_id:
            raise UserError(_("No stage selected."))

        if isinstance(stage_id, int):
            stage = (
                self.env[self._fleetone_get_stage_model_name()]
                .sudo()
                .browse(stage_id)
            )
        else:
            stage = stage_id

        if not stage.exists():
            raise UserError(_("Selected stage does not exist."))

        self.write({"stage_id": stage.id})
        return True
