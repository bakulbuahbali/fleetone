from odoo.tests.common import TransactionCase


class TestAlertOneSystemTestLab(TransactionCase):

    def test_full_self_test_without_email(self):
        lab = self.env['alertone.test.lab'].create({
            'name': 'Automated AlertOne System Test Lab',
            'test_email': False,
        })
        lab.action_run_full_self_test()
        self.assertEqual(lab.test_status, 'pass')
        self.assertFalse(lab.result_ids.filtered(lambda r: r.status == 'fail'))
        self.assertTrue(lab.generated_alert_id)
        self.assertTrue(lab.generated_rule_id)
        popup_result = lab.result_ids.filtered(lambda r: r.code == 'ST13')
        self.assertEqual(len(popup_result), 1)
        self.assertEqual(popup_result.status, 'pass')
        self.assertEqual(lab.generated_alert_id.state, 'dismissed')
