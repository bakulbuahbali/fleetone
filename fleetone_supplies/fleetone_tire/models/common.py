
# -*- coding: utf-8 -*-
"""Small Tire helpers and unforgeable in-process capability tokens."""

from odoo import _
from odoo.exceptions import AccessError, ValidationError

_TIRE_INTERNAL_TOKEN = object()
_TIRE_MOVE_CREATE_TOKEN = object()
_TIRE_EVENT_POST_TOKEN = object()
_TIRE_ROTATION_TOKEN = object()
_TIRE_PURCHASE_SERIALIZE_TOKEN = object()


def require_tire_user(env):
    if not env.user.has_group("fleetone_tire.group_fleetone_tire_user"):
        raise AccessError(_("FleetOne Tire User access is required."))
    return True


def require_tire_manager(env):
    if not env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
        raise AccessError(_("FleetOne Tire Manager access is required."))
    return True


def get_vehicle_distance_snapshot(env, vehicle):
    """Return the best authoritative distance-meter lifetime snapshot.

    FleetOne Meter preserves lifetime continuity across physical meter
    replacement through ``current_effective_value``.  Tire mileage therefore
    consumes that lifetime value instead of a raw odometer reading.
    """
    if not vehicle:
        return env["fleetone.vehicle.meter"], 0.0, False, False
    meter = env["fleetone.vehicle.meter"].search(
        [
            ("vehicle_id", "=", vehicle.id),
            ("meter_type", "=", "odometer"),
            ("active", "=", True),
            ("state", "=", "active"),
        ],
        order="is_primary desc, sequence, id",
        limit=1,
    )
    if not meter:
        return meter, 0.0, False, False
    if meter.uom not in ("kilometers", "miles"):
        raise ValidationError(_("The active Tire distance meter must use kilometers or miles."))
    return meter, meter.current_effective_value, meter.current_date, meter.uom


def convert_distance(value, source_uom, target_uom):
    if not value or source_uom == target_uom:
        return value or 0.0
    if source_uom == "miles" and target_uom == "kilometers":
        return value * 1.609344
    if source_uom == "kilometers" and target_uom == "miles":
        return value / 1.609344
    raise ValidationError(_("Unsupported Tire distance conversion from %s to %s.") % (source_uom, target_uom))

