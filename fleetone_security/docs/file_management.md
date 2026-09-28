
fleetone_security/
├─ __init__.py
├─ __manifest__.py
├─ README.md
├─ LICENSE
├─ SECURITY.md
├─ CONTRIBUTING.md
├─ setup/
│  └─ hooks.py                         # (opsional) post-init untuk seed data/param
├─ security/
│  ├─ ir.model.access.csv              # ACL untuk semua model di modul ini
│  ├─ fleetone_groups.xml              # Definisi res.groups + kategori group FleetOne
│  ├─ fleetone_rules.xml               # Record rules akses (domain-based)
│  ├─ fleetone_rules_portal.xml        # Record rules untuk portal user
│  ├─ fleetone_rules_public.xml        # (jika perlu) untuk publik/website
│  ├─ res_users_rules.xml              # Aturan pelengkap untuk res.users / multi-company
│  ├─ res_company_rules.xml            # Aturan multi-company (data isolation)
│  └─ ir_module_category.xml           # Kategori menu Security di Apps > Groups
├─ data/
│  ├─ res_groups_category_data.xml     # Kategori “FleetOne Security” di Settings
│  ├─ res_groups_matrix.xml            # Matriks grup per peran (Admin, Manager, Officer, Viewer)
│  ├─ res_config_settings_data.xml     # Default parameter security (2FA, password policy)
│  ├─ ir_cron_access_review.xml        # CRON pengingat review akses berkala
│  ├─ mail_template_security.xml       # Template email: akses dibuat/diubah/ditolak
│  ├─ ir_server_action_guard.xml       # Server actions untuk audit & lockdown cepat
│  └─ ir_property_defaults.xml         # Default property (opsional) terkait batasan akses
├─ models/
│  ├─ __init__.py
│  ├─ security_role.py                 # Model master “fleetone.security.role” (abstraksi peran)
│  ├─ security_role_line.py            # Detail role → groups/rules terlampir
│  ├─ security_audit_log.py            # Log audit (create/update group, rule, sudo, login gagal)
│  ├─ security_access_review.py        # Model & logic review akses berkala
│  ├─ res_users_inherit.py             # Inherit res.users: flags 2FA, force_pwd_change, last_review
│  ├─ res_company_inherit.py           # Inherit company: kebijakan default (2FA mandatory, ip whitelist)
│  ├─ res_partner_inherit.py           # (opsional) flag portal security policy per partner
│  └─ fleet_inherit_security.py        # Hook validasi akses pada model fleet.* (vehicle, vehicle.log)
├─ wizards/
│  ├─ __init__.py
│  ├─ wizard_bulk_assign_role.py       # Wizard assign role/grup ke banyak users
│  ├─ wizard_access_request.py         # Wizard user request akses tambahan (mengalir ke approval)
│  ├─ wizard_access_approve.py         # Wizard approval oleh manager/security admin
│  ├─ wizard_reset_2fa.py              # Wizard reset/mematikan 2FA user (dengan audit log)
│  └─ wizard_lockdown_toggle.py        # Wizard aktif/nonaktif “org lockdown mode”
├─ views/
│  ├─ menu_security.xml                # Menu & action modul Security (Settings > FleetOne Security)
│  ├─ security_role_views.xml          # Form/tree/kanban role & mapping group
│  ├─ security_audit_log_views.xml     # List pivot/graph audit log
│  ├─ security_access_review_views.xml # Form/tree untuk schedule & hasil review
│  ├─ res_users_views_inherit.xml      # Tambahan tab Security (2FA, last review, forced reset)
│  ├─ res_company_views_inherit.xml    # Konfigurasi kebijakan security per company
│  ├─ portal_security_views.xml        # (opsional) pengaturan untuk portal access requests
│  └─ action_windows.xml               # Action window untuk semua model di atas
├─ controllers/
│  ├─ __init__.py
│  └─ portal_security.py               # Endpoint portal utk access request & status (auth=public/portal)
├─ reports/
│  ├─ __init__.py
│  ├─ security_audit_report_templates.xml # QWeb report: export audit log & access matrix
│  └─ security_audit_report_actions.xml   # Ir.actions.report
├─ demo/
│  ├─ demo_users.xml                   # User demo dengan role berbeda (untuk test/staging)
│  ├─ demo_roles.xml                   # Contoh role (Fleet Manager, Maintenance Manager, Driver Portal)
│  └─ demo_requests.xml                # Sample access request & approval flow
├─ tests/
│  ├─ __init__.py
│  ├─ test_access_rules.py             # Unit test domain rules lintas model
│  ├─ test_roles_matrix.py             # Test konsistensi role → groups
│  ├─ test_audit_log.py                # Test log tercatat saat perubahan akses
│  └─ test_portal_rules.py             # Test akses portal minimum
├─ i18n/
│  ├─ fleetone_security.pot
│  └─ id.po
├─ static/
│  ├─ description/
│  │  ├─ icon.png
│  │  └─ index.html                    # Ringkasan fitur modul Security
│  ├─ src/
│  │  └─ scss/
│  │     └─ security.scss              # (opsional) styling UI khusus modul security
│  └─ img/
│     └─ diagrams/
│        └─ access-matrix.png          # Diagram matriks akses (untuk dokumentasi)
└─ doc/
   ├─ ARCHITECTURE.md                  # Arsitektur security FleetOne (role→group→rule)
   ├─ ACCESS_MATRIX.md                 # Tabel peran vs modul (40 modul sinkron)
   ├─ REVIEW_PLAYBOOK.md               # SOP review akses triwulan/bulanan
   └─ API_PORTAL.md                    # Kontrak endpoint portal security (request/approval)

