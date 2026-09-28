# -*- coding: utf-8 -*-
"""One-way synchronization hooks from Repair-owned transactional detail."""

from odoo import api, models


class FleetOneRepairJob(models.Model):
    _inherit = "fleetone.repair.job"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(records.mapped("repair_order_id"))
        return records

    def write(self, vals):
        orders = self.mapped("repair_order_id")
        result = super().write(vals)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders | self.mapped("repair_order_id"))
        return result

    def unlink(self):
        orders = self.mapped("repair_order_id")
        result = super().unlink()
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders)
        return result


class FleetOneRepairLabor(models.Model):
    _inherit = "fleetone.repair.labor"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(records.mapped("repair_order_id"))
        return records

    def write(self, vals):
        orders = self.mapped("repair_order_id")
        result = super().write(vals)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders | self.mapped("repair_order_id"))
        return result

    def unlink(self):
        orders = self.mapped("repair_order_id")
        result = super().unlink()
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders)
        return result


class FleetOneRepairPart(models.Model):
    _inherit = "fleetone.repair.part"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(records.mapped("repair_order_id"))
        return records

    def write(self, vals):
        orders = self.mapped("repair_order_id")
        result = super().write(vals)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders | self.mapped("repair_order_id"))
        return result

    def unlink(self):
        orders = self.mapped("repair_order_id")
        result = super().unlink()
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders)
        return result

