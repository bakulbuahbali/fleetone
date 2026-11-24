"""Insurance evidence and commercial dates; no fabricated paid/posted flags."""
from .foundation import build as foundation


def build(c):
    vehicle, driver, meter = foundation(c)
    insurer = c.get('insurer', 'res.partner', c.company({'name': 'PT Proteksi Armada Nusantara', 'is_company': True}))
    coverage = c.get('coverage_master', 'fleetone.insurance.coverage', c.company({
        'name': 'Comprehensive Fleet', 'code': c.code('COV'), 'coverage_type': 'comprehensive',
    }))
    policy = c.get('insurance_policy', 'fleetone.insurance.policy', c.company({
        'name': 'Polis Armada Logistik', 'insurer_id': insurer.id,
        'date_start': c.due(-360), 'date_end': c.due(3),
        'vehicle_ids': [(0, 0, {'vehicle_id': vehicle.id, 'insured_value': 650000000,
            'date_start': c.due(-360), 'date_end': c.due(3)})],
        'coverage_ids': [(0, 0, {'coverage_id': coverage.id, 'effective_date': c.due(-360),
            'expiry_date': c.due(1), 'coverage_limit': 650000000})],
    }), after=lambda r: r.action_activate())
    c.condition(71, policy)
    c.condition(72, policy.coverage_ids)
    premium = c.get('premium', 'fleetone.insurance.premium', {
        'policy_id': policy.id, 'description': 'Angsuran premi armada', 'premium_type': 'installment',
        'amount': 3500000, 'due_date': c.due(2),
    })
    c.condition(73, premium)
    partner = c.get('vendor_partner', 'res.partner', c.company({'name': 'PT Mitra Servis Bali', 'is_company': True}))
    vendor = c.get('vendor', 'fleetone.vendor', c.company({'partner_id': partner.id, 'code': c.code('VEND')}))
    contract = c.get('vendor_contract', 'fleetone.vendor.contract', c.company({
        'name': 'Perawatan Armada Tahunan', 'vendor_id': vendor.id,
        'date_start': c.due(-360), 'date_end': c.due(3), 'service_scope': 'maintenance',
        'contract_value': 120000000,
    }), after=lambda r: r.action_activate())
    c.condition(76, contract)

    contract_type = c.get('operational_contract_type', 'fleetone.contract.type', c.company({
        'name': 'Layanan Angkutan', 'code': c.code('CT'), 'contract_scope': 'operational',
        'require_unit_coverage': False,
    }))
    operational = c.get('operational_contract', 'fleetone.contract', c.company({
        'name': 'Jasa Angkutan Denpasar–Surabaya', 'contract_type_id': contract_type.id,
        'partner_id': partner.id, 'date_start': c.due(-360), 'date_end': c.due(3),
        'commercial_basis': 'fixed',
    }), after=lambda r: r.action_activate())
    c.condition(75, operational)
