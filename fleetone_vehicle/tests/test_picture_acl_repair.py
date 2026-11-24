

from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install', 'fleetone_picture_acl_repair')
class TestPictureAclRepair(TransactionCase):
    def test_picture_acl_loaded_with_expected_permissions(self):
        for suffix, group, permissions in (
            ('user', 'user', (True, True, True, False)),
            ('manager', 'manager', (True, True, True, True)),
        ):
            acl = self.env.ref('fleetone_vehicle.access_fleetone_vehicle_picture_' + suffix)
            self.assertTrue(acl.active)
            self.assertEqual(acl.model_id.model, 'fleetone.vehicle.picture')
            self.assertEqual(acl.group_id, self.env.ref('fleetone_base.group_fleetone_' + group))
            self.assertEqual(tuple(bool(acl[f]) for f in (
                'perm_read', 'perm_write', 'perm_create', 'perm_unlink'
            )), permissions)


