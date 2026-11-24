# Enterprise Development Guardrail — FleetOne AlertOne Bridge

Ditulis sebagai hard gate implementasi, bukan saran. Batas perubahan adalah satu addon baru `fleetone_alertone_bridge`. Codex berperan sebagai pelaksana terbatas terhadap kebutuhan reminder yang disetujui dan source terbaru, bukan mengganti arsitektur/proses bisnis FleetOne.

## Status penerimaan

**Implementasi/source package:** disiapkan untuk pengujian instalasi. **Runtime acceptance:** belum disahkan karena registry Odoo/PostgreSQL, browser dan SMTP target tidak tersedia pada lingkungan pembuatan. Tidak ada pengujian runtime yang ditandai PASS tanpa pelaksanaan.

Empat kebutuhan tanpa owner source sengaja diblokir. Ini bukan implementasi semu: Loan, pembayaran gaji, deadline RMA dan kalender fiskal membutuhkan objek sumber yang belum ada pada baseline. Addon tidak boleh mengarang transaksi atau menyatakan kebutuhan tersebut sudah aktif.

## Hard Gate 0 — Project Identity Preflight

- Produk: FleetOne; integrasi tujuan: AlertOne 19.0.1.0.6; platform: Odoo 19 CE.
- Source baseline: fleetone(20261101-100910).md.
- Specification baseline: FleetOne_AlertOne_Daftar_Reminder_dan_Rencana_Integrasi_v1.md, dibaca lengkap.
- Paket: hanya `fleetone_alertone_bridge` 19.0.1.0.0.
- Dilarang mencampur implementasi QueryOne, ManufactureOne, ClinicOne, OneHR atau source lama sebagai pengganti baseline.
- Hash baseline dan inventaris tersedia pada STATIC_VALIDATION.json dan STRUCTURAL_INVENTORY.

## Hard Gate 1 — Codex Bukan Architect

- Implementasikan penghubung yang disetujui: daftar 116 reminder, Digital Inspections, serta pemantauan kesehatan integrasi.
- Infrastruktur catalogue/binding/episode/run adalah detail implementasi bridge, bukan model bisnis pengganti.
- Jangan membuat loan/accounting/payroll-payment/RMA/fiscal owner baru untuk menutupi ketiadaan sumber.
- Scope baru harus dinyatakan sebelum pengembangan berikutnya; tidak boleh diam-diam menambah proses bisnis.

## Hard Gate 2 — Existing Function Preservation

- Tidak mengganti source folder addon lama.
- Tidak mengubah Trip state, Meter evidence, inspeksi, Tickler review, RO, inventory, license, warranty atau settlement.
- Acknowledge/Snooze/Dismiss/Resolve alert tidak menulis source transaksi.
- Core AlertOne tetap menjadi pemilik lifecycle, delivery, reminders, escalation dan audit notifikasi.
- Extension mengunci provenance/routing bridge dan membatasi recipient/assignment; alert native di luar bridge mempertahankan jalur lama.

## Hard Gate 3 — Enterprise Completeness, Bukan Sekadar Test Pass

Kesiapan memerlukan source contract, company scope, evaluator, assignee, recipients, channels, selector, threshold, dedup, resolution, error isolation, audit, observability, navigasi dan dokumentasi. Keberhasilan parse Python/XML saja tidak cukup.

Cakupan lengkap tercatat pada COVERAGE_MATRIX.md: 125 entri; 121 definisi konkret; 4 source gap; ketergantungan native/optional ditandai. Perusahaan tetap harus menyiapkan master dan konfigurasi actual sebelum aktivasi.

## Hard Gate 4 — Full Structural Inventory

Semua model, field, method action, file, inherit, menu, search/list/form, ACL dan relasi dicatat pada STRUCTURAL_INVENTORY.json/md. Source contracts per reminder ada pada SOURCE_CONTRACT_REPORT.json. Tidak boleh ada import, manifest file, button method atau XML reference yang mengarah ke target hilang.

Regresi kesalahan Dashboard sebelumnya—import menuju file yang tidak ada—dicegah oleh pemeriksaan closure import relatif pada paket baru.

## Hard Gate 5 — Human-Friendly Coding Structure

- Pisahkan field/invariant (`binding.py`), kontrak (`binding_contract.py`), workflow (`binding_actions.py`), scanning (`runner.py`) dan episode (`episode_engine.py`).
- Adapter read-only dipisahkan dari scheduler dan API AlertOne.
- Parameter perusahaan ada di model binding, bukan angka tersebar pada kode bisnis.
- Katalog declarative JSON dapat direview per kode kebutuhan; tidak ada eval bebas atau script user.

## Hard Gate 6 — Professional Form Design

Header actions, statusbar, smart buttons, company/responsibility sections, notebook, source-gap ribbon, validation message, readonly states dan navigasi harus nyata. Posisi tombol tidak boleh menjadi satu-satunya proteksi.

## Hard Gate 7 — UI/UX Matrix per Model

