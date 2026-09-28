
fleetone_vendor/
├─ __init__.py
├─ __manifest__.py
├─ README.md
├─ LICENSE
├─ SECURITY.md
├─ requirements.txt
│
├─ models/
│  ├─ __init__.py
│  ├─ vendor.py                  # Extends res.partner (is_vendor), NPWP/Tax, terms, price level, service categories
│  ├─ vendor_service_rating.py   # Model rating vendor per kategori layanan/assembly/cost code
│  ├─ vendor_contract.py         # Kontrak & SLA vendor (periode, KPI, dokumen)
│  ├─ vendor_zip_coverage.py     # Cakupan wilayah/ZIP (untuk “find by ZIP” ala Vendor History)
│  ├─ vendor_price_level.py      # Tabel Price Level (labor rate, parts markup) mirip “Price Code”
│  ├─ vendor_terms.py            # Tabel Terms (net days, potongan), sinkron dgn account.payment.term jika ada
│  ├─ vendor_tax_code.py         # Tabel Tax Code (opsional, mapping ke l10n_* taxes)
│  ├─ vendor_history.py          # Riwayat pekerjaan vendor (link ke RO/WO/PO)
│  └─ mixins/
│     └─ integration_mixin.py    # Helper integrasi ke modul lain FleetOne (repair/PM/fuel, dll.)
│
├─ wizards/
│  ├─ __init__.py
│  ├─ vendor_merge_wizard.py     # Gabung/merge vendor duplikat
│  ├─ vendor_import_wizard.py    # Import master vendor CSV/XLSX
│  └─ vendor_rate_update_wizard.py # Mass update labor rate/markup by price level
│
├─ controllers/
│  ├─ __init__.py
│  └─ portal.py                  # (opsional) portal rating vendor / KPI
│
├─ views/
│  ├─ menus.xml                  # Menu utama & sub-menu
│  ├─ vendor_views.xml           # Form/tree/kanban res.partner (vendor enhancement)
│  ├─ vendor_price_level_views.xml
│  ├─ vendor_terms_views.xml
│  ├─ vendor_tax_code_views.xml
│  ├─ vendor_contract_views.xml
│  ├─ vendor_service_rating_views.xml
│  ├─ vendor_zip_coverage_views.xml
│  ├─ vendor_history_views.xml
│  ├─ wizard_views.xml
│  └─ res_config_settings_views.xml # Konfigurasi global (default price level, rating weights, dsb.)
│
├─ security/
│  ├─ ir.model.access.csv        # Akses per model
│  └─ security.xml               # Groups: User, Manager, Admin
│
├─ data/
│  ├─ vendor_price_level_data.xml  # Seed default A/B/C price levels
│  ├─ vendor_terms_data.xml        # Seed contoh terms (NET 30, NET 45)
│  ├─ vendor_tax_code_data.xml     # Seed contoh tax code / mapping
│  ├─ sequence_data.xml            # Sequence kontrak vendor
│  └─ ir_cron.xml                  # Cron re-calc KPI vendor (bulanan)
│
├─ demo/
│  ├─ vendor_demo.xml            # Sample vendor + coverage ZIP + rating
│  └─ vendor_history_demo.xml    # Sample histori pekerjaan
│
├─ report/
│  ├─ vendor_report_templates.xml # QWeb: kartu vendor, kontrak, rating summary
│  └─ vendor_reports.xml          # action/report XML
│
├─ static/
│  ├─ description/
│  │  ├─ index.html              # Halaman deskripsi app
│  │  └─ icon.png
│  └─ src/
│     └─ scss/vendor.scss
│
├─ i18n/
│  └─ id.po
│
└─ tests/
   ├─ __init__.py
   ├─ test_vendor_flow.py        # CRUD, merge, import, rating, integrasi PO/WO
   └─ test_vendor_zip_search.py  # Cari vendor by ZIP + jarak

