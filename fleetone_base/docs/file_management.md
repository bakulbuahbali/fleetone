
fleetone_base/
├─ __init__.py
├─ __manifest__.py
├─ README.md
├─ LICENSE
├─ SECURITY.md
├─ requirements.txt
│
├─ security/
│  ├─ ir.model.access.csv
│  ├─ fleetone_security_groups.xml
│  └─ fleetone_record_rules.xml
│
├─ data/
│  ├─ fleetone_sequence.xml
│  ├─ fleetone_mail_templates.xml
│  ├─ fleetone_cron.xml
│  ├─ fleetone_categories.xml              # (optional) master/tag awal
│  └─ fleetone_demo.xml                    # (opsional; hanya saat demo=True)
│
├─ views/
│  ├─ fleetone_menus.xml                   # Root menu “FleetOne” + submenus
│  ├─ res_config_settings_view.xml         # Konfigurasi di Settings
│  ├─ res_company_view.xml
│  ├─ res_partner_view.xml
│  ├─ fleet_vehicle_view_inherit.xml       # Integrasi dengan modul 'fleet'
│  └─ assets.xml                           # JS/CSS (jika dibutuhkan)
│
├─ models/
│  ├─ __init__.py
│  ├─ mixins/
│  │  ├─ __init__.py
│  │  ├─ base_mixin.py                     # name/code, active, notes, company_id
│  │  ├─ sequence_mixin.py                 # auto-numbering helper
│  │  ├─ stage_mixin.py                    # pipeline/stage generic (opsional)
│  │  └─ audit_mixin.py                    # create_uid/date, write_uid/date
│  ├─ res_config_settings.py               # setting kunci FleetOne
│  ├─ res_company_inherit.py               # field konfigurasi pada company
│  ├─ res_partner_inherit.py               # hook partner (driver/vendor/customer)
│  └─ fleet_vehicle_inherit.py             # extend fleet.vehicle: code, tags, etc.
│
├─ wizards/
│  ├─ __init__.py
│  └─ fleetone_global_wizard.py            # placeholder (opsional)
│
├─ report/
│  ├─ __init__.py
│  ├─ paperformat.xml                      # standard paper format (opsional)
│  └─ report_templates.xml                 # jinja/qweb (opsional)
│
├─ controllers/
│  ├─ __init__.py
│  └─ main.py                              # REST/Portal endpoints (opsional)
│
├─ static/
│  ├─ description/
│  │  ├─ index.html                        # halaman deskripsi Apps
│  │  └─ icon.png                          # ikon modul (512x512)
│  ├─ src/
│  │  ├─ js/                               # file JS (opsional)
│  │  └─ scss/                             # file SCSS (opsional)
│  └─ img/                                 # aset gambar umum
│
├─ i18n/
│  ├─ en.po
│  └─ id.po
│
├─ demo/
│  └─ demo_data.xml                        # data demo (opsional)
│
└─ tests/
   ├─ __init__.py
   └─ test_fleetone_base.py                # placeholder unit test
