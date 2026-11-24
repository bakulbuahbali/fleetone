# -*- coding: utf-8 -*-
# Copyright (C) FleetOne
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.en.html)

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


# ==============================================================
# EXTEND FLEET.VEHICLE
# ==============================================================

class FleetVehicle(models.Model):
    """
    Extension untuk fleet.vehicle supaya “aware” dengan Security FleetOne.

    Fitur utama:
    - Menandai kendaraan sebagai aset sensitif/critical (mis. kendaraan VIP, angkut barang berharga).
    - Menentukan peran/role dan group yang DIIZINKAN mengelola kendaraan ini (metadata).
    - Menyediakan helper check_fleetone_access() yang bisa dipakai modul lain
      (wizard, portal, controller) sebagai extra guard di luar ACL & record rule Odoo.

    Catatan penting:
    - TIDAK mengganti atau mem-bypass ACL/record rule Odoo. Helper ini opsional,
      dipanggil secara eksplisit oleh kode lain.
    - Tidak mereferensi model-model dari 39 addon FleetOne lain.
    """

    _name = 'fleet.vehicle'
    _inherit = ["fleet.vehicle", "fleetone.security.audit.mixin"]

    # ---------------------------------------------------------
    # SECURITY METADATA
    # ---------------------------------------------------------
    fleetone_security_zone = fields.Selection(
        [
            ("public", "Public / Normal"),
            ("restricted", "Restricted"),
            ("critical", "Critical"),
        ],
        string="FleetOne Security Zone",
        default="public",
        help=(
            "Klasifikasi zona keamanan untuk kendaraan ini.\n"
            "- Public / Normal: tidak membutuhkan clearance khusus.\n"
            "- Restricted: dibatasi untuk peran tertentu.\n"
            "- Critical: aset sangat sensitif, akses harus sangat dibatasi."
        ),
    )

    fleetone_sensitive_asset = fields.Boolean(
        string="Sensitive Asset",
        help="Tandai jika kendaraan ini dianggap aset sensitif di konteks FleetOne.",
    )

    fleetone_requires_clearance = fields.Boolean(
        string="Requires Special Clearance",
        help="Jika aktif, hanya user dengan role tertentu yang boleh mengelola kendaraan ini.",
        default=False,
    )

    fleetone_allowed_role_ids = fields.Many2many(
        "fleetone.security.role",
        "fleetone_vehicle_allowed_role_rel",
        "vehicle_id",
        "role_id",
        string="Allowed Roles",
        help=(
            "Role FleetOne yang DIIZINKAN mengelola kendaraan ini.\n"
            "Jika kosong dan 'Requires Special Clearance' aktif, maka akses hanya "
            "diizinkan untuk administrator security dan fleet manager global."
        ),
    )

    fleetone_allowed_group_ids = fields.Many2many(
        "res.groups",
        "fleetone_vehicle_allowed_group_rel",
        "vehicle_id",
        "group_id",
        string="Allowed Security Groups",
        help=(
            "Groups tambahan yang diperbolehkan mengelola kendaraan ini.\n"
            "Ini bersifat metadata tambahan di luar role FleetOne."
        ),
    )

    fleetone_security_notes = fields.Text(
        string="Security Notes",
        help="Catatan khusus terkait kebijakan keamanan untuk kendaraan ini.",
    )

    fleetone_last_access_check = fields.Datetime(
        string="Last Access Check",
        help="Timestamp terakhir helper check_fleetone_access() dipanggil untuk kendaraan ini.",
    )

    # ---------------------------------------------------------
    # INTERNAL: GET USER CONTEXT
    # ---------------------------------------------------------
    def _fleetone_get_user_security_context(self, user=None):
        """
        Ambil konteks security FleetOne untuk user tertentu.

        RETURN: dict dengan key:
            - user_id
            - is_admin (base.group_system / security admin)
            - is_internal (bukan portal)
            - role_ids (fleetone.security.role)
            - group_ids (res.groups)
        """
        self.ensure_one()
        user = user or self.env.user
        user = user.sudo()

        Group = self.env["res.groups"].sudo()
        Role = self.env["fleetone.security.role"].sudo()

        # Admin Odoo (Technical Settings / Administrator)
        is_admin = user.has_group("base.group_system")

        # Tambahan: admin security FleetOne (jika grup ada)
        try:
            sec_admin_group = Group.env.ref(
                "fleetone_security.group_fleetone_security_admin",
                raise_if_not_found=False,
            )
        except Exception:
            sec_admin_group = False

        if sec_admin_group and sec_admin_group in user.all_group_ids:
            is_admin = True

        # Roles FleetOne yang dimiliki user
        roles = Role.search([("user_ids", "in", user.ids)])

        context = {
            "user_id": user.id,
            "is_admin": bool(is_admin),
            "is_internal": not user.share,
            "role_ids": roles,
            "group_ids": user.all_group_ids,
        }
        return context

    # ---------------------------------------------------------
    # PUBLIC HELPER: CHECK ACCESS
    # ---------------------------------------------------------
    def check_fleetone_access(self, mode="read", user=None):
        """
        Helper tambahan untuk memeriksa apakah user boleh mengakses kendaraan ini
        menurut metadata security FleetOne.

        mode: 'read', 'write', 'manage' (untuk aksi yang lebih kritikal).

        PERHATIAN:
        - Ini TIDAK mengganti ACL / record rule Odoo.
        - Jika helper ini mengembalikan error, biasanya modul/wizard yang memanggil
          akan menolak aksi tersebut meski ACL mengizinkan.
        """
        user = user or self.env.user
        user = user.sudo()
        for vehicle in self:
            ctx = vehicle._fleetone_get_user_security_context(user=user)

            # Admin selalu boleh (ini keputusan desain FleetOne)
            if ctx["is_admin"]:
                # Logging ringan
                vehicle._log_security_event(
                    name=_("FleetOne access check (admin bypass)"),
                    event_type="access_assignment",
                    severity="info",
                    target=vehicle,
                    summary=_(
                        "Admin user %s accessed vehicle %s with mode '%s'."
                    )
                    % (user.display_name, vehicle.display_name, mode),
                    is_system_generated=False,
                )
                continue

            # Jika tidak sensitive dan tidak require clearance -> selalu ok (serahkan ke ACL Odoo)
            if not vehicle.fleetone_sensitive_asset and not vehicle.fleetone_requires_clearance:
                vehicle.fleetone_last_access_check = fields.Datetime.now()
                continue

            # Jika sensitive / require clearance, harus punya role/group sesuai
            allowed_roles = vehicle.fleetone_allowed_role_ids
            allowed_groups = vehicle.fleetone_allowed_group_ids

            has_allowed_role = bool(
                allowed_roles
                and ctx["role_ids"]
                and any(r in allowed_roles for r in ctx["role_ids"])
            )
            has_allowed_group = bool(
                allowed_groups
                and ctx["group_ids"]
                and any(g in allowed_groups for g in ctx["group_ids"])
            )

            # Clearance without an explicit allow-list is fail-closed for ordinary users.
            # This keeps ACL/record rules authoritative while avoiding an accidental
            # "all internal users" clearance bypass.
            if vehicle.fleetone_requires_clearance and not allowed_roles and not allowed_groups:
                allowed = False
            else:
                allowed = has_allowed_role or has_allowed_group

            # Jika zona critical dan mode manage/write, perketat: harus role + internal
            if vehicle.fleetone_security_zone == "critical" and mode in ("write", "manage"):
                allowed = allowed and ctx["is_internal"]

            vehicle.fleetone_last_access_check = fields.Datetime.now()

            if not allowed:
                # Audit log
                vehicle._log_security_event(
                    name=_("FleetOne access denied"),
                    event_type="access_assignment",
                    severity="high",
                    target=vehicle,
                    summary=_(
                        "Access denied for user %s on vehicle %s (mode: %s)."
                    )
                    % (user.display_name, vehicle.display_name, mode),
                    extra_data={
                        "user_id": user.id,
                        "mode": mode,
                        "security_zone": vehicle.fleetone_security_zone,
                        "requires_clearance": vehicle.fleetone_requires_clearance,
                    },
                    is_system_generated=False,
                )
                raise UserError(
                    _(
                        "You are not allowed to %s this vehicle due to FleetOne security policy."
                    )
                    % (mode or "access")
                )

            # Audit ringkas untuk akses berhasil pada aset sensitif
            if vehicle.fleetone_sensitive_asset or vehicle.fleetone_requires_clearance:
                vehicle._log_security_event(
                    name=_("FleetOne sensitive asset accessed"),
                    event_type="access_assignment",
                    severity="medium",
                    target=vehicle,
                    summary=_(
                        "User %s accessed sensitive vehicle %s (mode: %s)."
                    )
                    % (user.display_name, vehicle.display_name, mode),
                    extra_data={
                        "user_id": user.id,
                        "mode": mode,
                        "security_zone": vehicle.fleetone_security_zone,
                    },
                    is_system_generated=False,
                )

        return True

    # ---------------------------------------------------------
    # OVERRIDE WRITE (RINGAN): AUDIT PERUBAHAN SECURITY FIELDS
    # ---------------------------------------------------------
    def write(self, vals):
        fields_of_interest = {
            "fleetone_security_zone",
            "fleetone_sensitive_asset",
            "fleetone_requires_clearance",
            "fleetone_allowed_role_ids",
            "fleetone_allowed_group_ids",
            "fleetone_security_notes",
        }
        need_audit = any(f in vals for f in fields_of_interest)
        old_state = {}

        if need_audit:
            for vehicle in self:
                old_state[vehicle.id] = {
                    "fleetone_security_zone": vehicle.fleetone_security_zone,
                    "fleetone_sensitive_asset": vehicle.fleetone_sensitive_asset,
                    "fleetone_requires_clearance": vehicle.fleetone_requires_clearance,
                    "fleetone_allowed_role_ids": vehicle.fleetone_allowed_role_ids.ids,
                    "fleetone_allowed_group_ids": vehicle.fleetone_allowed_group_ids.ids,
                    "fleetone_security_notes": vehicle.fleetone_security_notes,
                }

        res = super(FleetVehicle, self).write(vals)

        if need_audit:
            for vehicle in self:
                old_vals = old_state.get(vehicle.id, {})
                new_vals = {
                    "fleetone_security_zone": vehicle.fleetone_security_zone,
                    "fleetone_sensitive_asset": vehicle.fleetone_sensitive_asset,
                    "fleetone_requires_clearance": vehicle.fleetone_requires_clearance,
                    "fleetone_allowed_role_ids": vehicle.fleetone_allowed_role_ids.ids,
                    "fleetone_allowed_group_ids": vehicle.fleetone_allowed_group_ids.ids,
                    "fleetone_security_notes": vehicle.fleetone_security_notes,
                }
                changed = [k for k in old_vals if old_vals.get(k) != new_vals.get(k)]
                if not changed:
                    continue

                severity = "high" if "fleetone_sensitive_asset" in changed or "fleetone_security_zone" in changed else "medium"
                summary = _("Vehicle security-related fields changed: %s") % ", ".join(changed)

                vehicle._log_security_event(
                    name=_("Vehicle security profile updated"),
                    event_type="config_change",
                    severity=severity,
                    target=vehicle,
                    summary=summary,
                    old_values=old_vals,
                    new_values=new_vals,
                    extra_data={"changed_fields": changed},
                    is_system_generated=False,
                )

        return res


