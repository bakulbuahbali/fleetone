from odoo.tests.common import TransactionCase
class TestAIContracts(TransactionCase):
    def test_bridge_method_exists(self): self.assertTrue(hasattr(self.env['fleetone.tracker.unit'],'_prepare_ai_predictive_bridge_payload'))
    def test_models_exist(self):
        for m in ['fleetone.ai.feature.snapshot','fleetone.ai.dataset','fleetone.ai.model.profile','fleetone.ai.training.run','fleetone.ai.scoring.run','fleetone.ai.prediction','fleetone.ai.forecast','fleetone.ai.monitoring','fleetone.ai.explanation']: self.assertIn(m,self.env)
    def test_algorithm_selection(self): self.assertIn('weighted_risk_v1',dict(self.env['fleetone.ai.model.profile']._fields['algorithm'].selection))
