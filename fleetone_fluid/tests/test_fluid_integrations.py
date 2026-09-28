
# -*- coding: utf-8 -*-
from odoo.tests import tagged

from .common import FluidCommonCase


@tagged("post_install", "-at_install")
class TestFluidIntegrations(FluidCommonCase):
    def test_01_inventory_transaction_has_fluid_type(self):
        selection = dict(self.env["fleetone.inventory.transaction"]._fields["transaction_type"].selection)
        self.assertEqual(selection.get("fluid"), "Fluid Consumption / Reversal")

    def test_02_meter_source_reserves_fluid(self):
        selection = dict(self.env["fleetone.vehicle.meter.line"]._fields["source"].selection)
        self.assertIn("fluid", selection)

    def test_03_meter_public_service_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.vehicle.meter"], "create_reading_from_source"))

    def test_04_document_scope_has_fluid(self):
        selection = dict(self.env["fleetone.document"]._fields["document_scope"].selection)
        self.assertIn("fluid", selection)

    def test_05_document_target_kind_has_fluid_ticket(self):
        selection = dict(self.env["fleetone.document"]._fields["target_kind"].selection)
        self.assertIn("fluid_ticket", selection)

    def test_06_document_type_applies_to_has_fluid(self):
        selection = dict(self.env["fleetone.document.type"]._fields["applies_to"].selection)
        self.assertIn("fluid", selection)

    def test_07_document_has_typed_fluid_ticket_relation(self):
        field = self.env["fleetone.document"]._fields["fluid_ticket_id"]
        self.assertEqual(field.comodel_name, "fleetone.fluid.ticket")

    def test_08_stock_picking_has_fluid_link(self):
        field = self.env["stock.picking"]._fields["fleetone_fluid_ticket_id"]
        self.assertEqual(field.comodel_name, "fleetone.fluid.ticket")

    def test_09_stock_move_has_fluid_link(self):
        field = self.env["stock.move"]._fields["fleetone_fluid_ticket_id"]
        self.assertEqual(field.comodel_name, "fleetone.fluid.ticket")

    def test_10_component_has_fluid_history_relation(self):
        field = self.env["fleetone.component.registry"]._fields["fleetone_fluid_ticket_ids"]
        self.assertEqual(field.comodel_name, "fleetone.fluid.ticket")

    def test_11_vehicle_has_fluid_history_relation(self):
        field = self.env["fleet.vehicle"]._fields["fleetone_fluid_ticket_ids"]
        self.assertEqual(field.comodel_name, "fleetone.fluid.ticket")

    def test_12_fluid_does_not_define_tank_model(self):
        self.assertNotIn("fleetone.fluid.tank", self.env.registry.models)

    def test_13_fluid_does_not_define_pump_model(self):
        self.assertNotIn("fleetone.fluid.pump", self.env.registry.models)

    def test_14_fluid_ticket_points_to_canonical_unit(self):
        self.assertEqual(self.env["fleetone.fluid.ticket"]._fields["vehicle_id"].comodel_name, "fleet.vehicle")

    def test_15_fluid_ticket_points_to_inventory_part(self):
        self.assertEqual(self.env["fleetone.fluid.ticket"]._fields["part_id"].comodel_name, "fleetone.part")

