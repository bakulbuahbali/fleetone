# Workflow, Penanggung Jawab dan User Guide Presentasi FleetOne Reminder

Versi 19.0.1.0.1 — 2 November 2026 — Odoo 19 CE.

## 1. Tujuan dan cara kerja

Tujuannya adalah memperagakan hubungan antara data operasional dan reminder. Contohnya, SIM memiliki masa berlaku, pekerjaan PM menghitung jadwal berikutnya, inspeksi yang gagal menghasilkan temuan, dan polis mempunyai jadwal premi. Alert kemudian dibuat oleh evaluator bridge yang membaca sumber tersebut.

Urutannya: QueryOne memanggil handler terdaftar → ORM membuat master/transaksi → aksi pemilik domain dijalankan → binding dibatasi pada ID sumber presentasi → Validate → Preview kondisi → Activate → Evaluate → AlertOne Inbox dan delivery.

Paket tidak menambahkan rancangan bisnis baru, tidak menyelesaikan servis, tidak menyatakan pembayaran sudah dilakukan, tidak memposting invoice fiktif, dan tidak melonggarkan proteksi owner. Data adalah contoh sintetis untuk presentasi, bukan rekomendasi interval teknis atau dokumen legal.

## 2. Isi paket dan cakupan

| Isi | Fungsi |
|---|---|
| `fleetone_queryone_presentation` | Addon lengkap untuk memasang query dan handler |
| `sql/00_company.sql` | Menemukan ID company |
| `sql/90_catalogue.sql` | Melihat semua katalog dan status binding company |
| `sql/91_alerts.sql` | Memeriksa alert FleetOne yang belum selesai |
| `sql/92_delivery.sql` | Memeriksa bukti In-App/Popup dan error delivery |
| `sql/93_evaluations.sql` | Memeriksa hasil evaluator |
| `sql/94_owned_records.sql` | Melihat identitas sumber yang dimiliki paket |
| `docs/COVERAGE_MATRIX_ID.md` | Seluruh 125 kondisi dengan status cakupan eksplisit |
| `docs/ENTERPRISE_GUARDRAIL_ID.md` | Hard Gate 0–15 dan bukti/status pekerjaan |
| `docs/UAT_ID.md` | Pengujian langsung yang perlu dilakukan di Odoo |

Ada 50 kondisi dengan resep, 71 kondisi tanpa resep insert, dan empat Source Gap. Angka 125 adalah jumlah katalog, bukan jumlah transaksi yang dijamin sudah terisi. Status `RECIPE_INCLUDED` menunjukkan source tersedia dalam paket; hasil runtime ditentukan saat Execute dan harus diperiksa.

## 3. Job description

| Peran | Tugas | Hasil |
|---|---|---|
| Administrator presentasi | Memasang addon, memilih company, memberi role, meninjau dan menyetujui query | Query Approved, environment Development |
| Fleet administrator | Memeriksa Unit ID, tahap Register, lifecycle In Service dan meter | Unit yang dapat ditelusuri |
| Compliance/legal officer | Menjelaskan masa berlaku SIM, STNK, KIR, sertifikasi | Kondisi approaching/due yang dapat dibuka sumbernya |
| Maintenance supervisor | Menjelaskan fluid, PM, temuan dan batas servis | Reminder yang berasal dari jadwal pemilik domain |
| Inspector | Menjelaskan checklist gagal dan Safety Hold | Temuan kritis yang tetap memblokir keberangkatan |
| Finance/contract administrator | Menjelaskan premi dan perpanjangan kontrak | Reminder kewajiban, bukan bukti pembayaran |
| Penerima alert | Acknowledge, Snooze, membuka sumber, menindaklanjuti | Histori tindakan AlertOne |

Secara default pelaksana query juga menjadi evaluator, PIC dan penerima. Ini membuat presentasi dapat dijalankan oleh satu orang. Untuk memperagakan pembagian tugas antaruser, ubah binding milik paket melalui Pause → ubah evaluator/PIC/penerima → Validate → Preview → Activate. User penerima wajib mempunyai akses baca sumber, bukan hanya akses menu AlertOne.

## 4. Instalasi

