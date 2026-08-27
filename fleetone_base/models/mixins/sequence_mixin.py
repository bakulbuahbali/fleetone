
# -*- coding: utf-8 -*-
# File: models/mixins/sequence_mixin.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Isi file:
# - FleetOneSequenceMixin        : mixin generik untuk nomor dokumen (name/number).
# - FleetOneLineSequenceMixin    : mixin generik untuk baris-baris/detail (sequence).
#
# Tujuan:
# - Menyatukan cara generate nomor dokumen (RO, Fluid Ticket, Inventory Tx, dll.)
#   di seluruh 40 addon FleetOne menggunakan ir.sequence per model.
# - Menyediakan pola konsisten, mirip Repair Order Number, Ticket Number,
#   dan transaksi lain di FleetWise VB.
#
# Setiap modul domain (fleetone_repair, fleetone_fluid, fleetone_inventory, dst.)
# cukup:
#   - Mewarisi FleetOneSequenceMixin, dan
#   - Mengoverride `_get_fleetone_sequence_code()` (dan opsional
#     `_get_fleetone_sequence_date_field()`).
#
# Semua konfigurasi ir.sequence dapat dibuat:
#   - lewat data XML di masing-masing addon, atau
#   - lewat menu teknis / konfigurasi yang kita sediakan di fleetone_base.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class FleetOneSequenceMixin(models.AbstractModel):
    """
    Mixin generik untuk penomoran dokumen FleetOne.

    Pola umum di seluruh modul:
    - Field 'name' menyimpan nomor dokumen (Repair Order #, Fluid Ticket #, dsb).
    - Nilai default: "/" → akan otomatis diganti nomor sequence saat create.
    - Menggunakan ir.sequence berdasarkan 'code' yang di-return oleh
      `_get_fleetone_sequence_code()`.

    Contoh pemakaian di model lain:

        class FleetRepairOrder(models.Model):
            _name = "fleetone.repair.order"
            _inherit = ["fleetone.sequence.mixin", ...]
            _description = "FleetOne Repair Order"

            name = fields.Char(
                string="Repair Order #",
                required=True,
                copy=False,
                readonly=True,
                default="/",
            )

            def _get_fleetone_sequence_code(self):
                return "fleetone.repair.order"

            def _get_fleetone_sequence_date_field(self):
                # pakai tanggal RO supaya backdating tetap pakai range tahun/bulan yang benar
                return "date_open"

    Dengan desain ini, seluruh dokumen kunci FleetOne (Unit IDs,
    Repair Orders, Fluid Tickets, Inventory Transactions, dsb) memiliki
    nomor yang:
    - unik,
    - konsisten per jenis dokumen,
    - dapat dikonfigurasi per company via ir.sequence (multi-company).
    """

    _name = "fleetone.sequence.mixin"
    _description = "FleetOne Document Sequence Mixin"
    _abstract = True

    # Catatan:
    # Mixin ini *tidak* mendefinisikan field `name` karena:
    # - sebagian model (mis. inherit dari fleet.vehicle) sudah punya `name`,
    # - sebagian model baru akan mendefinisikan `name` sendiri.
    # Syaratnya:
    # - Model yang mewarisi mixin ini harus punya field Char `name`
    #   dengan default "/" (atau kosong) dan copy=False.

    # -------------------------------------------------------------------------
    # HOOKS YANG BISA DIOVERRIDE DI MASING-MASING MODEL
    # -------------------------------------------------------------------------
    @api.model
    def _get_fleetone_sequence_code(self):
        """
        Kode ir.sequence yang digunakan untuk model ini.

        *WAJIB dioverride* di setiap model yang mewarisi mixin ini.
        Default (kembali ke nama model) hanya fallback darurat.
        """
        # Fallback generik: gunakan nama model sebagai code sequence
        # (boleh di-support via konfigurasi ir.sequence manual)
        return self._name

    @api.model
    def _get_fleetone_sequence_date_field(self):
        """
        Nama field tanggal yang akan digunakan sebagai `sequence_date`
        saat memanggil ir.sequence.next_by_code.

        Kenapa perlu?
        - Banyak transaksi di FleetOne yang bisa di-backdate (mis. Fluid Tickets,
          Repair Orders, Inventory Adjustments, dsb.)
        - Supaya urutan nomor tetap masuk akal per periode (per tahun/per bulan).

        Return:
            str | False
        """
        return False

    @api.model
    def _get_fleetone_sequence_date_value(self, vals):
        """
        Mendapatkan nilai tanggal yang dipakai untuk sequence_date,
        berdasarkan field yang dikembalikan `_get_fleetone_sequence_date_field()`.

        Jika:
        - Field tanggal tidak didefinisikan, atau
        - Tidak ada di vals / kosong

        maka akan pakai tanggal hari ini (context_today).
        """
        date_field = self._get_fleetone_sequence_date_field()
        if date_field and vals.get(date_field):
            return vals[date_field]
        # fallback: today di timezone user
        return fields.Date.context_today(self)

    # -------------------------------------------------------------------------
    # UTILITAS INTERNAL UNTUK SEQUENCE
    # -------------------------------------------------------------------------
    @api.model
    def _next_fleetone_sequence(self, vals=None):
        """
        Helper generik untuk mengambil nomor berikutnya dari ir.sequence.

        - Menggunakan `code` dari `_get_fleetone_sequence_code()`.
        - Jika ada field tanggal yang diset, akan dikirim sebagai `sequence_date`
          agar format prefix-sufix yang berbasis tahun/bulan tetap konsisten.
        """
        code = self._get_fleetone_sequence_code()
        if not code:
            raise UserError(
                _("Sequence code is not defined for model %s.") % self._name
            )

        seq = self.env["ir.sequence"].sudo().search([("code", "=", code)], limit=1)
        if not seq:
            # Lebih eksplisit, supaya admin langsung tahu harus buat ir.sequence
            raise UserError(
                _(
                    "No sequence found for code '%(code)s'.\n"
                    "Please create an ir.sequence record with this code "
                    "for model: %(model)s."
                )
                % {"code": code, "model": self._name}
            )

        sequence_date = None
        if vals is not None:
            sequence_date = self._get_fleetone_sequence_date_value(vals)

        # Odoo 14+ mendukung argumen `sequence_date` untuk kontrol periode numbering.
        if sequence_date:
            return seq.next_by_id(sequence_date=sequence_date)
        return seq.next_by_id()

    # -------------------------------------------------------------------------
    # OVERRIDE CREATE UNTUK OTOMATIS NOMORI DOKUMEN
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        """
        Override create:

        - Jika field `name` ada di model dan:
          • tidak ada di vals, atau
          • nilainya "/" atau False
          maka akan diganti nomor dari ir.sequence berdasarkan code yang
          disediakan `_get_fleetone_sequence_code()`.

        - Jika `name` sudah diisi manual (misalnya import data lama dari sistem
          FleetWise), maka mixin tidak akan menimpa nilai tersebut.
        """
        # Pastikan model punya field `name` sebelum menambahkan logika
        has_name_field = "name" in self._fields

        if has_name_field:
            for vals in vals_list:
                name = vals.get("name")
                if not name or name == "/":
                    vals["name"] = self._next_fleetone_sequence(vals=vals)

        records = super(FleetOneSequenceMixin, self).create(vals_list)
        return records

    # -------------------------------------------------------------------------
    # OPSIONAL: AKSI UNTUK RESET/PENGETESAN SEQUENCE VIA UI/WIZARD
    # -------------------------------------------------------------------------
    def action_test_sequence(self):
        """
        Aksi sederhana untuk debugging/pengetesan konfigurasi sequence.

        - Tidak digunakan di produksi normal.
        - Dapat dipanggil dari wizard / action server untuk memastikan bahwa
          sequence untuk model ini terkonfigurasi dengan benar.
        """
        self.ensure_one()
        test_number = self._next_fleetone_sequence(vals={})
        raise UserError(
            _(
                "Test sequence for model '%(model)s' (code: '%(code)s'):\n"
                "%(number)s"
            )
            % {
                "model": self._name,
                "code": self._get_fleetone_sequence_code(),
                "number": test_number,
            }
        )


