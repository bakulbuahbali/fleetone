# Historical Source Reference — Non-Authoritative

Retained because the basename does not start with `0`. It is not loaded by the manifest and cannot override the Enterprise Development Guardrail.

fleetone_cost/
├─ __init__.py
├─ __manifest__.py
├─ README.md
├─ LICENSE
├─ security/
│  ├─ ir.model.access.csv
│  ├─ fleetone_cost_security.xml          # groups: user, manager, admin
│  └─ fleetone_cost_record_rules.xml      # contoh: pembatasan biaya per lokasi/department
├─ models/
│  ├─ __init__.py
│  ├─ cost_code.py                        # master Cost Code (fleetone.cost.code)
│  ├─ vehicle_cost.py                     # inherit fleet.vehicle.cost: tambah cost_code_id, dept, location, dsb
│  ├─ cost_dimension.py                   # master dimensi opsional (department/location jika tidak pakai HR/Stock)
│  └─ cost_analytics.py                   # model komputasi/aggregate untuk dashboard & pivot
├─ views/
│  ├─ menu.xml                            # menu FleetOne > Costs
│  ├─ cost_code_views.xml                 # tree/form/search Cost Code
│  ├─ vehicle_cost_views.xml              # inherit form/list/search fleet.vehicle.cost + field baru & smart buttons
│  ├─ analytics_views.xml                 # graph/pivot/kanban analitik biaya
│  └─ res_config_settings_views.xml       # pengaturan default, mapping analitik/akun, kebijakan alokasi
├─ wizard/
│  ├─ __init__.py
│  ├─ cost_allocation_wizard.py           # alokasi biaya ke beberapa unit/dept (meter %, waktu, atau manual)
│  └─ import_cost_wizard.py               # impor biaya dari CSV/PO/Invoice eksternal (hook ke modul lain)
│  └─ views/
│     ├─ cost_allocation_wizard_views.xml
│     └─ import_cost_wizard_views.xml
├─ data/
│  ├─ cost_code_data.xml                  # seed: ACCIDENT, GENERAL REPAIR, PM, ROAD CALL, dll
│  ├─ sequence_data.xml                   # jika perlu penomoran transaksi khusus
│  ├─ mail_template_data.xml              # notifikasi biaya besar/outlier (opsional)
│  └─ ir_cron_data.xml                    # job analitik berkala (recompute KPI)
├─ report/
│  ├─ cost_reports_actions.xml            # actions & paperformat
│  ├─ cost_reports_templates.xml          # QWeb: Cost by Unit, Cost by Cost Code, Cost per km/hour
│  └─ cost_xlsx_reports.py                # jika pakai xlsxwriter untuk export Excel
├─ static/
│  ├─ description/
│  │  ├─ index.html                       # deskripsi modul + screenshot
│  │  └─ icon.png
│  └─ src/
│     └─ scss/fleetone_cost.scss          # styling kecil untuk kanban/graph (opsional)
├─ demo/
│  └─ fleetone_cost_demo.xml              # demo Cost Code & contoh biaya (hanya untuk demo=True)
├─ tests/
│  ├─ __init__.py
│  └─ test_cost_flow.py                   # uji: create cost, alokasi, laporan, akses