Ekstrak ZIP. Copy hanya folder `fleetone_queryone_presentation` ke `D:\projects\fleetone` sehingga file manifest ada di `D:\projects\fleetone\fleetone_queryone_presentation\__manifest__.py`.

Pastikan `addons_path` Odoo sudah mencakup `D:\projects\fleetone`. Restart service Odoo. Buka Apps, aktifkan developer mode bila Update Apps List belum terlihat, pilih Update Apps List, hapus filter Apps bila perlu, cari **FleetOne QueryOne Presentation**, kemudian Install.

Alternatif CLI PowerShell untuk instalasi pertama, sesudah service Odoo dihentikan:

```powershell
& 'C:\Program Files\Odoo 19.0.20251214\python\python.exe' `
  'C:\Program Files\Odoo 19.0.20251214\server\odoo-bin' `
  -c 'C:\Program Files\Odoo 19.0.20251214\server\odoo.conf' `
  -d 'eam19a' -i 'fleetone_queryone_presentation' --stop-after-init --no-http
```

Gunakan path Python, odoo-bin, konfigurasi dan database yang benar di komputer Anda. Untuk upgrade addon ini pada rilis berikutnya, ganti `-i` menjadi `-u`. Jalankan kembali service setelah perintah selesai tanpa error. Perintah ini langsung memanggil Python sehingga tidak memerlukan file PowerShell .ps1.

[NOTE SCREENSHOT P01: Apps menampilkan addon FleetOne QueryOne Presentation Installed.]

## 5. Konfigurasi akses dan environment

Buka **Home → Settings → Users & Companies → Users**, pilih user presentasi. User memerlukan Administration/Settings, QueryOne Administrator dan Operator, FleetOne Manager, Driver Manager, Meter Manager, serta FleetOne AlertOne Bridge Manager. Untuk masing-masing profil, hak domain diperiksa sebelum data dibuat:

| Profil | Role tambahan |
|---|---|
| 02 Legal | License/Certification Officer dan Vehicle License Officer |
| 03 Fluid | Fluid Manager |
| 04 PM | PM Manager |
| 05 Inspection | Trip Manager, Tickler Manager, PM User |
| 06 Commercial | Insurance Manager, Contract Manager; FleetOne Manager juga digunakan master vendor |
| 07 Operations | Trip User, Tickler User, PM User, Repair User, Tool Inventory User, Compliance Manager, Payroll Time User, Tracker Manager |
| 08 Tire | Tire Manager |

Hak source lain seperti HR Employee/Contacts tetap mengikuti ACL Odoo. Addon tidak memberikan role kepada user otomatis. Jika source menolak akses, selesaikan role yang disebutkan sebelum menjalankan ulang profil tersebut.

Buka **Home → QueryOne → Configuration → Settings**. Pilih Environment = **Development**, simpan. Raw SQL Write tidak diperlukan. Buka **Configuration → Execution Policies** dan pastikan kebijakan **Development — Registered Handler** aktif. Source QueryOne Anda menyediakan policy tersebut dengan konfirmasi dan approval.

Buka selector company di bagian atas Odoo, pilih company yang memang digunakan untuk presentasi. Handler memakai company aktif itu; parameter batch tidak dapat mengganti company. Tidak ada hard-code company ID 1 atau 21 pada insert.

Jika company sudah memiliki binding untuk kode yang sama dan binding itu bukan milik paket, Execute berhenti dengan pesan konflik. Gunakan company development khusus yang belum memiliki binding tersebut. Paket tidak mengambil alih atau mengubah binding yang Anda konfigurasi sebelumnya.

[NOTE SCREENSHOT P02: QueryOne Settings dengan Environment Development.]

## 6. Cara menjalankan query — contoh lengkap

Buka **Home → QueryOne → Workspace → FleetOne Presentasi**. Akan terlihat 8 query insert dan 6 query pemeriksaan. Pilih **01 — Unit, Pengemudi dan Meter**.

1. Periksa Execution Mode = Registered Handler dan Handler Code = `fleetone.presentation.foundation`.
2. Tekan **Validate**, lalu **Approve**. Konfigurasi harus berstatus Approved sebelum dapat dijalankan.
3. Tekan **Preview**, isi Batch Presentasi = `KLIEN01`, lanjutkan Preview. Tahap ini memeriksa akses/environment/format parameter tanpa membuat data. Ini belum menguji seluruh transaksi ORM.
4. Kembali ke query, tekan **Execute**, isi batch yang sama, tekan **Continue**.
5. Pada dialog Database Write Confirmation, baca ringkasan, centang acknowledgment. Jika dialog meminta frasa, isi `EXECUTE`. Tekan **Execute**.
6. Periksa hasil dan Execution History. Jangan lanjut ke presentasi bila eksekusi gagal.

Lakukan pola yang sama untuk query 02–08. Setiap profil mempunyai foundation sendiri yang idempotent; Anda boleh langsung memilih profil yang diperlukan. Untuk mencoba seluruh paket, jalankan 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08.

**Batch sama** memakai kembali master dan transaksi yang telah berhasil dibuat. Callback aktivasi/posting hanya berjalan pada record yang baru dibuat. Data yang Anda ubah manual tidak ditimpa menjadi kondisi awal. **Batch berbeda** menghasilkan unit/identitas baru dan menambah ID sumber pada binding milik paket; tidak mengubah sumber existing menjadi fixture. Untuk persiapan presentasi di hari lain, gunakan batch baru, misalnya `KLIEN02`. Company yang sama tetap mempunyai satu binding per kode katalog.

[NOTE SCREENSHOT P03: Query Approved dan parameter batch.]

## 7. Query 01 — Unit, driver dan meter

Contoh input yang dibuat:

| Model | Nilai |
|---|---|
| Vehicle brand/model | Nusantara Mobility / Logistics 500 |
| fleet.vehicle | Unit ID berupa kode `P` + 10 karakter, nomor polisi DK … FP, company aktif |
| Tahap/lifecycle | Register → In Service melalui wizard governance, dengan alasan dan referensi onboarding |
| hr.employee | I Made Surya Pratama |
| fleetone.driver | I Made Surya Pratama, is_driver=True, Active melalui action |
| fleetone.meter.rule | Khusus unit latihan, backdate maksimal 365 hari, kenaikan tetap monoton |
| fleetone.vehicle.meter | Primary Odometer, kilometers |
| Meter opening | 125.587 km, 200 hari sebelum eksekusi |
| Meter current | 134.950 km, sekitar enam jam sebelum eksekusi |

Meter yang otomatis diprovision oleh owner kendaraan dipakai kembali; paket tidak membuat primary meter kedua. Opening dan current diposting melalui action Meter. Selisih kumulatif contoh = 9.363 km. Rule khusus unit ini tidak mengubah rule company/unit lain.

Profil 01 belum dimaksudkan menghasilkan alert; ia membuat sumber pendukung untuk profil berikutnya. Nama/ID aktual dapat dilihat melalui query 94 dan output source pada profil terkait.

## 8. Query 02 — Legalitas

| Reminder | Contoh sumber | Masa berlaku relatif saat eksekusi |
|---|---|---|
| FO-RMD-001 | SIM B II Umum — I Made Surya Pratama | H+3 |
| FO-RMD-002 | Defensive Driving | H+15 |
| FO-RMD-005 | STNK unit | H+3 |
| FO-RMD-006 | Pajak Tahunan unit | H+15 |
| FO-RMD-007 | KIR unit | Hari ini |
| FO-RMD-008 | Izin Operasi | H+5 |

Masing-masing license unit memiliki License Type tersendiri. Attachment teks diberi label bukti pelatihan, bukan dokumen resmi. Aktivasi menggunakan action resmi setelah bukti ditambahkan. Contoh jika dijalankan 2 November 2026: SIM berakhir 5 November; sertifikasi berakhir 17 November; KIR berakhir 2 November.

Binding menggunakan lead 30 hari dan soon 7 hari. Tanggal contoh masuk ke jendela reminder. Date-only Due berlaku pada hari jatuh tempo sesuai basis waktu bridge; Overdue berlaku hari berikutnya. Severity AlertOne mengikuti pemetaan bridge; lihat output query, jangan menyamakan nama severity dengan seluruh label domain.

Untuk menunjukkan: buka **Home → AlertOne → My Alerts**, cari `FO-RMD-001`, buka alert, tekan **Open Source**. User diarahkan ke form SIM yang benar, dengan driver dan expiry date yang dapat diperiksa.

## 9. Query 03 — Fluid

Paket membuat Category → Type → Specification → Product → Requirement → Fluid Ticket. Ada sembilan titik servis:

| Titik | Specification contoh | Qty | Harga satuan | Baseline biaya | Next due |
|---|---|---:|---:|---:|---|
| Engine Oil | 15W-40 API CK-4 | 6 L | 110.000 | 660.000 | H+3 |
| Differential Oil | 80W-90 API GL-5 | 8 L | 125.000 | 1.000.000 | H−1 |
| Transmission Oil | ATF Operating Specification | 7 L | 145.000 | 1.015.000 | Hari ini |
| Final Drive Oil | 85W-140 API GL-5 | 4 L | 130.000 | 520.000 | H+3 |
| Hydraulic Oil | ISO VG 46 | 20 L | 65.000 | 1.300.000 | H+15 |
| Brake Fluid | DOT 4 | 1 L | 95.000 | 95.000 | H+3 |
| Coolant | Long Life Coolant 50:50 | 10 L | 55.000 | 550.000 | Hari ini |
| Power Steering Fluid | OEM Power Steering Specification | 2 L | 115.000 | 230.000 | H+3 |
| Greasing | NLGI 2 EP | 0,5 kg | 80.000/kg | 40.000 | H−1 |

Semua angka adalah contoh. Besaran biaya ditampilkan dalam currency company; jika company bukan IDR, angka tersebut bukan otomatis rupiah. Skenario tidak membebani stok: Inventory Mode = External. Cost di Fluid Ticket tetap dihitung owner; tabel di atas belum memasukkan filter, labor, pajak atau biaya lain.

Kebijakan contoh interval kalender 180 hari. Tanggal penggantian sebelumnya dihitung mundur agar Next Due sesuai tabel. Ticket diposting dengan meter 125.587; snapshot policy dan Next Due dihitung saat posting. **Status tidak ditulis manual.**

Untuk Engine Oil, paket juga memasang interval 10.000 km jika setting Post Fluid Meter Evidence pada company aktif. Target jarak = 135.587 km; current = 134.950 km; sisa = **637 km**. Jika setting itu tidak aktif, Engine Oil memakai trigger kalender saja. Paket tidak mengubah setting company diam-diam. Due akhir mengikuti trigger yang lebih dahulu pada owner Fluid.

Ada dua contoh tambahan: Greasing Auxiliary tanpa baseline (FO-RMD-024) dan draft top-up lima hari yang belum diposting (FO-RMD-023). Contoh tanpa baseline tidak disamarkan menjadi service yang sudah pernah dilakukan.

Buka alert FO-RMD-013 → Open Source untuk melihat Requirement, policy, baseline penggantian, tanggal berikutnya dan remaining distance bila berlaku. Dari Requirement, gunakan navigasi histori/transaction yang sudah ada untuk membuka Ticket Posted.

[NOTE SCREENSHOT P04: Requirement Engine Oil dan Ticket Posted beserta snapshot.]

## 10. Query 04 — PM

Dibuat tujuh schedule: PM Berkala, Oil Filter, Fuel Filter, Air Filter, Timing Belt, Brake Pad, Tire Rotation. Setiap schedule mempunyai Repair Code tersendiri, interval 180 hari dan 10.000 unit distance dengan kendaraan contoh menggunakan kilometer.

Input histori: Last Service Date = H−181, Last Service = 115.587 km, History Confirmed = True. Current 134.950 km; target 125.587 km telah terlampaui. PM owner menghitung `due_status`; paket tidak menulis Next Due atau Due Status secara langsung.

FO-RMD-029 hanya melihat baris PM umum. FO-RMD-030…035 memakai masing-masing Repair Code. Dengan demikian binding umum tidak menelan kategori spesifik. FO-RMD-037 menunjukkan schedule due tanpa RO tindak lanjut. Satu schedule review tambahan tanpa History Confirmed menghasilkan FO-RMD-036.

Saat presentasi, buka alert, Open Source, lalu tunjukkan histori service, policy dan jadwal berikutnya. Reminder tidak berarti pekerjaan otomatis selesai; penugasan/RO dan completion tetap mengikuti proses maintenance.

## 11. Query 05 — Digital Inspections

Sumber yang dibuat:

- Checklist kritis sistem rem, Fail, komentar kerusakan, confirmation aktif, lalu **Post** melalui action Inspection. Owner membuat Tickler kritis dan Safety Hold; ini menghasilkan FO-RMD-118.
- Checklist nonkritis, Fail, diposting, lalu finding direview melalui wizard **Defer**, tanggal H+3 dan alasan. Ini menghasilkan FO-RMD-120 Upcoming.
- Plan harian dibuat dengan due dua hari lalu, lalu **Generate**. Task Pending yang tanggalnya masuk jendela menghasilkan FO-RMD-117.
- Plan mingguan kedua sengaja belum digenerate dan Next Due tiga hari lalu, untuk FO-RMD-123. Cron owner dapat segera menormalkan kondisi ini pada eksekusi berikutnya; tunjukkan sesaat setelah Execute jika ingin melihat kondisi tersebut.
- Inspection Draft lima hari lalu untuk FO-RMD-121.

Kritis dan nonkritis menggunakan template serta inspection berbeda. Tidak ada penulisan langsung ke `di_finding`, `di_critical`, state Posted, atau bukti selesai perbaikan. Safety Hold tetap merupakan proteksi nyata, sehingga unit contoh tidak boleh dipakai untuk membuktikan keberangkatan lolos setelah finding kritis dibuat.

Buka **Home → AlertOne → Critical Alerts**, cari FO-RMD-118 → Open Source. Tunjukkan finding dan statusnya. Jangan menekan Verified hanya untuk menghilangkan warning: source mensyaratkan bukti perbaikan dan reinspection sesuai kebijakan.

FO-RMD-119 dan FO-RMD-122 belum diberi resep dalam paket ini. Tidak ada backdate `write_date` untuk membuat histori palsu.

[NOTE SCREENSHOT P05: Checklist Fail, finding kritis dan alert sumber.]

## 12. Query 06 — Asuransi dan kontrak

| Sumber | Contoh input | Reminder |
|---|---|---|
| Polis | PT Proteksi Armada Nusantara, akhir H+3, Unit Coverage 650.000.000 | 071 |
| Coverage | Comprehensive Fleet, expiry H+1, limit 650.000.000 | 072 |
| Premium | Installment, 3.500.000, due H+2, belum paid | 073 |
| Vendor contract | PT Mitra Servis Bali, Perawatan Armada Tahunan, nilai 120.000.000, akhir H+3 | 076 |
| Operational contract | Jasa Angkutan Denpasar–Surabaya, akhir H+3 | 075 |

Polis diaktifkan hanya setelah Unit dan Coverage ditambahkan. Premi belum dibayar; alert tidak menulis paid=True. Kontrak diaktifkan lewat action pemilik model. Coverage unit pada polis dapat dibuka dari source.

FO-RMD-073 adalah pembayaran premi, bukan cicilan pembiayaan kendaraan. Loan FO-RMD-110 masih Source Gap. Jangan menggunakan reminder premi untuk mengklaim fitur loan sudah tersedia.

## 13. Query 07 — Operasional

| Kode | Input contoh | Kondisi yang dituju |
|---|---|---|
| 053 | RO Draft, jadwal mulai H−4 | Belum mulai sesuai jadwal |
| 054 | RO Draft, estimasi selesai H−1 | Estimasi selesai terlewati |
| 058 | Tickler lampu belakang, Open, due H−1 | Temuan belum ditindaklanjuti |
| 061 | Trip Draft, planned start H−2 dan end H−1 | Keberangkatan terlambat |
| 087 | Torque Wrench, Available, calibration H+3 | Kalibrasi mendekat |
| 088 | Torque Wrench, maintenance H−1 | Maintenance alat overdue |
| 092 | Warranty alat H+3 | Masa garansi mendekat |
| 093 | Compliance task kelengkapan APAR/P3K, due H+1 | Evidence belum dilengkapi |
| 095 | Safety Audit Planned, H−1 | Audit belum mulai |
| 098 | Payroll period Draft, akhir H−1 | Rekonsiliasi belum ditutup |
| 103 | GPS Armada Denpasar, warranty H+3 | Garansi perangkat mendekat |

RO sengaja tetap Draft: ini contoh pekerjaan yang belum dimulai, bukan RO kosong yang dipaksa Open. Trip tetap Draft, tidak dibuat check-out/check-in palsu. Payroll Period bukan jadwal transfer gaji ke rekening. GPS Warranty tidak sama dengan perangkat offline; FO-RMD-102 tidak diberi resep pada paket ini.

## 14. Query 08 — Tire

Dibuat hierarki Heavy Truck → Drive Axle Radial → 315/80 R22.5 → Nusantara Tire → Regional Drive RD729 → Tire Product → Tire Asset individual.

Asset contoh disimpan di **Gudang Ban Denpasar — Rak Pemeriksaan**. Current tread 4,5 mm, minimum 4 mm, original 18 mm; sisa terhadap batas = 0,5 mm. Manufacturing Week/Year dihitung dari sekitar 2.000 hari sebelumnya, sehingga melewati umur kalender default 1.825 hari. Warranty berakhir H+3.

Output yang dituju: FO-RMD-045 Tread, FO-RMD-051 Warranty, FO-RMD-052 Calendar Age. Asset adalah contoh ban bekas yang perlu pemeriksaan, bukan ban baru yang dianggap aman untuk dipasang. Product dan manufacturer konsisten dengan definition dan specification. Paket tidak membuat pemasangan/retread/repair palsu untuk mengklaim seluruh lifecycle telah dilakukan.

[NOTE SCREENSHOT P06: Tire Asset, custody Gudang, tread dan warranty.]

## 15. Membaca hasil QueryOne

Setelah profil selesai, hasil berisi:

| Kolom | Arti |
|---|---|
| reminder | Kode katalog yang dievaluasi |
| source_model | Model sumber aktual |
| source_ids | ID database sumber yang dibuat/dipakai |
| open_alerts | Jumlah alert episode sumber yang masih terbuka |
| severity | Severity dari AlertOne, bukan label status palsu |
| delivered | Jumlah delivery state Delivered pada alert terkait |
| failed_delivery | Jumlah delivery Failed pada alert terkait |

Contoh bentuk hasil: `FO-RMD-001 | fleetone.driver.license | 27 | 1 | warning | 2 | 0`. **Angka ID, severity dan delivery ini ilustrasi**, bukan hasil runtime yang sudah saya jalankan. Gunakan hasil di layar Anda sebagai bukti aktual. Satu kondisi dapat memiliki beberapa sumber/alert; 50 kondisi tidak berarti tepat 50 baris delivery.

Jika source/contract/evaluasi gagal, profil dibatalkan melalui savepoint. QueryOne mencatat kegagalan. Ini tidak membatalkan profil lain yang sudah berhasil pada eksekusi sebelumnya. SQL SELECT diagnostik dapat dijalankan kapan pun tanpa membuat data.

## 16. Melihat reminder dan memperagakan tindakan

Buka **Home → AlertOne → My Alerts** untuk penerima user pelaksana, atau **Active Alerts**, **Critical Alerts**, **Overdue Alerts** sesuai kebutuhan. Alternatif FleetOne: **Home → Fleet Analytics → FleetOne Reminders → FleetOne Alerts**.

1. Pilih alert SIM → Open Source untuk menampilkan expiry.
2. Acknowledge untuk menunjukkan penerimaan tugas. Acknowledge tidak memperpanjang SIM.
3. Gunakan Snooze lewat wizard untuk menunda notifikasi, bukan mengubah expiry sumber.
4. Buka fluid/PM alert untuk menunjukkan interval, baseline dan next due.
5. Buka temuan inspeksi kritis dan jelaskan mengapa keberangkatan diblokir.
6. Buka premi untuk menunjukkan kewajiban belum lunas.
7. Buka **Home → AlertOne → Reporting → Notification Deliveries** untuk menunjukkan bukti channel.
8. Buka **FleetOne Reminders → Evaluation Runs** dan **Condition Episodes** untuk menelusuri evaluator/dedup.

Refresh browser jika menu addon baru belum muncul. Popup hanya tampil jika setting Popup aktif dan sesi web penerima terhubung. Inbox tetap menjadi sumber bukti yang dapat dibuka ulang. State Queued bukan bukti email diterima. Paket membatasi channel pada In-App dan Popup; SMTP/email tidak digunakan otomatis.

[NOTE SCREENSHOT P07: Alert, Acknowledge, Snooze dan Open Source.]
[NOTE SCREENSHOT P08: Evaluation Run serta Delivered/Failed pada Notification Deliveries.]

## 17. SQL pemeriksaan — cara copy manual

Enam SELECT sudah terpasang sebagai query 00 dan 90–94. File .sql juga disediakan jika ingin membuat query manual melalui **Home → QueryOne → Workspace → Queries → New**:

- Execution Mode = SQL, Operation Type = SELECT.
- Paste isi satu file, bukan gabungan beberapa statement.
- Untuk placeholder `%(company_id)s`, tambah Runtime Parameter dengan Name `company_id`, Type Integer, Required=True.
- Validate → Approve → Execute, masukkan company ID dari query 00.

Jangan mengganti placeholder menjadi teks company atau nama database. `company_id` adalah ID record res.company, bukan UID user. Query 00 dapat mengembalikan misalnya `21 | PT Nusantara Logistics Demo`; jika company itulah yang aktif, isi 21 pada query pemeriksaan. Nilai tersebut hanya contoh dan tidak di-hard-code.

## 18. Bila ada pesan penghentian

| Pesan | Tindakan |
|---|---|
| Environment tidak diizinkan | Pilih Development/Test/Demo melalui QueryOne Settings |
| Role kurang | Tambah role yang disebutkan pada user yang menjalankan; jangan mematikan ACL |
| Stage Register belum dipetakan | Petakan Stage Code registered di konfigurasi tahap FleetOne |
| Binding sudah ada | Gunakan company development khusus tanpa binding katalog yang sama |
| Scope binding diubah manual | Tinjau perubahan; jangan membuat SQL UPDATE state untuk memaksanya |
| Tidak ada kandidat bersih | Periksa source date/status dan Evaluation Runs; jangan menganggap data siap presentasi |
| Tidak ada alert terbuka setelah penutupan manual | Reopen lewat AlertOne jika masih tepat; paket menghormati keputusan penutupan |
| Popup tidak terlihat | Periksa setting, user penerima, sesi browser dan Notification Deliveries |
| Record owner telah dihapus/ID rusak | Perbaiki identitas setelah ditinjau; paket tidak menempelkan XML ID ke record sembarang |

Hentikan percobaan setelah kegagalan yang sama. Catat nama query, batch, company, Execution ID dan traceback odoo.log. Jangan mengulang dengan perubahan state/SQL yang meniadakan validasi. UAT yang belum dijalankan tidak dinyatakan PASS.

## 19. Pemeliharaan source dan data

Untuk mengubah contoh secara manual, buka `recipes/legal.py`, `fluid.py`, `maintenance.py`, `inspections.py`, `commercial.py`, `operations.py` atau `tires.py`. Orkestrasi berada di `models/service.py`; kepemilikan dan identitas stabil di `recipes/context.py`. Jangan menambahkan Python ke database QueryOne.

Kunci kepemilikan memakai namespace `__fleetone_present__`, company, batch dan nama record. Namespace ini bukan modul terpasang sehingga uninstall addon pendamping tidak otomatis menghapus transaksi/audit sumber. Query definitions tetap milik modul normal. Tidak ada reset massal; temuan/inspeksi dan ledger mempunyai ketentuan retensi owner. Gunakan database/company latihan baru bila membutuhkan lingkungan bersih.

Addon ini hanya menambah query dan handler; tidak mengganti addon bisnis yang sudah terpasang. Penyempurnaan rule lain tetap memerlukan desain transaksi owner yang benar dan validasi tersendiri.
