from odoo.tests.common import TransactionCase
class TestAISecurity(TransactionCase):
    def test_evidence_models_have_company(self):
        for m in ['fleetone.ai.feature.snapshot','fleetone.ai.dataset','fleetone.ai.training.run','fleetone.ai.scoring.run','fleetone.ai.prediction','fleetone.ai.forecast','fleetone.ai.monitoring','fleetone.ai.explanation']: self.assertIn('company_id',self.env[m]._fields)
    def test_prediction_has_explanations(self): self.assertIn('explanation_ids',self.env['fleetone.ai.prediction']._fields)
