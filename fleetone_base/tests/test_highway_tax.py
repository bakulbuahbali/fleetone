from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneHighwayTax(TransactionCase):
    def test_create_monthly_rates(self):
        code = self.env["fleetone.highway.tax.code"].create({
            "code": "HWT-X",
            "name": "Highway Tax X",
            "company_id": self.env.company.id,
            "tax_type": "highway_use",
            "july_rate": 1200.0,
        })
        code.action_create_monthly_rates()
        self.assertEqual(len(code.monthly_rate_ids), 12)
        july = code.monthly_rate_ids.filtered(lambda line: line.service_month == "07")
        june = code.monthly_rate_ids.filtered(lambda line: line.service_month == "06")
        self.assertEqual(july.remaining_months, 12)
        self.assertEqual(july.prorated_amount, 1200.0)
        self.assertEqual(june.remaining_months, 1)
        self.assertEqual(june.prorated_amount, 100.0)

        # Idempotent regeneration updates, rather than duplicating, the 12 rows.
        code.july_rate = 2400.0
        code.action_create_monthly_rates()
        self.assertEqual(len(code.monthly_rate_ids), 12)
        july = code.monthly_rate_ids.filtered(lambda line: line.service_month == "07")
        self.assertEqual(july.prorated_amount, 2400.0)