class FleetOneLineSequenceMixin(models.AbstractModel):
    """
    Mixin generik untuk sequence baris/detail (line items).

    Dipakai untuk:
    - Baris Repair Order (repair lines: labor, parts, dsb).
    - Baris PM Schedule, Tickler, Recall Campaign Units.
    - Baris Inventory Transactions (parts line pada PO, Receipt, Adjustment, dsb.). 

    Memberikan:
    - Field Integer `sequence` untuk mengatur urutan tampilan.
    - Helper method `_fleetone_line_sequence_step()` untuk mengatur step default.
    - Helper method `_fleetone_compute_next_line_sequence()` yang bisa dipakai
      model turunan untuk auto-number line berdasarkan parent_id.
    """

    _name = "fleetone.line.sequence.mixin"
    _description = "FleetOne Line Sequence Mixin"
    _abstract = True

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help=(
            "Urutan baris dalam dokumen. Baris dengan angka lebih kecil "
            "akan tampil lebih dulu."
        ),
    )

    # -------------------------------------------------------------------------
    # HOOKS & HELPERS
    # -------------------------------------------------------------------------
    @api.model
    def _fleetone_line_sequence_step(self):
        """
        Nilai increment default untuk sequence baris.
        Misal:
        - 10 → line: 10, 20, 30 (memudahkan penyisipan di tengah).
        """
        return 10

    @api.model
    def _fleetone_compute_next_line_sequence(self, parent_field, parent_id):
        """
        Menghitung nilai sequence berikutnya untuk baris dalam satu dokumen.

        Args:
            parent_field (str): nama field Many2one ke dokumen induk
                                (misalnya 'order_id', 'repair_id', 'ticket_id').
            parent_id (int): ID record induk.

        Return:
            int: sequence berikutnya (max + step) atau nilai default (10)
                 bila belum ada baris.

        Contoh pemakaian di model baris:

            class FleetRepairOrderLine(models.Model):
                _name = "fleetone.repair.order.line"
                _inherit = ["fleetone.line.sequence.mixin", "fleetone.company.mixin"]
                _description = "FleetOne Repair Order Line"

                repair_id = fields.Many2one("fleetone.repair.order", ...)

                @api.model_create_multi
                def create(self, vals_list):
                    for vals in vals_list:
                        if not vals.get("sequence"):
                            parent_id = vals.get("repair_id")
                            if parent_id:
                                vals["sequence"] = self._fleetone_compute_next_line_sequence(
                                    "repair_id", parent_id
                                )
                    return super().create(vals_list)
        """
        if not parent_field or not parent_id:
            # fallback aman: sequence awal
            return self._fleetone_line_sequence_step()

        step = self._fleetone_line_sequence_step()
        domain = [(parent_field, "=", parent_id)]
        max_seq = (
            self.env[self._name]
            .sudo()
            .search(domain, order="sequence desc", limit=1)
            .sequence
            or 0
        )
        return max_seq + step
