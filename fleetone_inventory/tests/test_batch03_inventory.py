from odoo.exceptions import ValidationError
from odoo.tests import tagged
from .common import FleetOneInventoryCase
from odoo.addons.fleetone_inventory.models.inventory_master import _INVENTORY_MASTER_OWNER_TOKEN


@tagged('post_install','-at_install')
class TestBatch03Inventory(FleetOneInventoryCase):
    def test_operational_source_mapping_is_explicit(self):
        operational=self.env['fleetone.location'].create({'code':'B03-SHOP','name':'Batch03 Workshop',
            'company_id':self.company.id,'fleetone_inventory_source_location_id':self.location.id})
        self.assertEqual(operational._get_inventory_source_location(required=True),self.location)
        with self.assertRaises(ValidationError):self.location.write({'fleetone_inventory_enabled':False})

    def test_archived_controlled_profile_is_not_duplicated(self):
        Master=self.env['fleetone.inventory.master']
        first=Master.get_or_create_controlled_profile(self.part,self.location,token=_INVENTORY_MASTER_OWNER_TOKEN)
        first.active=False
        with self.assertRaises(ValidationError):
            Master.get_or_create_controlled_profile(self.part,self.location,token=_INVENTORY_MASTER_OWNER_TOKEN)

    def test_void_receipt_preserves_intervening_cost(self):
        Master=self.env['fleetone.inventory.master']
        self.assertAlmostEqual(Master._weighted_cost_after_receipt(10,200,2,100),183.3333333333)
