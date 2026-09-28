
# FleetOne Purchase — Human-Friendly File Structure

```text
fleetone_purchase/
├─ __init__.py
├─ __manifest__.py
├─ README.md
├─ SECURITY.md
├─ CHANGELOG.md
├─ LICENSE
├─ CODEX_REPORT.md
├─ FLEETONE_PURCHASE_PRESERVATION_LEDGER.json
├─ models/
│  ├─ __init__.py
│  ├─ common.py                    # purchase role checks + capability tokens
│  ├─ purchase_order.py            # FleetWise PO Issue/lifecycle/navigation
│  ├─ purchase_order_line.py       # FleetOne Part bridge + line immutability
│  ├─ stock_receipt.py             # Receive PO, actual cost, WAC/ledger evidence
│  ├─ supplierinfo.py              # standard Odoo vendor-price FleetOne metadata
│  ├─ purchase_config.py           # company/settings policy
│  ├─ part_extensions.py           # Part purchase smart navigation
│  └─ models.py                    # retained legacy scaffold filename, no-op
├─ wizards/
│  ├─ __init__.py
│  ├─ low_stock_purchase_wizard.py
│  ├─ low_stock_purchase_wizard_views.xml
│  ├─ close_remaining_wizard.py
│  └─ close_remaining_wizard_views.xml
├─ security/
│  ├─ security.xml
│  └─ ir.model.access.csv
├─ data/
│  └─ purchase_sequence_data.xml  # no-op: Odoo PO numbering stays authoritative
├─ views/
│  ├─ purchase_order_views.xml
│  ├─ purchase_receipt_views.xml
│  ├─ purchase_line_analysis_views.xml
│  ├─ supplierinfo_views.xml
│  ├─ purchase_config_views.xml
│  ├─ part_purchase_views.xml
│  ├─ menus.xml
│  ├─ views.xml                    # retained active legacy filename, no-op
│  └─ templates.xml                # retained active legacy filename, no-op
├─ report/
│  ├─ purchase_report_templates.xml
│  └─ purchase_report_actions.xml
├─ demo/
│  └─ demo.xml
├─ controllers/
│  ├─ __init__.py
│  └─ controllers.py              # retained commented scaffold; not imported
├─ tests/
│  ├─ __init__.py
│  ├─ test_purchase_contract.py
│  └─ test_purchase_security_ui.py
├─ scripts/
│  └─ validate_manifest.py
└─ docs/
   ├─ FLEETONE_PURCHASE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md
   ├─ FLEETONE_PURCHASE_ENTERPRISE_COMPLETENESS_MATRIX.md
   ├─ FLEETONE_PURCHASE_FULL_STRUCTURAL_INVENTORY.md
   ├─ FLEETONE_PURCHASE_FEATURE_PRESERVATION_MATRIX.md
   ├─ FLEETONE_PURCHASE_FLEETWISE_PARITY_MATRIX.md
   ├─ FLEETONE_PURCHASE_MODEL_OWNERSHIP.md
   ├─ FLEETONE_PURCHASE_PREDECESSOR_INTEGRATION.md
   ├─ FLEETONE_PURCHASE_UI_UX_MATRIX.md
   ├─ FLEETONE_PURCHASE_CHANGE_LOG.md
   ├─ LEGACY_BACKUP_MIGRATION.md
   ├─ RUNTIME_TESTING.md
   └─ SOURCE_STATIC_VALIDATION.txt
```

The structure is deliberately explicit. Business logic is not hidden behind a generic meta-framework so a maintainer can modify Purchase manually.

