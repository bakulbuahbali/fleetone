"""Trusted source adapters. Configuration changes thresholds, never Python code."""

from datetime import date, timedelta
from ..services.policy import (
    Decision,
    date_decision,
    stale_decision,
    field_value,
    predicate,
    fingerprint,
    utc_datetime,
)


def evaluate(record, spec, settings, now):
    if "active" in record._fields and not record.active:
        return Decision()
    if spec.get("exclude_di") and record.di_finding:
        return Decision()
    vehicle_path = spec.get("vehicle_path")
    if vehicle_path:
        vehicle = field_value(record, vehicle_path)
        if vehicle and "fleetone_vehicle_lifecycle_state" in vehicle._fields:
            state = vehicle.fleetone_vehicle_lifecycle_state
            if state in ("sold", "retired") or (
                spec.get("operational_only") and state != "active"
            ):
                return Decision()
    if not predicate(record, spec.get("where"), settings):
        return Decision()
    if spec.get("hold_until"):
        start = utc_datetime(
            field_value(record, spec["hold_until"]), settings["timezone"]
        )
        if not start or now < start:
            return Decision()
    kind = spec["kind"]
    cycle = [
        (
            field_value(record, p).id
            if hasattr(field_value(record, p), "ids")
            else field_value(record, p)
        )
        for p in spec.get("cycle", [])
    ]
    if kind == "date":
        dates = [
            field_value(record, p) for p in spec["dates"] if field_value(record, p)
        ]
        if not dates:
            return Decision()
        due = (
            min(dates, key=lambda v: utc_datetime(v, settings["timezone"]))
            if settings.get("date_basis", "primary") == "earliest"
            else dates[0]
        )
        return date_decision(
            due, now, settings["lead_days"], settings["soon_days"], settings["timezone"]
        )
    if kind == "stale":
        value = field_value(record, spec["anchor"])
        if not value and spec.get("fallback"):
            value = field_value(record, spec["fallback"])
        return stale_decision(value, now, settings["sla_hours"], settings["timezone"])
    if kind == "condition":
        return Decision(
            spec.get("condition_level", 3),
            fingerprint(cycle or ["condition"]),
            None,
            "Kondisi sumber memerlukan tindak lanjut.",
        )
    if kind == "status":
        state = field_value(record, spec["status_field"])
        if state in spec.get("uncertain_states", []):
            raise ValueError(
                "Owner due status requires data review; retain any existing alert."
            )
        level = spec["levels"].get(state, 0)
        facts = "; ".join(
            "%s=%s" % (path, field_value(record, path))
            for path in spec.get("display_fields", [])
        )
        return (
            Decision(
                level,
                fingerprint(cycle or ["owner-status"]),
                None,
                "Status pemilik data: %s. %s" % (state, facts),
            )
            if level
            else Decision()
        )
    if kind == "source_gap":
        raise ValueError(spec["gap"])
    return SPECIAL[kind](record, settings, now)


def component_warranty(r, s, now):
    if r.state == "scrapped":
        return Decision()
    results = [
        date_decision(
            r.warranty_end_date, now, s["lead_days"], s["soon_days"], s["timezone"]
        )
    ]
    if r.warranty_baseline_set and not r.usage_review:
        for unit, limit, used, base in [
            ("km", r.warranty_limit_km, r.usage_km, r.warranty_usage_baseline_km),
            (
                "hours",
                r.warranty_limit_hours,
                r.usage_hours,
                r.warranty_usage_baseline_hours,
            ),
        ]:
            if limit:
                remain = limit - (used - base)
                threshold = s["distance_margin"] if unit == "km" else s["hours_margin"]
                if remain <= threshold:
                    results.append(
                        Decision(
                            4 if remain < 0 else 3 if remain == 0 else 2,
                            fingerprint(
                                [
                                    r.warranty_end_date,
                                    r.warranty_limit_km,
                                    r.warranty_limit_hours,
                                ]
                            ),
                            None,
                            "Warranty sisa %.2f %s." % (remain, unit),
                        )
                    )
    return max(results, key=lambda d: d.level)


