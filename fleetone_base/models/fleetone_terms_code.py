
# -*- coding: utf-8 -*-
# File: models/fleetone_terms_code.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Master "Terms Code" untuk ekosistem FleetOne.
#
# Fungsi:
# - Menyimpan syarat pembayaran (payment terms) khusus transaksi Fleet:
#   * Billing dari Repair Order
#   * Billing fuel / fluid
#   * Kontrak service, sewa unit, dll.
# - Bisa dikaitkan ke:
#   * Partner (res_partner_inherit): fleetone_terms_code_id
#   * Unit (fleet_vehicle_inherit): fleetone_terms_code_id
#   * Company default terms: lewat res_company_inherit
#
# Catatan:
# - Ini *bukan* pengganti account.payment.term Odoo, tapi bisa dijembatani
#   ke sana via field account_payment_term_id bila dibutuhkan oleh modul bridge.
#
# Desain:
# - Turunan FleetOneMasterCodeMixin → code, name, active, sequence, description, company_id
# - Tambahan:
#   * terms_type          : jenis terms (Net, Due on Receipt, COD, Installment)
#   * days_due            : jumlah hari jatuh tempo
#   * days_discount       : batas hari untuk early-payment discount (opsional)
#   * discount_percent    : persen discount jika dibayar sebelum days_discount
#   * grace_days          : toleransi hari setelah due date
#   * account_payment_term_id : link ke payment term Odoo (opsional)
#   * is_default_customer : apakah ini terms default untuk customer
#   * is_default_vendor   : apakah ini terms default untuk vendor

from odoo import fields, models, _


class FleetOneTermsCode(models.Model):
    _name = "fleetone.terms.code"
    _description = "FleetOne Terms Code"
    _inherit = ["fleetone.master.code.mixin"]  # dari base_mixin.py
    _order = "sequence, code, name"

    # code, name, active, sequence, description, company_id
    # sudah disediakan oleh FleetOneMasterCodeMixin

    terms_type = fields.Selection(
        [
            ("net", "Net (X days)"),
            ("due_on_receipt", "Due on Receipt"),
            ("cod", "Cash on Delivery"),
            ("installment", "Installment / Schedule"),
            ("other", "Other"),
        ],
        string="Terms Type",
        default="net",
        required=True,
        help=(
            "Jenis utama syarat pembayaran. "
            "Misalnya Net 30, Due on Receipt, COD, atau skema cicilan."
        ),
    )

    days_due = fields.Integer(
        string="Days Until Due",
        help=(
            "Jumlah hari dari tanggal invoice / billing sampai jatuh tempo. "
            "Untuk terms_type='net', field ini biasanya wajib (mis. 30, 45, 60). "
            "Untuk Due on Receipt bisa 0."
        ),
    )

    days_discount = fields.Integer(
        string="Discount Days",
        help=(
            "Batas hari untuk early-payment discount. "
            "Contoh: 10 artinya jika dibayar dalam 10 hari, pelanggan dapat diskon."
        ),
    )

    discount_percent = fields.Float(
        string="Discount Percent",
        digits=(16, 4),
        help=(
            "Persentase diskon early-payment (mis. 2.0000 = 2%). "
            "Dipakai ketika pembayaran dilakukan sebelum atau sama dengan "
            "Discount Days."
        ),
    )

    grace_days = fields.Integer(
        string="Grace Days",
        help=(
            "Jumlah hari toleransi setelah due date sebelum dianggap terlambat. "
            "Bisa dipakai untuk laporan aging khusus FleetOne."
        ),
    )

    account_payment_term_id = fields.Many2one(
        "account.payment.term",
        string="Linked Payment Term",
        help=(
            "Relasi opsional ke Payment Term Odoo. "
            "Modul bridge akunting bisa menggunakan ini untuk menetapkan "
            "payment term di invoice/jurnal saat sinkronisasi."
        ),
    )

    is_default_customer = fields.Boolean(
        string="Default for Customers",
        help=(
            "Tandai jika Terms Code ini sering digunakan sebagai default "
            "untuk customer Fleet (maintenance customers)."
        ),
    )

    is_default_vendor = fields.Boolean(
        string="Default for Vendors",
        help=(
            "Tandai jika Terms Code ini sering digunakan sebagai default "
            "untuk vendor (parts, repair, fuel, dsb)."
        ),
    )

    def get_terms_summary(self):
        """
        Helper kecil untuk menampilkan ringkasan terms.

        Contoh:
          - 'Net 30 days'
          - '2% 10, Net 30'
          - 'Due on Receipt'
        """
        self.ensure_one()

        if self.terms_type == "due_on_receipt":
            return _("Due on Receipt")

        if self.terms_type == "cod":
            return _("Cash on Delivery")

        # Net + optional discount
        parts = []
        if self.discount_percent and self.days_discount:
            parts.append(
                _("%(disc).2f%% in %(days)d days")
                % {"disc": self.discount_percent, "days": self.days_discount}
            )
        if self.days_due:
            parts.append(_("Net %(days)d days") % {"days": self.days_due})
        else:
            parts.append(_("Net Terms"))

        return ", ".join(parts)