# ==============================================================
# EXTEND FLEET.VEHICLE.LOG.SERVICES UNTUK AUDIT
# ==============================================================

class FleetVehicleLogServices(models.Model):
    """
    Extend log service untuk mencatat perubahan biaya/servis
    pada kendaraan yang ditandai sebagai aset sensitif.

    Tidak mengubah behaviour bisnis, hanya menambahkan logging.
    """

    _name = 'fleet.vehicle.log.services'
    _inherit = ["fleet.vehicle.log.services", "fleetone.security.audit.mixin"]

    def write(self, vals):
        # Snapshot lama untuk kendaraan sensitif
        old_state = {}
        for rec in self:
            vehicle = rec.vehicle_id
            if vehicle and vehicle.fleetone_sensitive_asset:
                old_state[rec.id] = {
                    "vehicle": vehicle.display_name,
                    "cost": rec.cost,
                    "date": rec.date,
                    "odometer": rec.odometer,
                }

        res = super(FleetVehicleLogServices, self).write(vals)

        # Audit setelah write
        for rec in self:
            vehicle = rec.vehicle_id
            if not vehicle or not vehicle.fleetone_sensitive_asset:
                continue

            before = old_state.get(rec.id)
            if not before:
                continue

            after = {
                "vehicle": vehicle.display_name,
                "cost": rec.cost,
                "date": rec.date,
                "odometer": rec.odometer,
            }

            # Hanya log jika ada perubahan signifikan di cost/odometer/tanggal
            if (
                before["cost"] != after["cost"]
                or before["odometer"] != after["odometer"]
                or before["date"] != after["date"]
            ):
                self._log_security_event(
                    name=_("Service log changed for sensitive vehicle"),
                    event_type="policy_violation" if before["cost"] != after["cost"] else "config_change",
                    severity="medium",
                    target=vehicle,
                    summary=_(
                        "Service log for sensitive vehicle %s has been modified."
                    )
                    % vehicle.display_name,
                    old_values=before,
                    new_values=after,
                    extra_data={"service_log_id": rec.id},
                    is_system_generated=False,
                )

        return res