def vehicle_warranty(r, s, now):
    if r.fleetone_vehicle_lifecycle_state in ("sold", "retired"):
        return Decision()
    results = [Decision()]
    odo = r.odometer
    for tier in ("standard", "extended"):
        end = r["fleetone_%s_warranty_end" % tier]
        limit = r["fleetone_%s_warranty_odometer_limit" % tier]
        results.append(
            date_decision(end, now, s["lead_days"], s["soon_days"], s["timezone"])
        )
        if limit and limit - odo <= s["distance_margin"]:
            remain = limit - odo
            results.append(
                Decision(
                    4 if remain < 0 else 3 if remain == 0 else 2,
                    fingerprint([end, limit, tier]),
                    None,
                    "%s warranty: sisa %.2f %s." % (tier, remain, r.odometer_unit),
                )
            )
        hour_limit = r["fleetone_%s_warranty_hour_limit" % tier]
        if hour_limit and hour_limit - r.fleetone_hour_meter <= s["hours_margin"]:
            remaining = hour_limit - r.fleetone_hour_meter
            results.append(
                Decision(
                    4 if remaining < 0 else 3 if remaining == 0 else 2,
                    fingerprint([end, hour_limit, tier]),
                    None,
                    "%s warranty: sisa %.2f jam." % (tier, remaining),
                )
            )
    return max(results, key=lambda d: d.level)


def tread(r, s, now):
    if r.state == "scrapped" or r.minimum_tread_depth <= 0:
        return Decision()
    remaining = r.current_tread_depth - r.minimum_tread_depth
    return (
        Decision(
            4 if remaining < 0 else 3 if remaining == 0 else 2,
            "tread",
            None,
            "Tapak %.2f mm; batas %.2f mm."
            % (r.current_tread_depth, r.minimum_tread_depth),
        )
        if remaining <= s["tread_margin"]
        else Decision()
    )


def tire_distance(r, s, now):
    if r.state == "scrapped" or r.anticipated_distance <= 0:
        return Decision()
    remaining = r.distance_remaining_estimate
    return (
        Decision(
            4 if remaining < 0 else 3 if remaining == 0 else 2,
            "distance",
            None,
            "Sisa jarak estimasi %.2f (satuan pemilik data)." % remaining,
        )
        if remaining <= s["distance_margin"]
        else Decision()
    )


def tire_calendar(r, s, now):
    if r.state == "scrapped" or not r.manufacturing_year or not r.manufacturing_week:
        return Decision()
    made = date.fromisocalendar(int(r.manufacturing_year), int(r.manufacturing_week), 1)
    return date_decision(
        made + timedelta(days=s["age_days"]),
        now,
        s["lead_days"],
        s["soon_days"],
        s["timezone"],
    )


def trip_stop(r, s, now):
    candidates = []
    if r.state == "planned" and not r.actual_arrival:
        candidates.append(r.planned_arrival)
    if r.state == "arrived" and not r.actual_departure:
        candidates.append(r.planned_departure)
    results = [
        stale_decision(v, now, s["sla_hours"], s["timezone"]) for v in candidates if v
    ]
    return max(results, key=lambda d: d.level) if results else Decision()


def trip_inspection(r, s, now):
    if r.state in ("completed", "cancelled"):
        return Decision()
    required = []
    if r.require_pretrip_inspection and r.state in ("draft", "planned"):
        required.append("pretrip")
    if r.require_posttrip_inspection and r.operational_phase == "checked_in":
        required.append("posttrip")
    for typ in required:
        posted = r.inspection_ids.filtered(
            lambda i: i.inspection_type == typ and i.state == "posted"
        ).sorted("inspection_datetime", reverse=True)[:1]
        if not posted or (typ == "pretrip" and not posted._di_is_departure_clear()):
            return Decision(
                3,
                "inspection-" + typ,
                None,
                "Persyaratan %s belum memenuhi clearance." % typ,
            )
    return Decision()


