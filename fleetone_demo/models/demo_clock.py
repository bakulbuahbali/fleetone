# -*- coding: utf-8 -*-
"""Deterministic reference-date clock for FleetOne Demo."""
import hashlib
from datetime import datetime, time, timedelta
from odoo import api, fields, models

class FleetOneDemoClock(models.AbstractModel):
    _name = "fleetone.demo.clock"
    _description = "FleetOne Demo Deterministic Reference Clock"

    @api.model
    def for_dataset(self, dataset):
        dataset.ensure_one()
        return FleetOneDemoClockValue(dataset)

class FleetOneDemoClockValue:
    def __init__(self, dataset):
        self.dataset = dataset
        self.reference_date = fields.Date.to_date(dataset.reference_date)
        self.seed = int(dataset.deterministic_seed or 0)

    def with_env(self, env):
        """Rebind only the backing Dataset record to another Odoo environment.

        The deterministic semantic values are reconstructed from the same Dataset,
        so Reference Date and seed remain stable while company/context-sensitive
        consumers can continue inside the controlled Demo Company environment.
        """
        return self.__class__(self.dataset.with_env(env))

    def date_offset(self, days=0):
        return self.reference_date + timedelta(days=int(days))

    def datetime_offset(self, days=0, hours=12, minutes=0):
        return datetime.combine(self.date_offset(days), time(hour=hours, minute=minutes))

    def stable_int(self, namespace, logical_key, minimum, maximum, salt=""):
        raw = f"{self.seed}|{namespace}|{logical_key}|{salt}".encode()
        value = int(hashlib.sha256(raw).hexdigest()[:16], 16)
        return int(minimum) + (value % (int(maximum) - int(minimum) + 1))