Lihat matriks pada STRUCTURAL_INVENTORY.md. Semua model persisten mempunyai list/form/search. Wizard mempunyai form/search dan daftar katalog terpilih. Abstract evidence mixin tidak memiliki tabel/layar sendiri; hanya menegakkan invariant backend.

## Hard Gate 8 — Search View Wajib

Catalogue: code/category/model/priority/gap. Binding: company/category/state/owner/errors. Episode: source/binding/company/active/critical. Run: binding/company/mode/errors. Run detail: result/source/errors. Wizard: company search. Model source dan AlertOne menggunakan search native yang dipertahankan.

## Hard Gate 9 — Enterprise List Quality

List memuat identitas, company, state/status, PIC, waktu evaluasi/sukses, counts dan error decoration sesuai model. Kolom teknis opsional tidak menghalangi aktivitas utama. Row buttons dan One2many source navigation harus menunjuk action nyata.

## Hard Gate 10 — Security Tidak Boleh Dikalahkan UI

- Manager actions diverifikasi pada server; Viewer tidak dapat mengaktifkan binding melalui RPC.
- Company boundary menggunakan global record rules untuk model bridge yang menyimpan company.
- Source dibaca sebagai evaluator, dengan allowed_company_ids tunggal; tidak ada generic source sudo untuk keputusan bisnis.
- Capability internal menggunakan object identity, bukan boolean/context string yang dapat dipalsukan JSON.
- Source identity alert, episode/audit dan state binding tidak dapat diganti melalui import/write biasa.
- Assignment/escalation user/team harus mempunyai akses sumber. Penerima diperiksa kembali pada delivery; akses Open Source diperiksa oleh owner.
- Sudo terbatas untuk bridge-owned evidence/AlertOne projection serta pengecekan existence/company pada reconciliation.
- Histori notifikasi tetap mengikuti scope core AlertOne; bridge tidak menghapus ulang histori/email yang sudah sah dikirim.

## Hard Gate 11 — Database Identifier & ORM Naming Safety

Nama model/table, FK, relation dan constraint pendek dan eksplisit. Tidak membentuk identifier dari judul bisnis, nomor polisi atau input user. Semua Many2many menggunakan nama relation/column eksplisit. Keunikan: catalogue code; company+catalogue; binding+source model+source ID. AlertOne dedup key global diberi namespace binding/episode/generation/revision/stage.

## Hard Gate 12 — Human-Friendly Code Style

Format Python konsisten, method bernama sesuai tanggung jawab, policy helpers kecil, struktur file dipisahkan, type/field/config contract eksplisit. Tidak menggunakan one-line business state machines atau source mutations tersembunyi. Library formatter tidak menjadi dependency runtime addon.

## Hard Gate 13 — Comments yang Berguna

Komentar menjelaskan alasan concurrency lock, source ACL, snapshot, timestamp proxy, reconciliation, unknown due state dan perlindungan transaksi. Tidak boleh mengklaim PASS runtime atau compliance hanya lewat komentar.

## Hard Gate 14 — Codex Retry Limit

Maksimum dua corrective passes untuk failure class yang sama. Jika tetap gagal, tandai BLOCKED dan laporkan bukti; jangan mengubah requirement, melemahkan validasi atau mengulang tanpa batas. Pengujian runtime di lingkungan target tidak dijalankan dari sini, sehingga retry runtime = 0. Bukti pemeriksaan statis dan policy tercatat terpisah dari 22 tes ORM yang disediakan tetapi belum dieksekusi.

Batas pekerjaan ini berbeda dari interval scheduler produksi. Scheduler sendiri tetap bounded: maksimum 20 binding per invocation, 100 source candidates dan 100 episode rechecks per binding, dengan cursor serta error evidence.

## Hard Gate 15 — Enterprise Completeness Matrix

Deployment acceptance harus membuktikan:

| Area | Bukti implementasi | Bukti runtime yang wajib |
|---|---|---|
| Source coverage | 125 katalog, kontrak dan gap eksplisit | Validate pada registry sebenarnya |
| Workflow | Draft/Validated/Active/Paused; controlled actions | User Manager dan Viewer nyata |
| Notifications | API native, recipients/channels, reminder/escalation | Popup, mail activity, SMTP dan snooze/escalation |
| Idempotency | Episode/generation/revision, namespace key, lock | Repeated run, concurrency, stage oscillation |
| Resolution | Reconcile source after scope/state changes | Renewal, paid, verified, archive/delete/company move |
| Security | ACL, global company rules, capability, source checks | Cross-company, direct RPC, recipient changes |
| Operations | Cursor, partial/errors, health conditions | Cron backlog, failed data source, delivery failures |
| Preservation | No upstream replacement; owner writes absent | Trip/RO/Meter/Inspection regression UAT |

**Dilarang menyatakan seluruh hard gate runtime sudah PASS sebelum UAT_ID.md dan pengujian ORM pada database uji diselesaikan.**