def trip_readiness(r, s, now):
    if r.state not in ("draft", "planned"):
        return Decision()
    due = utc_datetime(r.planned_start, s["timezone"])
    if not due or now < due - timedelta(days=s["lead_days"]):
        return Decision()
    ready = (
        r.vehicle_id.fleetone_vehicle_lifecycle_state == "active"
        and r.driver_id.operational_eligible
        and r.driver_id.license_cert_operationally_compliant
    )
    return (
        Decision()
        if ready
        else Decision(
            3,
            fingerprint([due]),
            due,
            "Persyaratan kelayakan kendaraan/driver belum terpenuhi.",
        )
    )


def purchase_receipt(r, s, now):
    if r.order_id.state not in ("purchase", "done") or r.fleetone_remaining_qty <= 0:
        return Decision()
    return date_decision(
        r.date_planned, now, s["lead_days"], s["soon_days"], s["timezone"]
    )


def price_variance(r, s, now):
    if r.average_cost <= 0:
        return Decision()
    variance = abs(r.unit_cost - r.average_cost) * 100 / r.average_cost
    return (
        Decision(
            3,
            "cost-variance",
            None,
            "Deviasi terhadap average cost: %.2f%%." % variance,
        )
        if variance >= s["variance_percent"]
        else Decision()
    )


def inspection_followup(r, s, now):
    if r.state != "posted":
        return Decision()
    missing = r.line_ids.filtered(lambda l: l.result == "fail" and not l.tickler_id)
    return (
        Decision(
            3,
            "missing-followup",
            None,
            "%s item gagal belum mempunyai temuan." % len(missing),
        )
        if missing
        else Decision()
    )


def system_health(r, s, now):
    # The legacy Date engine owns only date rules; condition rules are not expected to self-evaluate.
    if not r.active or r.trigger_type != "date":
        return Decision()
    return stale_decision(
        r.next_evaluation_at or r.create_date, now, s["sla_hours"], s["timezone"]
    )


SPECIAL = {
    "component_warranty": component_warranty,
    "vehicle_warranty": vehicle_warranty,
    "tread": tread,
    "tire_distance": tire_distance,
    "tire_calendar": tire_calendar,
    "trip_stop": trip_stop,
    "trip_inspection": trip_inspection,
    "trip_readiness": trip_readiness,
    "purchase_receipt": purchase_receipt,
    "price_variance": price_variance,
    "inspection_followup": inspection_followup,
    "system_health": system_health,
}


def medical(r, s, now):
    if r.result_state in ("unfit", "restricted", "inconclusive"):
        return Decision(
            3,
            "medical-review",
            None,
            "Medical clearance memerlukan review personel berwenang; hasil rinci tidak disalin ke alert.",
        )
    decision = date_decision(
        r.expiry_date, now, s["lead_days"], s["soon_days"], s["timezone"]
    )
    return (
        Decision(
            decision.level,
            decision.cycle,
            decision.due,
            "Masa berlaku medical clearance memerlukan perhatian PIC yang berwenang.",
        )
        if decision.level
        else decision
    )


def kit_readiness(r, s, now):
    if r.state != "active":
        return Decision()
    if r.kit_readiness_state != "ready":
        return Decision(
            3, "kit-readiness", None, "Kit aktif belum siap untuk penugasan."
        )
    return date_decision(
        r.expiration_date, now, s["lead_days"], s["soon_days"], s["timezone"]
    )


def legacy_health(r, s, now):
    if not r.active:
        return Decision()
    if r.last_run_state == "error":
        return Decision(
            3,
            "legacy-engine",
            None,
            "Engine reminder FleetOne lama melaporkan kegagalan.",
        )
    return stale_decision(
        r.last_run_at or r.create_date, now, s["sla_hours"], s["timezone"]
    )


def delivery_health(r, s, now):
    later = r.alert_id.delivery_ids.filtered(
        lambda d: d.channel_id == r.channel_id
        and d.partner_id == r.partner_id
        and d.state == "delivered"
        and d.attempted_at >= r.attempted_at
    )
    if later:
        return Decision()
    return Decision(
        3,
        "delivery-failed",
        None,
        "Delivery gagal dan belum ada bukti delivery sukses berikutnya untuk penerima/channel yang sama.",
    )


SPECIAL.update(
    medical=medical,
    kit_readiness=kit_readiness,
    legacy_health=legacy_health,
    delivery_health=delivery_health,
)
