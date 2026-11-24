fleetone_component/
├── __init__.py
├── __manifest__.py
├── README.md
├── LICENSE
├── SECURITY.md
├── requirements.txt
├── **models/**
│   ├── __init__.py
│   ├── component_category.py          # Kategori komponen (Engine, Transmission, Axle, Electrical, dll.)
│   ├── component_brand.py             # Merek pabrikan komponen (Cummins, Allison, ZF, dll.)
│   ├── component_model.py             # Model/tipe komponen (mis. "ISX15 500HP", "Allison 4500")
│   ├── component_template.py          # Master template komponen (kode, spesifikasi, interval PM dasar)
│   ├── component_registry.py          # Registry unit komponen individual (serial number, warranty, status)
│   ├── component_event.py             # Log event komponen (install, replace, overhaul, recall, failure)
│   ├── component_warranty.py          # Syarat garansi (masa, batas meter/date, vendor/manufacturer)
│   ├── component_meter.py             # Dukungan meter lain (hours/fuel/other) untuk komponen
│   ├── component_attachment.py        # Dokumen PDF/foto untuk komponen (manual, sertifikat, dsb.)
│   ├── fleet_vehicle_inherit.py       # Inherit fleet.vehicle: relasi O2M komponen terpasang + ringkasan
│   ├── stock_move_inherit.py          # (opsional) link ke inventory bila pakai spare part khusus komponen
│   ├── maintenance_request_inherit.py # (opsional) auto-suggest PM berdasarkan jadwal komponen
│   └── res_config_settings.py         # Konfigurasi modul (reminder sebelum garansi habis, kode sequence)
├── **security/**
│   ├── ir.model.access.csv
│   └── fleetone_component_security.xml  # Groups: User, Manager, Auditor, Installer
├── **data/**
│   ├── sequence_data.xml               # Sequence untuk COM-xxxxx, REPL-xxxxx (replacement ticket), dll.
│   ├── component_category_data.xml     # Seed kategori umum (Engine, Transmission, Differential, Tires, …)
│   ├── mail_activity_types.xml         # Activity jenis “Warranty Expiry”, “Recall Check”, dsb.
│   ├── record_rules.xml
│   ├── res_groups_data.xml
│   └── ir_cron_data.xml                # Cron cek garansi/jadwal PM komponen & membuat aktivitas/alert
├── views/
│   ├── menus.xml                       # Menu utama: FleetOne / Components
│   ├── component_category_views.xml
│   ├── component_brand_views.xml
│   ├── component_model_views.xml
│   ├── component_template_views.xml    # Form/tree/kanban + smart buttons (Registry, Attachments, PM)
│   ├── component_registry_views.xml    # Unit component: serial, install/remove, warranty, meter, status
│   ├── component_event_views.xml       # Timeline event komponen (install, replace, overhaul)
│   ├── component_warranty_views.xml
│   ├── component_attachment_views.xml
│   ├── component_meter_views.xml
│   ├── fleet_vehicle_inherit_views.xml # Tab "Components" di fleet.vehicle + quick actions
│   ├── search_views.xml                # Search/pivot/graph untuk failure rate, MTBF, biaya per component
│   └── dashboards.xml                  # (ringan) dashboard komponen (card KPI & graph)
├── wizards/
│   ├── __init__.py
│   ├── wizard_component_install.py     # Pasang komponen ke unit (set mulai meter & start warranty)
│   ├── wizard_component_replace.py     # Ganti komponen: close old, open new, copy attributes/garansi
│   ├── wizard_component_bulk_import.py # Import master/registry dari CSV/Excel
│   └── wizard_component_recall.py      # Seleksi unit by brand/model -> generate RO/Tickler/Alert recall
├── report/
│   ├── __init__.py
│   ├── component_registry_reports.xml  # QWeb action/report: daftar komponen terpasang per unit
│   ├── component_cost_reports.xml      # Biaya per komponen (parts+labor), tren, MTBF, failure pattern
│   └── templates/
│       ├── component_registry_qweb.xml
│       └── component_cost_qweb.xml
├── static/
│   ├── description/
│   │   ├── index.html                  # Deskripsi fitur, screen, integrasi
│   │   └── banner.png
│   └── src/
│       └── css/component.css
├── demo/
│   ├── component_demo.xml              # Demo template, brand/model, registry sample, events
│   └── vehicle_with_components.xml     # Unit demo dengan komponen terpasang + riwayat replacement
├── i18n/
│   └── id.po
├── tests/
│   ├── __init__.py
│   ├── test_component_install.py
│   ├── test_component_replace.py
│   └── test_warranty_alerts.py
└── docs/
    ├── ARCHITECTURE.md                 # Diagram model & flow install/replace
    ├── INTEGRATIONS.md                 # Titik integrasi ke modul FleetOne lain
    └── API.md                          # Fields, onchanges, constraints, hooks




