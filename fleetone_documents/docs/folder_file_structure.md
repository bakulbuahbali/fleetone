fleetone_documents/
├── __init__.py
├── __manifest__.py
├── README.md
├── LICENSE
├── SECURITY.md
│
├── security/
│   ├── ir.model.access.csv
│   └── fleetone_documents_security.xml         # record rules per role & per object (unit/driver/RO)
│
├── models/
│   ├── __init__.py
│   ├── document_mixin.py                       # Mixin: common fields (doc_no, doc_type, partner, tags, expire, state)
│   ├── document.py                             # fleetone.document (header + chatter + attachment smart button)
│   ├── document_line.py                        # lines: multiple files/versions (link ke ir.attachment)
│   ├── document_tag.py                         # tagging/kategori
│   ├── document_type.py                        # master tipe (e.g. Registration, Insurance, Permit, Invoice, Photo, PDF)
│   ├── res_company_inherit.py                  # default storage rules/retention
│   ├── fleet_vehicle_inherit.py                # smart button “Documents”, computed counts, onchanges
│   ├── hr_employee_inherit.py                  # driver/employee documents
│   ├── repair_order_inherit.py                 # integrasi RO (jika modul RO FleetOne ada)
│   ├── stock_picking_inherit.py                # (opsional) lampirkan BAST/DO/GRN
│   └── mail_activity_inherit.py                # SLA & reminder kedaluwarsa dokumen
│
├── wizards/
│   ├── __init__.py
│   ├── wizard_document_upload.py               # upload multi-file → buat ir.attachment + line
│   ├── wizard_document_link_existing.py        # link attachment yang sudah ada
│   └── wizard_document_move_reassign.py        # pindah dokumen antar unit/driver/RO
│
├── views/
│   ├── menus.xml                               # menu root “Documents” + submenu master & laporan
│   ├── document_views.xml                      # tree/form/kanban/search + smart buttons + chatter
│   ├── document_line_views.xml
│   ├── document_tag_views.xml
│   ├── document_type_views.xml
│   ├── wizard_views.xml                        # views untuk wizard upload/link/move
│   ├── fleet_vehicle_views_inherit.xml         # tab/smart button “Documents” di kendaraan
│   ├── hr_employee_views_inherit.xml           # tab/smart button “Documents” di driver
│   ├── repair_order_views_inherit.xml          # tab “PDF Files / Documents” di RO
│   └── stock_picking_views_inherit.xml         # (opsional) tab dokumen di picking
│
├── data/
│   ├── document_type_data.xml                  # seed tipe dokumen umum (Registration, Insurance, Permit, Photo, Invoice)
│   ├── ir_sequence_data.xml                    # sequence DOC-00001
│   ├── mail_activity_type_data.xml             # activity jenis “Dokumen Kedaluwarsa”
│   └── ir_cron_data.xml                        # scheduler: cek kedaluwarsa → create activities & alerts
│
├── report/
│   ├── document_report_templates.xml           # qweb untuk cover sheet / daftar dokumen per unit
│   └── document_reports.xml
│
├── controllers/
│   ├── __init__.py
│   └── portal.py                               # (opsional) portal: download/lihat dokumen untuk mitra terotorisasi
│
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html                          # deskripsi modul + screenshot
│   ├── img/
│   │   └── doc_placeholders.svg
│   └── src/
│       └── scss/fleetone_documents.scss
│
├── tests/
│   ├── __init__.py
│   └── test_documents_flow.py                  # buat dok, upload, link ke unit/driver/RO, reminder expire
│
└── demo/
    └── documents_demo.xml                      # contoh: STNK, asuransi, permit, foto insiden per unit