# ==============================================================
# EXTEND FLEET.VEHICLE.LOG.CONTRACT UNTUK AUDIT
# ==============================================================

class FleetVehicleLogContract(models.Model):
    """
    Extend log contract untuk audit perubahan kontrak pada kendaraan sensitif.

    Contoh: perubahan nilai kontrak leasing/asuransi, tanggal, atau status.
    """

    _name = 'fleet.vehicle.log.contract'
    _inherit = ["fleet.vehicle.log.contract", "fleetone.security.audit.mixin"]

    def write(self, vals):
        old_state = {}
        for rec in self:
            vehicle = rec.vehicle_id
            if vehicle and vehicle.fleetone_sensitive_asset:
                old_state[rec.id] = {
                    "vehicle": vehicle.display_name,
                    "amount": rec.cost_generated,
                    "state": rec.state,
                    "expiration": rec.expiration_date,
                }

        res = super(FleetVehicleLogContract, self).write(vals)

        for rec in self:
            vehicle = rec.vehicle_id
            if not vehicle or not vehicle.fleetone_sensitive_asset:
                continue

            before = old_state.get(rec.id)
            if not before:
                continue

            after = {
                "vehicle": vehicle.display_name,
                "amount": rec.cost_generated,
                "state": rec.state,
                "expiration": rec.expiration_date,
            }

            if (
                before["amount"] != after["amount"]
                or before["state"] != after["state"]
                or before["expiration"] != after["expiration"]
            ):
                self._log_security_event(
                    name=_("Contract changed for sensitive vehicle"),
                    event_type="config_change",
                    severity="high",
                    target=vehicle,
                    summary=_(
                        "Contract log for sensitive vehicle %s has been modified."
                    )
                    % vehicle.display_name,
                    old_values=before,
                    new_values=after,
                    extra_data={"contract_log_id": rec.id},
                    is_system_generated=False,
                )

        return res

