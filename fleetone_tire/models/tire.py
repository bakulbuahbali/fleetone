# -*- coding: utf-8 -*-
"""FleetWise-style serialized Tire master with controlled placement and mileage."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    _TIRE_INTERNAL_TOKEN,
    _TIRE_MOVE_CREATE_TOKEN,
    _TIRE_ROTATION_TOKEN,
    _TIRE_PURCHASE_SERIALIZE_TOKEN,
    convert_distance,
    get_vehicle_distance_snapshot,
    require_tire_manager,
    require_tire_user,
)


class FleetOneTire(models.Model):
    _name = "fleetone.tire"
    _description = "FleetOne Tire"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "tire_id, id"
    _rec_name = "tire_id"

    active = fields.Boolean(default=True, tracking=True)
    tire_id = fields.Char(
        string="Tire ID", required=True, default="New", copy=False, index=True, tracking=True,
        help="Unique FleetWise Tire ID. Maximum 15 characters.",
    )
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True,
    )
    state = fields.Selection(
        [("inventory", "Inventory / Spare"), ("mounted", "Mounted"), ("scrapped", "Scrapped")],
        default="inventory", required=True, copy=False, index=True, tracking=True,
    )

    definition_id = fields.Many2one(
        "fleetone.tire.definition", required=True, ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
    )
    manufacturer_id = fields.Many2one(
        "fleetone.tire.manufacturer", required=True, ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
    )
    part_id = fields.Many2one(
        "fleetone.part", string="FleetOne Tire Part", ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('state','=','active'),('fleetone_is_tire_part','=',True)]",
        help="Optional Inventory/Purchase classification. Tire placement never directly changes Odoo stock quantity.",
    )
    product_id = fields.Many2one("product.product", related="part_id.product_id", store=True, readonly=True)

    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Mounted Unit", ondelete="restrict", index=True, tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('fleetone_unit_id','!=',False)]",
    )
    location_id = fields.Many2one(
        "fleetone.tire.location", string="Tire Location", required=True, ondelete="restrict", index=True, tracking=True,
        check_company=True, domain="[('company_id','=',company_id),('active','=',True)]",
    )
    stock_location_id = fields.Many2one(
        "stock.location", related="location_id.stock_location_id", string="Related Stock Location", store=True, readonly=True,
    )
    mounted_slot_key = fields.Char(
        compute="_compute_mounted_slot_key",
        store=True,
        readonly=True,
        copy=False,
        index=True,
        help="Concurrency-safe company/Unit/Tire-position key used only while the Tire is mounted.",
    )

    purchase_date = fields.Date(tracking=True)
    purchase_cost = fields.Monetary(currency_field="currency_id", tracking=True)
    purchase_vendor_id = fields.Many2one(
        "fleetone.vendor", string="Purchase Vendor", ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id','=',company_id),('active','=',True),('is_parts_supplier','=',True)]",
    )
    purchase_order_line_id = fields.Many2one(
        "purchase.order.line", string="Purchase Order Line", ondelete="restrict", copy=False, index=True,
        help="Optional procurement evidence. Creating a Tire record does not re-receive stock.",
    )
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)

    distance_uom = fields.Selection(
        [("kilometers", "Kilometers"), ("miles", "Miles")], required=True, default="kilometers", tracking=True,
    )
    anticipated_distance = fields.Float(digits=(16, 2), tracking=True)
    distance_accumulated = fields.Float(
        string="Posted Actual Distance", digits=(16, 4), readonly=True, copy=False,
        help="Distance accumulated through controlled meter checkpoints and Tire moves.",
    )
    mount_meter_lifetime_value = fields.Float(
        string="Mount Meter Lifetime", digits=(16, 4), readonly=True, copy=False,
    )
    mount_meter_uom = fields.Selection(
        [("kilometers", "Kilometers"), ("miles", "Miles")], readonly=True, copy=False,
    )
    mount_meter_date = fields.Datetime(readonly=True, copy=False)
    mount_meter_id = fields.Many2one("fleetone.vehicle.meter", readonly=True, copy=False, ondelete="set null")
    actual_distance = fields.Float(compute="_compute_live_metrics", digits=(16, 4), string="Actual Distance")
    distance_remaining_estimate = fields.Float(compute="_compute_live_metrics", digits=(16, 4))
    distance_life_percent = fields.Float(compute="_compute_live_metrics", digits=(16, 2))

    tread_uom = fields.Selection(
        [("mm", "Millimeters"), ("32nds", "32nds Inch")], required=True, default="mm", tracking=True,
    )
    original_tread_depth = fields.Float(digits=(16, 3), tracking=True)
    current_tread_depth = fields.Float(digits=(16, 3), tracking=True)
    minimum_tread_depth = fields.Float(digits=(16, 3), tracking=True)
    tread_life_percent = fields.Float(compute="_compute_live_metrics", digits=(16, 2))
    estimated_remaining_life_percent = fields.Float(compute="_compute_live_metrics", digits=(16, 2))
    condition_state = fields.Selection(
        [("unknown", "Unknown"), ("good", "Good"), ("warning", "Warning"), ("replace", "Replace")],
        compute="_compute_live_metrics", string="Condition",
    )

    move_ids = fields.One2many("fleetone.tire.move", "tire_id", string="Movement History", readonly=True)
    flat_ids = fields.One2many("fleetone.tire.flat", "tire_id", string="Flat / Repair History", readonly=True)
    retread_ids = fields.One2many("fleetone.tire.retread", "tire_id", string="Retread History", readonly=True)
    inspection_ids = fields.One2many("fleetone.tire.inspection", "tire_id", string="Inspection History", readonly=True)

    move_count = fields.Integer(compute="_compute_history_totals")
    flat_count = fields.Integer(compute="_compute_history_totals")
    retread_count = fields.Integer(compute="_compute_history_totals")
    inspection_count = fields.Integer(compute="_compute_history_totals")
    flat_cost_total = fields.Monetary(compute="_compute_history_totals", currency_field="currency_id")
    retread_cost_total = fields.Monetary(compute="_compute_history_totals", currency_field="currency_id")
    lifecycle_cost = fields.Monetary(compute="_compute_history_totals", currency_field="currency_id")
    cost_per_distance = fields.Monetary(compute="_compute_live_metrics", currency_field="currency_id")

    in_service_date = fields.Date(readonly=True, copy=False)
    last_move_date = fields.Datetime(readonly=True, copy=False)
    last_inspection_date = fields.Date(compute="_compute_history_totals")
    scrapped_date = fields.Date(readonly=True, copy=False)
    scrap_reason = fields.Text(readonly=True, copy=False)
    note = fields.Text(tracking=True)

    _tire_id_company_unique = models.Constraint(
        "UNIQUE(tire_id, company_id)", "Tire ID must be unique per company."
    )
    _mounted_slot_unique = models.Constraint(
        "UNIQUE(mounted_slot_key) DEFERRABLE INITIALLY DEFERRED",
        "Only one Tire can occupy a mounted Unit / Tire Location at a time.",
    )
    _purchase_cost_nonnegative = models.Constraint(
        "CHECK(purchase_cost >= 0)", "Tire purchase cost cannot be negative."
    )
    _anticipated_nonnegative = models.Constraint(
        "CHECK(anticipated_distance >= 0)", "Anticipated Tire distance cannot be negative."
    )
    _tread_nonnegative = models.Constraint(
        "CHECK(original_tread_depth >= 0 AND current_tread_depth >= 0 AND minimum_tread_depth >= 0)",
        "Tire tread depths cannot be negative.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        require_tire_user(self.env)
        trusted = self.env.context.get("_fleetone_tire_internal_token") is _TIRE_INTERNAL_TOKEN
        purchase_trusted = (
            self.env.context.get("_fleetone_tire_purchase_serialize_token")
            is _TIRE_PURCHASE_SERIALIZE_TOKEN
        )
        cleaned = []
        for source in vals_list:
            vals = dict(source)
            if not trusted:
                forbidden_create = self._protected_placement_fields() - {"state", "location_id"}
                if forbidden_create.intersection(vals) or vals.get("state", "inventory") != "inventory":
                    raise AccessError(_("New Tire records must start unmounted in Inventory / Spare state."))
            if vals.get("purchase_order_line_id") and not purchase_trusted:
                raise AccessError(
                    _("Purchase Order evidence can only be linked through the received-Tire serialization workflow.")
                )
            if vals.get("tire_id", "New") == "New":
                vals["tire_id"] = self._next_tire_id()
            vals["tire_id"] = (vals.get("tire_id") or "New").strip().upper()
            definition = self.env["fleetone.tire.definition"].browse(vals.get("definition_id")).exists()
            if definition:
                vals.setdefault("distance_uom", definition.distance_uom)
                vals.setdefault("anticipated_distance", definition.anticipated_distance)
                vals.setdefault("tread_uom", definition.tread_uom)
                vals.setdefault("original_tread_depth", definition.new_tread_depth)
                vals.setdefault("current_tread_depth", definition.new_tread_depth)
                vals.setdefault("minimum_tread_depth", definition.minimum_tread_depth)
            cleaned.append(vals)
        records = super().create(cleaned)
        records._check_business_contract()
        return records


    @api.model
    def _next_tire_id(self):
        """Return a FleetWise-compatible Tire ID from the Base sequence.

        FleetOne Base owns the shared ``fleetone.tire.code`` sequence.  Its
        historical human-readable format can exceed FleetWise's 15-character
        Tire ID ceiling because of separators.  Tire therefore reuses that
        sequence number but removes separators only when necessary; it never
        truncates sequence evidence because truncation could create collisions.
        """
        raw_value = (self.env["ir.sequence"].next_by_code("fleetone.tire.code") or "").strip().upper()
        if not raw_value:
            raise UserError(_("FleetOne Tire sequence 'fleetone.tire.code' is not configured."))
        if len(raw_value) <= 15:
            return raw_value
        compact_value = "".join(character for character in raw_value if character.isalnum())
        if compact_value and len(compact_value) <= 15:
            return compact_value
        raise UserError(
            _(
                "FleetOne Tire sequence generated '%s', which cannot fit the FleetWise 15-character Tire ID limit. "
                "Adjust the fleetone.tire.code sequence prefix/padding without reducing uniqueness."
            ) % raw_value
        )

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_tire_internal_token") is _TIRE_INTERNAL_TOKEN
        purchase_trusted = (
            self.env.context.get("_fleetone_tire_purchase_serialize_token")
            is _TIRE_PURCHASE_SERIALIZE_TOKEN
        )
        if not trusted:
            require_tire_user(self.env)
            if self._protected_placement_fields().intersection(vals):
                raise AccessError(_("Tire placement/mileage evidence is controlled by Tire movement workflows."))
            if "purchase_order_line_id" in vals and not purchase_trusted:
                raise AccessError(_("Purchase Order linkage is controlled by received-Tire serialization."))
            if self.filtered(lambda r: r.purchase_order_line_id) and {
                "purchase_order_line_id", "purchase_vendor_id", "purchase_date", "purchase_cost", "part_id"
            }.intersection(vals) and not purchase_trusted:
                raise AccessError(_("Posted purchase evidence on a serialized Tire is immutable."))
            if "company_id" in vals:
                raise AccessError(_("Tire company cannot be changed after creation."))
            if "tire_id" in vals:
                require_tire_manager(self.env)
                if self.filtered(lambda r: r.move_ids or r.flat_ids or r.retread_ids or r.inspection_ids or r.purchase_order_line_id):
                    raise AccessError(_("Tire ID is locked after lifecycle or purchase evidence exists."))
                vals["tire_id"] = (vals["tire_id"] or "").strip().upper()
            identity_fields = {"definition_id", "manufacturer_id", "part_id"}
            if identity_fields.intersection(vals):
                historical = self.filtered(
                    lambda r: r.move_ids or r.flat_ids or r.retread_ids or r.inspection_ids or r.purchase_order_line_id
                )
                if historical:
                    require_tire_manager(self.env)
            if self.filtered(lambda r: r.state == "scrapped") and set(vals) - {"note", "active"}:
                raise AccessError(_("Scrapped Tire records are historical evidence; only Note/Active may change."))
        result = super().write(vals)
        if not trusted:
            self._check_business_contract()
        return result


    def copy(self, default=None):
        """Create a safe similar Tire without copying lifecycle evidence.

        Odoo's generic Duplicate action would otherwise copy a mounted
        Unit/location and purchase linkage before the model can assign a new
        Tire ID.  Keeping this rule in the model makes both the standard
        Duplicate command and the explicit body button predictable.
        """
        self.ensure_one()
        require_tire_user(self.env)
        defaults = dict(default or {})
        requested_location = self.env["fleetone.tire.location"].browse(
            defaults.get("location_id")
        ).exists()
        location = requested_location.filtered(
            lambda item: item.company_id == self.company_id and item.active and not item.is_mounted
        )[:1]
        if not location:
            location = self.env["fleetone.tire.location"].search(
                [
                    ("company_id", "=", self.company_id.id),
                    ("is_mounted", "=", False),
                    ("active", "=", True),
                ],
                order="sequence, id",
                limit=1,
            )
        if not location:
            raise UserError(_("Create an active non-mounted Tire Location before duplicating a Tire."))

        defaults.update({
            "tire_id": "New",
            "state": "inventory",
            "vehicle_id": False,
            "location_id": location.id,
            "distance_accumulated": 0.0,
            "mount_meter_lifetime_value": 0.0,
            "mount_meter_uom": False,
            "mount_meter_date": False,
            "mount_meter_id": False,
            "purchase_order_line_id": False,
            "purchase_date": False,
            "purchase_cost": 0.0,
            "purchase_vendor_id": False,
            "in_service_date": False,
            "last_move_date": False,
            "scrapped_date": False,
            "scrap_reason": False,
            "active": True,
        })
        return super(FleetOneTire, self.with_context(
            _fleetone_tire_internal_token=_TIRE_INTERNAL_TOKEN
        )).copy(defaults)

    def unlink(self):
        require_tire_manager(self.env)
        if self.filtered(lambda r: r.move_ids or r.flat_ids or r.retread_ids or r.inspection_ids or r.purchase_order_line_id):
            raise UserError(_("Tires with lifecycle history or purchase evidence must be archived, not deleted."))
        return super().unlink()

    @api.model
    def _protected_placement_fields(self):
        return {
            "state", "vehicle_id", "location_id", "distance_accumulated", "mount_meter_lifetime_value",
            "mount_meter_uom", "mount_meter_date", "mount_meter_id", "in_service_date", "last_move_date",
            "scrapped_date", "scrap_reason",
        }

    @api.depends("company_id", "state", "vehicle_id", "location_id")
    def _compute_mounted_slot_key(self):
        for tire in self:
            if tire.state == "mounted" and tire.vehicle_id and tire.location_id:
                tire.mounted_slot_key = "%s:%s:%s" % (
                    tire.company_id.id,
                    tire.vehicle_id.id,
                    tire.location_id.id,
                )
            else:
                # PostgreSQL UNIQUE accepts multiple NULL values, so every
                # unmounted Tire remains unconstrained by this slot key.
                tire.mounted_slot_key = False

    @api.constrains(
        "tire_id", "company_id", "definition_id", "manufacturer_id", "part_id", "vehicle_id", "location_id",
        "purchase_vendor_id", "purchase_order_line_id", "state", "original_tread_depth", "current_tread_depth",
        "minimum_tread_depth",
    )
    def _check_business_contract(self):
        for rec in self:
            if not rec.tire_id or len(rec.tire_id) > 15:
                raise ValidationError(_("Tire ID is required and cannot exceed 15 characters."))
            if rec.definition_id.company_id != rec.company_id or rec.manufacturer_id.company_id != rec.company_id:
                raise ValidationError(_("Tire Definition and Manufacturer must belong to the Tire company."))
            if rec.location_id.company_id != rec.company_id:
                raise ValidationError(_("Tire Location must belong to the Tire company."))
            if rec.part_id and rec.part_id.company_id != rec.company_id:
                raise ValidationError(_("FleetOne Tire Part must belong to the Tire company."))
            if rec.purchase_vendor_id and rec.purchase_vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Purchase Vendor must belong to the Tire company."))
            if rec.purchase_order_line_id and rec.purchase_order_line_id.company_id != rec.company_id:
                raise ValidationError(_("Purchase Order Line must belong to the Tire company."))
            if rec.current_tread_depth and rec.original_tread_depth and rec.current_tread_depth > rec.original_tread_depth:
                # A retread event may intentionally establish a new original depth through
                # its controlled post before this validation is re-evaluated.
                raise ValidationError(_("Current tread depth cannot exceed the current lifecycle original tread depth."))
            if rec.minimum_tread_depth and rec.original_tread_depth and rec.minimum_tread_depth > rec.original_tread_depth:
                raise ValidationError(_("Minimum tread depth cannot exceed original tread depth."))
            if rec.state == "mounted":
                if not rec.vehicle_id or not rec.location_id.is_mounted:
                    raise ValidationError(_("Mounted Tire records require a Unit and a mounted Tire Location."))
                if rec.vehicle_id.company_id != rec.company_id:
                    raise ValidationError(_("Mounted Unit must belong to the Tire company."))
                if self.env.context.get("_fleetone_tire_rotation_token") is not _TIRE_ROTATION_TOKEN:
                    duplicate = self.search_count([
                        ("id", "!=", rec.id), ("company_id", "=", rec.company_id.id),
                        ("state", "=", "mounted"), ("vehicle_id", "=", rec.vehicle_id.id), ("location_id", "=", rec.location_id.id),
                    ])
                    if duplicate:
                        raise ValidationError(_("Another Tire is already mounted at this Unit / Tire Location."))
            elif rec.state == "inventory":
                if rec.vehicle_id:
                    raise ValidationError(_("Inventory / Spare Tires cannot remain assigned to a Unit."))
                if rec.location_id.is_mounted:
                    raise ValidationError(_("Inventory / Spare Tires require a non-mounted Tire Location."))
            elif rec.state == "scrapped" and rec.vehicle_id:
                raise ValidationError(_("Scrapped Tires cannot remain mounted on a Unit."))

    @api.depends('move_ids', 'flat_ids.state', 'flat_ids.cost', 'retread_ids.state', 'retread_ids.cost',
                 'inspection_ids.state', 'inspection_ids.inspection_date', 'purchase_cost')
    def _compute_history_totals(self):
        for rec in self:
            flats = rec.flat_ids.filtered(lambda x: x.state == "posted")
            retreads = rec.retread_ids.filtered(lambda x: x.state == "posted")
            inspections = rec.inspection_ids.filtered(lambda x: x.state == "posted")
            rec.move_count = len(rec.move_ids)
            rec.flat_count = len(flats)
            rec.retread_count = len(retreads)
            rec.inspection_count = len(inspections)
            rec.flat_cost_total = sum(flats.mapped("cost"))
            rec.retread_cost_total = sum(retreads.mapped("cost"))
            rec.lifecycle_cost = rec.purchase_cost + rec.flat_cost_total + rec.retread_cost_total
            rec.last_inspection_date = max(inspections.mapped("inspection_date"), default=False)

    def _live_distance_delta(self):
        self.ensure_one()
        if self.state != "mounted" or not self.vehicle_id or not self.mount_meter_uom:
            return 0.0
        meter, current_value, _current_date, source_uom = get_vehicle_distance_snapshot(self.env, self.vehicle_id)
        if not meter or not source_uom:
            return 0.0
        delta = max(current_value - self.mount_meter_lifetime_value, 0.0)
        return convert_distance(delta, source_uom, self.distance_uom)

    @api.depends('state', 'vehicle_id', 'distance_accumulated', 'mount_meter_lifetime_value', 'mount_meter_uom',
                 'anticipated_distance', 'original_tread_depth', 'current_tread_depth', 'minimum_tread_depth',
                 'purchase_cost', 'flat_ids.state', 'flat_ids.cost', 'retread_ids.state', 'retread_ids.cost')
    def _compute_live_metrics(self):
        for rec in self:
            actual = rec.distance_accumulated + rec._live_distance_delta()
            rec.actual_distance = actual
            rec.distance_remaining_estimate = max(rec.anticipated_distance - actual, 0.0) if rec.anticipated_distance else 0.0
            rec.distance_life_percent = min((actual / rec.anticipated_distance) * 100.0, 100.0) if rec.anticipated_distance else 0.0

            usable = max(rec.original_tread_depth - rec.minimum_tread_depth, 0.0)
            remaining_usable = max(rec.current_tread_depth - rec.minimum_tread_depth, 0.0)
            tread_remaining = min((remaining_usable / usable) * 100.0, 100.0) if usable else 0.0
            rec.tread_life_percent = 100.0 - tread_remaining if usable else 0.0

            remaining_candidates = []
            if rec.anticipated_distance:
                remaining_candidates.append(max(100.0 - rec.distance_life_percent, 0.0))
            if usable:
                remaining_candidates.append(tread_remaining)
            remaining = min(remaining_candidates) if remaining_candidates else 0.0
            rec.estimated_remaining_life_percent = remaining
            if rec.state == "scrapped":
                rec.condition_state = "replace"
            elif rec.minimum_tread_depth and rec.current_tread_depth <= rec.minimum_tread_depth:
                rec.condition_state = "replace"
            elif remaining_candidates and remaining <= 20.0:
                rec.condition_state = "warning"
            elif remaining_candidates:
                rec.condition_state = "good"
            else:
                rec.condition_state = "unknown"
            rec.cost_per_distance = (rec.lifecycle_cost / actual) if actual > 0 else 0.0

    def _internal_write(self, vals):
        return self.with_context(_fleetone_tire_internal_token=_TIRE_INTERNAL_TOKEN).write(vals)

    def _checkpoint_distance(self, event_date=None, source_reference=None):
        """Freeze currently accrued mounted distance and reset the live baseline."""
        for rec in self.filtered(lambda r: r.state == "mounted" and r.vehicle_id):
            meter, current_value, current_date, source_uom = get_vehicle_distance_snapshot(self.env, rec.vehicle_id)
            if not meter or not source_uom:
                continue
            delta = 0.0
            if rec.mount_meter_uom:
                raw_delta = max(current_value - rec.mount_meter_lifetime_value, 0.0)
                delta = convert_distance(raw_delta, source_uom, rec.distance_uom)
            rec._internal_write({
                "distance_accumulated": rec.distance_accumulated + delta,
                "mount_meter_lifetime_value": current_value,
                "mount_meter_uom": source_uom,
                "mount_meter_date": current_date or event_date or fields.Datetime.now(),
                "mount_meter_id": meter.id,
            })
        return True

    @api.model
    def checkpoint_vehicle_distance(self, vehicle, event_date=None, source_reference=None):
        tires = self.search([("vehicle_id", "=", vehicle.id), ("state", "=", "mounted")])
        tires._checkpoint_distance(event_date=event_date, source_reference=source_reference)
        return True

    def _apply_placement(self, target_vehicle, target_location, operation, event_date=None, note=None):
        self.ensure_one()
        require_tire_user(self.env)
        if self.state == "scrapped":
            raise UserError(_("Scrapped Tires cannot be moved."))
        event_date = event_date or fields.Datetime.now()

        from_vehicle = self.vehicle_id
        from_location = self.location_id
        distance_before = self.distance_accumulated
        self._checkpoint_distance(event_date=event_date)
        interval_distance = max(self.distance_accumulated - distance_before, 0.0)
        source_meter_id = self.mount_meter_id.id if self.mount_meter_id else False
        source_meter_lifetime_value = self.mount_meter_lifetime_value

        values = {
            "state": "mounted" if target_location.is_mounted else "inventory",
            "vehicle_id": target_vehicle.id if target_location.is_mounted else False,
            "location_id": target_location.id,
            "last_move_date": event_date,
        }
        if target_location.is_mounted:
            meter, meter_value, meter_date, meter_uom = get_vehicle_distance_snapshot(self.env, target_vehicle)
            values.update({
                "mount_meter_lifetime_value": meter_value if meter else 0.0,
                "mount_meter_uom": meter_uom if meter else False,
                "mount_meter_date": meter_date or event_date if meter else False,
                "mount_meter_id": meter.id if meter else False,
                "in_service_date": self.in_service_date or fields.Date.context_today(self),
            })
        else:
            values.update({
                "mount_meter_lifetime_value": 0.0,
                "mount_meter_uom": False,
                "mount_meter_date": False,
                "mount_meter_id": False,
            })
        self._internal_write(values)

        move = self.env["fleetone.tire.move"].with_context(
            _fleetone_tire_move_create_token=_TIRE_MOVE_CREATE_TOKEN
        ).create({
            "company_id": self.company_id.id,
            "tire_id": self.id,
            "move_date": event_date,
            "operation": operation,
            "from_vehicle_id": from_vehicle.id if from_vehicle else False,
            "to_vehicle_id": target_vehicle.id if target_vehicle and target_location.is_mounted else False,
            "from_location_id": from_location.id if from_location else False,
            "to_location_id": target_location.id,
            "distance_delta": interval_distance,
            "distance_uom": self.distance_uom,
            "meter_id": source_meter_id,
            "meter_lifetime_value": source_meter_lifetime_value,
            "responsible_user_id": self.env.user.id,
            "note": note,
        })
        self.message_post(body=_("Tire placement updated by %s: %s") % (self.env.user.display_name, move.display_name))
        return move

    def _apply_rotation_swap(self, other_tire, event_date=None, note=None):
        """Atomically exchange two occupied mounted positions on the same Unit."""
        self.ensure_one()
        other_tire.ensure_one()
        require_tire_user(self.env)
        if self == other_tire:
            raise UserError(_("Select a different Tire for a rotation swap."))
        if self.state != "mounted" or other_tire.state != "mounted" or self.vehicle_id != other_tire.vehicle_id:
            raise UserError(_("Rotation swap requires two mounted Tires on the same Unit."))
        event_date = event_date or fields.Datetime.now()
        first_location = self.location_id
        second_location = other_tire.location_id
        first_before = self.distance_accumulated
        second_before = other_tire.distance_accumulated
        self._checkpoint_distance(event_date=event_date)
        other_tire._checkpoint_distance(event_date=event_date)
        first_delta = max(self.distance_accumulated - first_before, 0.0)
        second_delta = max(other_tire.distance_accumulated - second_before, 0.0)
        ctx = {
            "_fleetone_tire_internal_token": _TIRE_INTERNAL_TOKEN,
            "_fleetone_tire_rotation_token": _TIRE_ROTATION_TOKEN,
        }
        self.with_context(**ctx).write({"location_id": second_location.id, "last_move_date": event_date})
        other_tire.with_context(**ctx).write({"location_id": first_location.id, "last_move_date": event_date})
        (self | other_tire)._check_business_contract()
        Move = self.env["fleetone.tire.move"].with_context(_fleetone_tire_move_create_token=_TIRE_MOVE_CREATE_TOKEN)
        common = {
            "company_id": self.company_id.id, "move_date": event_date, "operation": "rotate",
            "from_vehicle_id": self.vehicle_id.id, "to_vehicle_id": self.vehicle_id.id,
            "responsible_user_id": self.env.user.id, "note": note,
        }
        Move.create(dict(common, tire_id=self.id, from_location_id=first_location.id, to_location_id=second_location.id,
                         distance_delta=first_delta, distance_uom=self.distance_uom, meter_id=self.mount_meter_id.id or False,
                         meter_lifetime_value=self.mount_meter_lifetime_value))
        Move.create(dict(common, tire_id=other_tire.id, from_location_id=second_location.id, to_location_id=first_location.id,
                         distance_delta=second_delta, distance_uom=other_tire.distance_uom, meter_id=other_tire.mount_meter_id.id or False,
                         meter_lifetime_value=other_tire.mount_meter_lifetime_value))
        self.message_post(body=_("Tire rotated with %s.") % other_tire.tire_id)
        other_tire.message_post(body=_("Tire rotated with %s.") % self.tire_id)
        return True

    # ------------------------------------------------------------------
    # User actions
    # ------------------------------------------------------------------
    def action_open_move_wizard(self):
        self.ensure_one()
        require_tire_user(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Move / Mount Tire"),
            "res_model": "fleetone.tire.move.wizard", "view_mode": "form", "target": "new",
            "context": {"default_tire_id": self.id},
        }

    def action_open_scrap_wizard(self):
        self.ensure_one()
        require_tire_manager(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Scrap Tire"),
            "res_model": "fleetone.tire.scrap.wizard", "view_mode": "form", "target": "new",
            "context": {"default_tire_id": self.id},
        }

    def action_record_flat(self):
        self.ensure_one()
        require_tire_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Record Tire Flat / Repair"),
            "res_model": "fleetone.tire.flat",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_tire_id": self.id,
                "default_company_id": self.company_id.id,
            },
        }

    def action_record_retread(self):
        self.ensure_one()
        require_tire_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Record Tire Retread"),
            "res_model": "fleetone.tire.retread",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_tire_id": self.id,
                "default_company_id": self.company_id.id,
            },
        }

    def action_record_inspection(self):
        self.ensure_one()
        require_tire_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Inspect Tire"),
            "res_model": "fleetone.tire.inspection",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_tire_id": self.id,
                "default_company_id": self.company_id.id,
                "default_tread_depth": self.current_tread_depth,
            },
        }

    def action_duplicate_as_new(self):
        self.ensure_one()
        duplicate = self.copy()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.tire",
            "res_id": duplicate.id,
            "view_mode": "form",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.tire",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_print_tire_card(self):
        self.ensure_one()
        return self.env.ref("fleetone_tire.action_report_fleetone_tire_card").report_action(self)

    def action_print_tire_label(self):
        self.ensure_one()
        return self.env.ref("fleetone_tire.action_report_fleetone_tire_label").report_action(self)

    def action_view_moves(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tire Movements"),
            "res_model": "fleetone.tire.move",
            "view_mode": "list,form",
            "domain": [("tire_id", "=", self.id)],
        }

    def action_view_flats(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tire Flats / Repairs"),
            "res_model": "fleetone.tire.flat",
            "view_mode": "list,form",
            "domain": [("tire_id", "=", self.id)],
        }

    def action_view_retreads(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tire Retreads"),
            "res_model": "fleetone.tire.retread",
            "view_mode": "list,form",
            "domain": [("tire_id", "=", self.id)],
        }

    def action_view_inspections(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tire Inspections"),
            "res_model": "fleetone.tire.inspection",
            "view_mode": "list,form",
            "domain": [("tire_id", "=", self.id)],
        }

    def action_open_unit(self):
        self.ensure_one()
        if not self.vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
        }

    def action_open_part(self):
        self.ensure_one()
        if not self.part_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.part",
            "res_id": self.part_id.id,
            "view_mode": "form",
        }

    def action_open_purchase_order(self):
        self.ensure_one()
        order = self.purchase_order_line_id.order_id
        if not order:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "purchase.order",
            "res_id": order.id,
            "view_mode": "form",
        }

    def action_open_stock_location(self):
        self.ensure_one()
        if not self.stock_location_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "stock.location",
            "res_id": self.stock_location_id.id,
            "view_mode": "form",
        }

    @api.model
    def _cron_tire_condition_activities(self):
        todo = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not todo:
            return True
        model_id = self.env["ir.model"]._get_id(self._name)
        for tire in self.search([("active", "=", True), ("state", "!=", "scrapped")]):
            if tire.condition_state not in ("warning", "replace"):
                continue
            summary = _("Tire condition review: %s") % tire.tire_id
            existing = self.env["mail.activity"].search([
                ("res_model_id", "=", model_id), ("res_id", "=", tire.id),
                ("activity_type_id", "=", todo.id), ("summary", "=", summary),
            ], limit=1)
            if not existing:
                tire.activity_schedule(
                    "mail.mail_activity_data_todo", user_id=tire.write_uid.id or self.env.user.id,
                    summary=summary,
                    note=_("Review Tire tread / remaining-life evidence before continued use."),
                )
        return True

