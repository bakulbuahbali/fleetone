from odoo.tests import tagged
from .common import FluidCommonCase


@tagged('post_install','-at_install')
class TestBatch03Fluid(FluidCommonCase):
    def test_api_defaults_follow_fluid_type(self):
        ticket=self.env['fleetone.fluid.ticket'].create({'vehicle_id':self.vehicle.id,
            'fluid_type_id':self.fluid_type.id,'quantity':3,'external_unit_cost':12})
        self.assertEqual(ticket.inventory_mode,'external')
        self.assertEqual(ticket.uom_id,self.fluid_type.uom_id)
        self.assertEqual(ticket.company_id,self.vehicle.company_id)
        ticket.action_post()
        ticket.action_post()
        self.assertEqual(ticket.state,'posted')
        self.assertEqual(ticket.total_cost,36)

    def test_explicit_api_value_is_preserved(self):
        ticket=self.env['fleetone.fluid.ticket'].create({'vehicle_id':self.vehicle.id,
            'fluid_type_id':self.fluid_type.id,'inventory_mode':'external',
            'uom_id':self.uom.id,'quantity':1,'external_unit_cost':0})
        self.assertEqual(ticket.external_unit_cost,0)

