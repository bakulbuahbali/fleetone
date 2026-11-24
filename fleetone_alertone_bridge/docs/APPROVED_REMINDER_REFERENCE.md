# FleetOne × AlertOne — Daftar Kebutuhan Reminder dan Rencana Integrasi

Versi dokumen: 1.0  
Tanggal: 30 Oktober 2026 — WITA / Asia/Makassar  
Baseline FleetOne: `fleetone(20261030-082605).md`  
Baseline AlertOne: `alertone_odoo19_ce_19.0.1.0.6.zip`  
Status: Inventaris kebutuhan dan rancangan integrasi; belum mengubah source, mengaktifkan rule, atau membuat alert pada database.

## Ringkasan inventaris

Terdapat **116 kebutuhan reminder/alert** dalam **14 kelompok**: 34 kandidat tanggal (D), 72 berbasis bridge/kondisi (B), 3 native yang perlu verifikasi (N), dan 7 membutuhkan data/integrasi tambahan (G). Prioritas: 67 P1 dan 49 P2. Jumlah ini adalah inventaris kebutuhan, bukan jumlah rule aktif atau jumlah perubahan addon.

| Kelompok | Jumlah |
|---|---:|
| Legal & dokumen | 12 |
| Fluid & pelumasan | 12 |
| Fuel & biaya operasi | 4 |
| Preventive maintenance | 9 |
| Komponen & warranty | 7 |
| Ban individual | 8 |
| Repair & workshop | 8 |
| Trip & assignment | 10 |
| Asuransi & kontrak | 9 |
| Inventory & purchase | 7 |
| Tools & inventaris alat | 6 |
| Compliance & people | 7 |
| Data quality & sistem | 10 |
| Kebutuhan data tambahan | 7 |

## 1. Tujuan dan cara menggunakan daftar

Dokumen ini menjadi daftar kerja ketika AlertOne diintegrasikan dengan FleetOne: apa yang dipantau, data mana yang dipakai, kapan petugas diingatkan, siapa yang bertanggung jawab, dan kapan masalah dianggap selesai.

Daftar mencakup reminder terjadwal (misalnya SIM atau angsuran) dan alert kondisi/kejadian (misalnya ban tidak aman atau meter anomali). Yang kedua tidak menunggu tanggal tertentu. Tidak semua baris harus diaktifkan bersamaan; prioritaskan keselamatan, kepatuhan, operasi dan pembayaran yang sudah mempunyai data tepercaya.

**Data tersedia tidak sama dengan integrasi sudah jadi.** Model dan field yang ada merupakan bahan untuk membangun rule/bridge. PIC, ambang, interval pengiriman dan SLA pada dokumen ini merupakan usulan konfigurasi awal yang perlu disesuaikan per company, jenis unit, kebijakan operasi dan peran pengguna.

### Penanda kesiapan

| Kode | Makna |
|---|---|
| D | Field tanggal sumber tersedia pada source FleetOne; dapat menjadi kandidat Date Rule AlertOne. Domain, penerima, resolve dan siklus renewal tetap harus dikonfigurasi/diintegrasikan |
| B | Data dasar tersedia, tetapi kondisi gabungan, meter, event, umur/SLA atau keputusan owner membutuhkan bridge Python; bukan hanya rule tanggal |
| N | Model native Odoo terkait ada/dipakai sebagai integrasi, tetapi sebagian field native tidak didefinisikan lengkap dalam composite FleetOne; verifikasi versi core dan ACL sebelum aktivasi |
| G | Jadwal/data spesifik atau integrasi eksternal belum tersedia/terverifikasi; perlu owner/mapping/data tambahan terlebih dahulu |

Prioritas **P1**: keselamatan, kepatuhan, gangguan operasi atau kewajiban pembayaran utama. **P2**: efisiensi, kelengkapan administrasi, review dan pencegahan. Prioritas bukan severity statis: satu kebutuhan dapat berawal Info lalu naik menjadi Warning/High/Critical sesuai kondisi dan SLA.

### Apa yang sudah ditemukan pada source

FleetOne mempunyai `fleetone.alert.rule`, `fleetone.alert.event`, delivery/subscription/digest dan adapter sumber yang sudah bernama. Jangan menganggap seluruhnya harus dibangun dari nol. Daftar adapter existing mencakup unit_license, driver_license, driver_certification, document, pm_schedule, tickler, fuel_ticket, fluid_ticket, meter_reading, repair_order, recall_campaign, tire, trip, driver_violation, contract, insurance_policy, insurance_claim, compliance_task, compliance_finding, compliance_incident, compliance_certification dan tracker_history.

Namun adapter **fluid_ticket** tidak otomatis berarti sudah ada reminder lifecycle **fluid requirement** untuk ganti oli berikutnya. Data due requirement, PM dan komponen tetap harus dipetakan dengan benar. Adapter dan parameter source harus dibaca kembali saat coding, termasuk domain yang dapat mengecualikan record berstatus expired; jangan sampai dokumen yang paling mendesak justru hilang dari radar.

**Loan/cicilan kendaraan belum mempunyai model angsuran khusus pada snapshot yang diperiksa.** Kontrak umum, payment terms, angka recurring cost dan harga pembelian bukan pengganti schedule angsuran yang mempunyai tanggal, nominal dan saldo pembayaran per cicilan.

## 2. Kemampuan AlertOne 19.0.1.0.6 yang relevan

Pemeriksaan dilakukan terhadap isi ZIP, bukan hanya nama versinya.

| Kemampuan pada source | Implikasi untuk FleetOne |
|---|---|
| `trigger_type`: date, condition, event, manual | Evaluator bawaan yang diperiksa mengeksekusi Date Rule. Condition/Event diberi label Bridge dan memerlukan penghubung; tidak otomatis dipantau hanya karena dipilih |
| Date Field dan safe literal domain | Cocok untuk expiry, due, promised date; domain tidak mengeksekusi Python arbitrer |
| Trigger Stage dengan offset days/hours | Dapat menggunakan H-30, H-7, H-1, H0, H+1; positif = sebelum due, nol = pada due, negatif = setelah due |
| Assigned User/Team, recipient groups dan kanal | PIC operasional dan penerima tambahan bisa dipisahkan; PIC harus dipetakan ke user/team, bukan sekadar nama Contact |
| Reminder berulang, Snooze, Acknowledge, escalation dan history | Mendukung tindak lanjut. Acknowledge tidak sama dengan servis selesai atau tagihan lunas |
| `auto_resolve` | Pada rule adalah flag untuk hook bridge, bukan jaminan semua sumber otomatis diselesaikan oleh evaluator Date Rule |
| API `_create_from_source` / `create_from_source` dan `_resolve_from_source` / `resolve_from_source` | Titik integrasi server tersedia; public API memiliki pembatasan kewenangan. Bridge tidak boleh menjadi jalan pintas untuk melewati keamanan sumber |
| Date-rule stage supersession | Date evaluator membatalkan alert terbuka tahap sebelumnya ketika membuat tahap baru. Bridge Condition/Event perlu mengelola penggantian tahapnya sendiri; internal create API tidak menunjukkan langkah supersession yang sama |
| Kanal In-app, Popup, Activity, Chatter, Email | Pilih kanal menurut kebutuhan; email memerlukan konfigurasi dan pengiriman yang berhasil |
| Webhook bertanda Future | Jangan menjanjikan webhook, WhatsApp, SMS atau push mobile eksternal sudah siap hanya dari pilihan kanal |
| Popup interaktif sticky pada 19.0.1.0.6 | Popup menunggu tindakan/tutup pengguna. Data alert tetap tersimpan di Alert Center; menutup popup bukan resolve |

Nama status pada implementasi yang dibaca adalah **New, Active, Acknowledged, Snoozed, Escalated, Resolved, Dismissed, Expired, Cancelled**. Istilah Abandon yang pernah dibahas secara konseptual perlu dipetakan ke Dismissed bila digunakan; jangan membuat dokumentasi seolah label Abandoned sudah ada pada versi ini.

### Ketepatan jam dan penjadwalan

Field Date tanpa jam diubah oleh source AlertOne menjadi **08.00 pada timezone user yang mengeksekusi evaluasi**, kemudian disimpan sebagai UTC. Untuk company Bali, tentukan user evaluasi dengan timezone Asia/Makassar agar jadwal yang direncanakan 08.00 WITA tidak berubah menjadi 08.00 UTC.

Ini jam reminder, bukan otomatis jam hukum/operasional berakhirnya dokumen. FleetOne tetap menjadi owner status valid/expired. Untuk Datetime, gunakan waktu aktual dan konversi timezone Odoo yang benar.

`evaluation_interval_minutes` default pada rule adalah 15 menit. Eksekusi aktual juga bergantung pada cron, worker dan antrean. Batched evaluation memakai cursor dan batch size (default parameter 500); satu company dengan banyak record bisa memerlukan beberapa putaran. H-7 berarti sudah memenuhi waktu trigger pada H-7, bukan janji pengiriman tepat pada detik tersebut.

Bila rule baru diaktifkan saat beberapa tahap sudah lewat, date evaluator memilih tahap terbaru yang sudah memenuhi waktu, bukan mengirim seluruh tahap lama sekaligus.

## 3. Profil waktu, penerima dan pengulangan usulan

Tabel berikut adalah kebijakan awal untuk dibahas. Interval PM/oli sebenarnya tetap milik policy FleetOne, bukan angka universal dalam AlertOne. Nilai contoh tidak menetapkan spesifikasi pabrikan atau masa berlaku dokumen.

| Profil | Trigger awal dan eskalasi usulan | Evaluasi / repeat awal |
|---|---|---|
| LEGAL | H-60, H-30, H-14, H-7, H-1, H0, H+1; sertifikasi sederhana dapat memakai subset | Tanggal 15–60 menit; repeat harian setelah mendesak, digest pada tahap awal |
| MEDICAL | H-30, H-14, H-7, H-1, H0; hasil tidak layak mengikuti jalur exception | Harian/15–60 menit; distribusi terbatas HR/Compliance |
| OIL | Whichever comes first: tanggal, kilometer, jam. Contoh upcoming ≤2.000 km, due soon ≤500 km, due = batas; kalender/jam sesuai requirement | Setelah meter/servis berubah + cron 15 menit; repeat awal harian, bukan setiap reading |
| PM | Gunakan ambang dan due_status/service_attention pemilik jadwal; kombinasi distance/hours/calendar/fuel/other yang memang dikonfigurasi | Setelah meter/completion + cron 15 menit; daily sampai ada progres |
| WARRANTY | H-60/H-30/H-7 atau jarak/jam sisa sesuai policy warranty | Harian; digest kecuali kasus klaim mendesak |
| INSPECTION | H-14/H-7/H-1/H0; interval inspeksi menurut policy | Harian; daily setelah overdue |
| FINANCE | H-14/H-7/H-3/H-1/H0/H+1; besar pembayaran dan tenggat menentukan eskalasi | Harian/15–60 menit; daily selama masih outstanding |
| REVIEW | H-14/H-7/H0/H+7 | Harian atau digest |
| FOLLOWUP | Owner start_warn_date/due_date/escalation_date; eskalasi sesuai severity temuan | 15–60 menit; repeat harian/shift untuk temuan kritis |
| WORKSHOP | H-1 hari/H-4 jam/H0 terhadap janji; mulai eskalasi ketika terlambat | 15–30 menit; repeat 4 jam untuk kasus operasional aktif |
| STALE | Usulan 24/48/72 jam menurut proses; harus ada baseline umur yang dipilih | 30–60 menit; repeat 8–24 jam |
| TRIP | Perencanaan H-60/H-15 menit; overdue mulai +15/+30/+60 menit sesuai route/toleransi; checked-in belum selesai contoh 2 jam | Event + 5–15 menit; repeat 30–60 menit untuk exception aktif |
| RECALL | H-14/H-7/H-1/H0, atau jadwal owner kampanye | Harian; repeat daily untuk overdue |
| STOCK | Crossing low/reorder/critical level; restock mempertimbangkan lead time vendor | Setelah transaksi stock + cron 15–60 menit; digest low, kritis lebih cepat |
| RETURN | H-24 jam/H-2 jam/H0/H+1 shift sesuai jenis pinjaman | 15–60 menit; repeat 4–24 jam |
| TRACKER | Usulan kehilangan ping 15/30/60 menit pada unit yang memang wajib online; kalender offline depot dapat dikecualikan | 5–15 menit; jangan membuat satu alert per ping yang hilang |
| QUALITY | Segera saat data dinyatakan invalid; stale meter contoh 1 hari pada unit aktif, disesuaikan operasi | Event + 15–60 menit; digest untuk perbaikan administratif |
| EXCEPTION | Saat kondisi tidak aman/anomali terdeteksi; eskalasi jika belum ditangani | Event; cron fallback 5–15 menit; repeat terkontrol sesuai risiko |
| SYSTEM | Gagal proses/retry melewati SLA; contoh antrean tidak bergerak 15/30/60 menit | 5–15 menit; gabungkan error berulang per sumber/insiden |

Usulan role penerima: Fleet Admin untuk dokumen unit; HR/Driver Admin untuk SIM/medical; Maintenance Planner/Workshop untuk due servis; Tire/Component Planner untuk aset individual; Dispatcher/Security untuk perjalanan; Warehouse/Purchasing untuk stok; Finance AP/AR/Treasury untuk pembayaran; Compliance untuk temuan; IT untuk integrasi dan kesehatan sistem.

Satu alert harus mempunyai satu penanggung jawab utama. Tambahan recipient tidak otomatis menjadikan semua orang berhak acknowledge. Jangan membagikan diagnosis medical, credential integrasi, payload rahasia atau data finance sensitif melalui popup umum.

## 4. Katalog reminder

Setiap ID berikut adalah **satu kebutuhan logis**, bukan kewajiban membuat satu rule per baris tanpa deduplikasi. Misalnya oil change requirement dan PM package yang menunjuk pekerjaan sama harus dipetakan ke satu pemilik alert; satu legal record dengan beberapa view/projection juga tidak boleh menghasilkan reminder ganda.

Kolom Model/field menunjuk data yang dibaca; **tidak berarti setiap field boleh dipakai sebagai Date Field**. Field jumlah/status/compute digunakan oleh bridge. Untuk due field computed, bridge harus mengikuti recomputation owner dan tidak mengandalkan SQL search bila field tidak searchable.

### 4.1. Legal & dokumen

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-001 / P1 | Perpanjangan SIM | `fleetone.driver.license` — `expiry_date`, `renewal_due_date`, `reminder_days` | SIM aktif mendekati tanggal yang relevan; pisahkan batas pengajuan renewal dari expiry | LEGAL / HR/Driver Admin | SIM pengganti sah tercatat dan sumber lama ditutup sesuai owner | D |
| FO-RMD-002 / P1 | Sertifikasi pengemudi/operator | `fleetone.driver.certification` — `expiry_date`, `renewal_due_date` | Sertifikasi yang diwajibkan untuk peran segera berakhir | LEGAL / HR/Compliance | Sertifikasi sah diperbarui dan diverifikasi | D |
| FO-RMD-003 / P1 | Pemeriksaan kesehatan driver | `fleetone.driver.medical` — `expiry_date`, `validity_state`, `result_state` | Medical clearance segera berakhir; hasil tidak layak menjadi exception tersendiri | MEDICAL / HR/Driver Admin | Medical baru diverifikasi; hasil tidak layak ditangani oleh pihak berwenang | D |
| FO-RMD-004 / P2 | Pelatihan driver yang perlu diulang | `fleetone.driver.training` — `valid_until`, `state` | Pelatihan dengan masa berlaku terisi segera berakhir | LEGAL / HR/Training | Pelatihan pengganti dicatat selesai dengan masa berlaku baru | D |
| FO-RMD-005 / P1 | Perpanjangan STNK | `fleetone.unit.license` — `expiry_date`, `renewal_due_date`, `license_type_id` | Jenis dokumen STNK pada register unit mendekati jatuh tempo | LEGAL / Fleet Admin | Renewal sah dicatat; tidak cukup hanya acknowledge alert | D |
| FO-RMD-006 / P1 | Pajak kendaraan tahunan | `fleetone.unit.license` — `expiry_date`, `renewal_due_date`, `license_type_id`, `amount` | Gunakan record jenis pajak tahunan tersendiri bila tanggalnya berbeda dari STNK | FINANCE / Fleet Admin/Finance | Pembayaran dan bukti pembaruan tersimpan pada owner | D |
| FO-RMD-007 / P1 | Uji berkala KIR | `fleetone.unit.license` — `expiry_date`, `renewal_due_date`, `license_type_id` | Jenis uji KIR yang dikonfigurasi mendekati tanggal renewal/expiry | LEGAL / Fleet Admin/Compliance | Hasil uji dan masa berlaku baru diverifikasi | D |
| FO-RMD-008 / P1 | Izin operasi/rute/izin khusus | `fleetone.unit.license` — `expiry_date`, `renewal_due_date`, `permit_type_id`, `document_type` | Izin yang dipersyaratkan operasi akan habis; tanggal mengikuti record izin | LEGAL / Fleet Admin/Dispatch | Izin diperbarui atau operasi yang memerlukannya dihentikan sesuai owner | D |
| FO-RMD-009 / P2 | Lisensi karyawan selain driver | `fleetone.employee.license` — `expiry_date`, `next_reminder_date` | Lisensi personel terkait tugas mendekati jatuh tempo | LEGAL / HR/Compliance | Lisensi pengganti berlaku dan tervalidasi | D |
| FO-RMD-010 / P2 | Review dokumen operasional | `fleetone.document` — `review_date`, `is_latest_version`, `responsible_id` | Versi terbaru mencapai tanggal review | REVIEW / Document Controller | Review baru dan keputusan versi tercatat | D |
| FO-RMD-011 / P2 | Masa berlaku dokumen umum | `fleetone.document` — `valid_to`, `can_expire`, `is_latest_version` | Dokumen yang boleh kedaluwarsa mempunyai valid_to dan mendekati batas | LEGAL / Document Controller | Dokumen diperbarui atau digantikan versi sah | D |
| FO-RMD-012 / P1 | Dokumen wajib atau lampiran belum lengkap | `fleetone.document` — `is_mandatory`, `has_attachments`, `needs_attention`, `compliance_state` | Dokumen wajib missing/invalid; jangan menggandakan alert SIM/STNK yang sama | QUALITY / Document Controller | Lampiran dan status kepatuhan sudah valid | B |

### 4.2. Fluid & pelumasan

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-013 / P1 | Ganti oli mesin | `fleetone.fluid.requirement` — `service_point`, `preferred_product_id`, `next_due_date`, `next_due_km`, `next_due_hours`, `status` | Requirement Engine Oil mendekati salah satu batas; whichever comes first | OIL / Maintenance Planner | Replacement ter-post dan next due berpindah ke siklus baru | B |
| FO-RMD-014 / P1 | Ganti oli gardan/differential | `fleetone.fluid.requirement` — `service_point`, `next_due_date`, `next_due_km`, `next_due_hours`, `status` | Requirement gardan; pisahkan gardan/posisi berbeda bila intervalnya berbeda | OIL / Maintenance Planner | Replacement ter-post untuk service point yang benar | B |
| FO-RMD-015 / P1 | Ganti oli transmisi manual/otomatis | `fleetone.fluid.requirement` — `service_point`, `specification_id`, `next_due_date`, `next_due_km`, `next_due_hours` | Requirement transmisi sesuai tipe/spesifikasi, bukan interval oli mesin | OIL / Maintenance Planner | Servis penggantian sah memperbarui baseline | B |
| FO-RMD-016 / P2 | Ganti pelumas final drive/transfer case | `fleetone.fluid.requirement` — `service_point`, `component_id`, `next_due_date`, `next_due_km`, `next_due_hours` | Service point terpisah pada unit/komponen yang memang memakai pelumas tersebut | OIL / Maintenance Planner | Penggantian pada target benar sudah ter-post | B |
| FO-RMD-017 / P1 | Servis oli hydraulic | `fleetone.fluid.requirement` — `service_point`, `next_due_date`, `next_due_hours`, `status` | Jam mesin atau kalender hydraulic oil mencapai ambang | OIL / Maintenance Planner | Replacement/servis sah menutup siklus | B |
| FO-RMD-018 / P1 | Ganti minyak rem | `fleetone.fluid.requirement` — `service_point`, `next_due_date`, `next_due_km`, `status` | Requirement brake fluid mencapai ambang yang disetujui | OIL / Maintenance Planner | Penggantian dicatat dan diverifikasi | B |
| FO-RMD-019 / P2 | Ganti coolant | `fleetone.fluid.requirement` — `service_point`, `next_due_date`, `next_due_km`, `next_due_hours` | Requirement coolant mencapai ambang kalender/pemakaian | OIL / Maintenance Planner | Penggantian sah dan next due baru | B |
| FO-RMD-020 / P2 | Servis power steering fluid | `fleetone.fluid.requirement` — `service_point`, `next_due_date`, `next_due_km`, `status` | Requirement steering fluid mencapai ambang | OIL / Maintenance Planner | Penggantian/servis sesuai kebijakan tercatat | B |
| FO-RMD-021 / P2 | Greasing/pelumasan titik servis | `fleetone.fluid.requirement` — `service_point`, `interval_km`, `interval_hours`, `interval_days` | Titik greasing memiliki requirement dan interval yang disetujui | OIL / Workshop | Servis yang benar mengubah baseline; top-up sembarang tidak dianggap replacement | B |
| FO-RMD-022 / P1 | Kuantitas oli/cairan tidak wajar | `fleetone.fluid.ticket` — `quantity`, `quantity_exception_reason`, `validation_state`, `validation_note` | Ticket quantity di luar kapasitas/toleransi atau ditandai review | EXCEPTION / Workshop Supervisor | Pemeriksaan dan koreksi/justifikasi melalui owner; ticket valid | B |
| FO-RMD-023 / P2 | Ticket fluid belum divalidasi/di-post | `fleetone.fluid.ticket` — `state`, `transaction_date`, `responsible_user_id` | Draft/validasi tertunda melewati SLA sehingga jadwal belum boleh dianggap reset | STALE / Workshop/Admin | Ticket dipost atau dibatalkan secara sah | B |
| FO-RMD-024 / P1 | Kebutuhan fluid belum punya baseline valid | `fleetone.fluid.requirement` — `last_replacement_id`, `next_due_date`, `next_due_km`, `next_due_hours` | Requirement berinterval ada tetapi tanggal/meter acuan tidak memadai | QUALITY / Maintenance Planner | Opening evidence atau replacement sah membuat due dapat dihitung | B |

### 4.3. Fuel & biaya operasi

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-025 / P1 | Konsumsi BBM di luar rentang | `fleetone.fuel.ticket` — `mpg`, `gph`, `efficiency_mode`, `anomaly`, `validation_state`, `validation_note` | Owner menandai efisiensi tidak wajar sesuai fuel type dan meter, bukan threshold global | EXCEPTION / Fuel Admin/Fleet Supervisor | Investigasi/koreksi sah; false positive punya justifikasi | B |
| FO-RMD-026 / P2 | Fuel ticket belum di-post | `fleetone.fuel.ticket` — `transaction_date`, `state`, `responsible_user_id` | Ticket tertahan melewati SLA sehingga stok/biaya belum final | STALE / Fuel Admin | Posting/void sah oleh owner | B |
| FO-RMD-027 / P2 | Penerimaan BBM belum diposting | `fleetone.fuel.tank.receipt` — `receipt_date`, `state`, `quantity` | Receipt sudah waktunya tetapi belum posted | STALE / Warehouse/Fuel Admin | Receipt sah memperbarui stok dan nilai | B |
| FO-RMD-028 / P1 | Import transaksi BBM gagal | `fleetone.fuel.import.line` — `status`, `message`, `ticket_id` | Baris import error/ditolak sehingga konsumsi belum tercatat | SYSTEM / Fuel Admin/IT | Baris ditangani dan ticket sah terbentuk tanpa duplikasi | B |

### 4.4. Preventive maintenance

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-029 / P1 | Servis berkala umum | `fleetone.vehicle.pm.schedule` — `next_due_date`, `next_due_miles`, `next_due_hours`, `due_status` | Salah satu trigger jadwal PM tercapai, mengikuti owner dan satuan meter | PM / Maintenance Planner | PM completion sah menghasilkan next due baru | B |
| FO-RMD-030 / P1 | Penggantian oil filter | `fleetone.vehicle.pm.schedule` — `repair_code_id`, `service_medium`, `next_due_date`, `next_due_miles`, `next_due_hours` | Jadwal filter oli terkonfigurasi; dapat satu paket dengan oil change | PM / Maintenance Planner | Pekerjaan filter tercatat selesai, bukan sekadar RO dibuat | B |
| FO-RMD-031 / P1 | Penggantian fuel filter | `fleetone.vehicle.pm.schedule` — `repair_code_id`, `next_due_date`, `next_due_miles`, `next_due_hours` | Jadwal filter bahan bakar mencapai ambang | PM / Maintenance Planner | Completion sesuai repair code ter-post | B |
| FO-RMD-032 / P2 | Penggantian air filter | `fleetone.vehicle.pm.schedule` — `repair_code_id`, `next_due_date`, `next_due_miles`, `next_due_hours` | Jadwal filter udara sesuai kondisi operasi | PM / Maintenance Planner | Completion sah pada siklus terkait | B |
| FO-RMD-033 / P1 | Timing belt/belt penggerak | `fleetone.vehicle.pm.schedule` — `repair_code_id`, `next_due_date`, `next_due_miles`, `next_due_hours` | Jadwal belt yang diwajibkan pabrikan/kebijakan mencapai ambang | PM / Maintenance Planner | Pekerjaan dan evidence penggantian selesai | B |
| FO-RMD-034 / P1 | Servis rem dan inspeksi kampas | `fleetone.vehicle.pm.schedule` — `repair_code_id`, `next_due_date`, `next_due_miles`, `next_due_hours` | Jadwal inspeksi rem; hasil tidak aman menjadi temuan kritis | PM / Workshop | PM selesai dan temuan keselamatan ditangani | B |
| FO-RMD-035 / P2 | Rotasi ban/spooring/balancing | `fleetone.vehicle.pm.schedule` — `repair_code_id`, `next_due_date`, `next_due_miles` | Jadwal masing-masing pekerjaan mencapai batas | PM / Tire Technician | Completion yang sesuai tercatat | B |
| FO-RMD-036 / P1 | PM perlu konfirmasi histori/meter | `fleetone.vehicle.pm.schedule` — `history_confirmed`, `data_quality_state`, `data_quality_note` | Due tidak dapat dipercaya karena baseline/meter/history bermasalah | QUALITY / Maintenance Planner | Data quality owner menyatakan baseline valid | B |
| FO-RMD-037 / P1 | PM due tetapi belum mempunyai tindak lanjut | `fleetone.vehicle.pm.schedule` — `due_status`, `repair_order_count` | Jadwal due tanpa RO/pekerjaan yang relevan; hitung relasi aktif, jangan hanya total historis | PM / Maintenance Supervisor | RO relevan ditugaskan; alert due tetap hidup sampai completion | B |

### 4.5. Komponen & warranty

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-038 / P1 | PM komponen individual | `fleetone.component.policy` — `due_date`, `remaining_km`, `remaining_hours`, `remaining_cycles`, `due_state` | Kebijakan satu serial komponen mencapai salah satu trigger | PM / Component Planner | Service posted terkait policy memperbarui baseline | B |
| FO-RMD-039 / P2 | Garansi komponen akan habis | `fleetone.component.registry` — `warranty_end_date`, `warranty_limit_km`, `warranty_limit_hours`, `warranty_status` | Kalender atau batas penggunaan mendekati habis sesuai expiry_rule policy | WARRANTY / Warranty Admin | Garansi diperbarui/berakhir tercatat atau kasus klaim selesai | B |
| FO-RMD-040 / P2 | Komponen dalam perbaikan terlalu lama | `fleetone.component.service` — `started_at`, `ended_at`, `state`, `provider_id` | Service terbuka melewati SLA waktu di vendor/workshop | STALE / Component Planner | Service selesai dan lokasi/custody diperbarui | B |
| FO-RMD-041 / P1 | Warranty issue pada pekerjaan komponen | `fleetone.component.service` — `warranty_assessment`, `state`, `external_reference` | Pekerjaan memiliki assessment yang membutuhkan review/klaim | EXCEPTION / Warranty Admin | Review garansi dan keputusan klaim tercatat | B |
| FO-RMD-042 / P2 | Pemakaian komponen perlu review | `fleetone.component.registry` — `usage_review`, `usage_review_reason`, `cost_review` | Usage/kosting diberi tanda review oleh owner | QUALITY / Component Planner | Anomali dan baseline dikoreksi melalui owner | B |
| FO-RMD-043 / P2 | Komponen belum siap ditelusuri | `fleetone.component.registry` — `tracking_ready`, `serial_no`, `current_location_id`, `state` | Komponen aktif tidak punya identitas/lokasi/traceability memadai | QUALITY / Asset Admin | Tracking readiness valid dan evidence lengkap | B |
| FO-RMD-044 / P2 | Garansi kendaraan standar/extended | `fleet.vehicle` — `fleetone_standard_warranty_end`, `fleetone_standard_warranty_odometer_limit`, `fleetone_extended_warranty_end`, `fleetone_extended_warranty_odometer_limit` | Pilih tier relevan; waktu atau meter mendekati batas | WARRANTY / Warranty Admin | Status warranty dan tindak lanjut diperiksa; tidak membuat klaim otomatis | B |

### 4.6. Ban individual

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-045 / P1 | Tread depth mendekati batas minimum | `fleetone.tire` — `current_tread_depth`, `minimum_tread_depth`, `condition_state` | Tread mendekati/melewati batas minimum yang dikonfigurasi | EXCEPTION / Tire Supervisor | Inspeksi valid dan tindakan ganti/retread/scrap aman selesai | B |
| FO-RMD-046 / P2 | Ban mencapai umur pakai/jarak estimasi | `fleetone.tire` — `actual_distance`, `anticipated_distance`, `distance_remaining_estimate` | Jarak sisa mencapai ambang; estimasi bukan bukti ban aman | PM / Tire Planner | Inspeksi dan keputusan lifecycle ban tercatat | B |
| FO-RMD-047 / P1 | Inspeksi ban terlambat | `fleetone.tire` — `last_inspection_date`, `state` | Ban terpasang melewati interval inspeksi kebijakan | INSPECTION / Tire Technician | Inspection baru ter-post | B |
| FO-RMD-048 / P1 | Temuan tekanan/kerusakan ban | `fleetone.tire.inspection` — `pressure`, `condition`, `recommendation`, `state` | Hasil inspeksi menyatakan tidak aman; ambang tekanan operasi perlu konfigurasi | EXCEPTION / Tire Supervisor | Temuan diverifikasi aman atau ban dilepas sesuai proses | B |
| FO-RMD-049 / P2 | Ban berada di vendor terlalu lama | `fleetone.tire` — `custody_vendor_id`, `custody_status`, `last_move_date` | Custody repair/retread melewati SLA yang disepakati | STALE / Tire Planner | Pergerakan kembali/penyelesaian vendor dicatat | B |
| FO-RMD-050 / P1 | Jumlah retread mencapai batas | `fleetone.tire` — `retread_count`, `tire_product_id` | Bandingkan retread ter-post dengan maximum_retread_count produk | EXCEPTION / Tire Supervisor | Keputusan penggantian/scrap; jangan sekadar reset counter | B |
| FO-RMD-051 / P2 | Warranty ban mendekati habis | `fleetone.tire` — `warranty_end`, `warranty_start` | Aset ban mendekati warranty_end | WARRANTY / Warranty Admin | Review/renewal/klaim sesuai owner selesai | D |
| FO-RMD-052 / P2 | Usia kalender ban perlu inspeksi | `fleetone.tire` — `manufacturing_week`, `manufacturing_year`, `state` | Usia dihitung dari manufaktur dan batas umur kebijakan; bukan otomatis umur pabrikan | INSPECTION / Tire Supervisor | Inspeksi dan keputusan ban terverifikasi | B |

### 4.7. Repair & workshop

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-053 / P2 | RO terjadwal belum mulai | `fleetone.repair.order` — `scheduled_date`, `open_date`, `state`, `responsible_user_id` | Jadwal mulai lewat tetapi pekerjaan belum masuk tahap yang semestinya | WORKSHOP / Workshop Coordinator | RO dimulai atau dijadwalkan ulang dengan alasan | B |
| FO-RMD-054 / P1 | RO melewati estimasi selesai | `fleetone.repair.order` — `estimated_completion_date`, `state` | RO nonterminal melewati tanggal estimasi | WORKSHOP / Workshop Supervisor | RO selesai atau janji baru disetujui, histori alert tetap ada | D |
| FO-RMD-055 / P1 | RO menunggu parts/vendor terlalu lama | `fleetone.repair.order` — `state`, `write_date` | Waiting state melebihi SLA; write_date hanya proksi, entry timestamp khusus lebih baik | STALE / Workshop/Purchasing | Parts/vendor ditangani dan pekerjaan bergerak | B |
| FO-RMD-056 / P1 | Janji selesai workshop terlewati | `fleetone.workshop.order` — `promised_date`, `overdue`, `state` | Promised date terlewati pada pekerjaan terbuka | WORKSHOP / Workshop Coordinator | Pekerjaan/serah-terima selesai sesuai owner | D |
| FO-RMD-057 / P1 | QA workshop belum lulus | `fleetone.workshop.order` — `qa_passed`, `state`, `qa_check_ids` | Pekerjaan hendak diserahkan tetapi QA belum valid/lulus | EXCEPTION / Workshop Supervisor | QA diselesaikan dan hasil aman diverifikasi | B |
| FO-RMD-058 / P1 | Tickler/temuan inspeksi harus ditindaklanjuti | `fleetone.vehicle.tickler` — `due_date`, `start_warn_date`, `escalation_date`, `state`, `status` | Temuan terbuka memasuki warning/due/escalation owner | FOLLOWUP / Owner Temuan | Temuan Done/ditangani sesuai proses, bukan hanya RO dibuat | B |
| FO-RMD-059 / P1 | Recall per unit belum selesai | `fleetone.recall.unit.line` — `planned_date`, `is_overdue`, `state`, `generated_ro_id` | Unit kampanye melewati rencana tindakan tanpa penyelesaian | RECALL / Maintenance Supervisor | Completion unit recall sah tercatat | B |
| FO-RMD-060 / P2 | Review kampanye recall | `fleetone.recall.campaign` — `maintenance_next_review_date`, `is_overdue`, `state` | Review kampanye jatuh tempo atau unit overdue masih ada | RECALL / Recall Coordinator | Review dilakukan dan rencana tindak lanjut sah diperbarui | D |

### 4.8. Trip & assignment

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-061 / P1 | Trip belum berangkat sesuai rencana | `fleetone.trip` — `planned_start`, `actual_start`, `operational_phase`, `state` | Planned start lewat toleransi tetapi belum checkout/berangkat | TRIP / Dispatcher | Checkout tercatat atau penjadwalan/pembatalan resmi | B |
| FO-RMD-062 / P1 | Trip belum kembali/check-in | `fleetone.trip` — `planned_end`, `operational_phase`, `checkin_checkpoint_id`, `is_overdue` | Planned end lewat toleransi pada unit keluar/belum check-in | TRIP / Dispatcher/Security | Check-in valid dengan meter; atau eskalasi penanganan insiden | B |
| FO-RMD-063 / P2 | Check-out belum dilanjutkan In Transit | `fleetone.trip` — `checkout_checkpoint_id`, `operational_phase`, `transit_started_at` | Checked Out terlalu lama tanpa tahap In Transit; pakai waktu checkpoint | TRIP / Security/Dispatcher | Tahap/proses perjalanan dilanjutkan atau koreksi resmi | B |
| FO-RMD-064 / P2 | Sudah check-in tetapi belum Completed | `fleetone.trip` — `checkin_checkpoint_id`, `operational_phase`, `finalized_at` | Checked In melewati SLA review finalisasi | TRIP / Trip Manager | Review dan Complete oleh role berwenang | B |
| FO-RMD-065 / P1 | Tiba/berangkat stop terlambat | `fleetone.trip.stop` — `planned_arrival`, `planned_departure`, `actual_arrival`, `actual_departure`, `state` | Jadwal stop terlewati dan aktual belum lengkap | TRIP / Dispatcher | Stop diperbarui dengan kejadian sebenarnya | B |
| FO-RMD-066 / P2 | Bukti delivery/manifest belum lengkap | `fleetone.trip` — `manifest_completion_percent`, `delivered_manifest_count`, `planned_end`, `state` | Trip mendekati selesai tetapi manifest belum lengkap | TRIP / Dispatcher/Admin | Evidence delivery diverifikasi melalui owner | B |
| FO-RMD-067 / P1 | Inspeksi pre/post-trip belum lengkap | `fleetone.trip` — `require_pretrip_inspection`, `require_posttrip_inspection`, `failed_inspection_count`, `state` | Persyaratan inspeksi belum dipenuhi atau hasil gagal | EXCEPTION / Security/Workshop | Inspeksi dan temuan keselamatan ditangani | B |
| FO-RMD-068 / P2 | Biaya perjalanan menunggu persetujuan | `fleetone.trip.expense` — `expense_date`, `state`, `amount` | Expense pending melewati SLA dan Trip telah pulang | FINANCE / Trip Manager/Finance | Disetujui/ditolak sesuai bukti; bukan otomatis dibayar | B |
| FO-RMD-069 / P1 | Assignment melewati SLA | `fleetone.assignment` — `sla_deadline`, `is_overdue`, `state`, `responsible_user_id` | Penugasan terbuka melewati deadline | TRIP / Assignment Manager | Penugasan diselesaikan/dijadwalkan resmi | D |
| FO-RMD-070 / P1 | Driver/unit tidak layak untuk rencana Trip | `fleetone.trip` — `planned_start`, `vehicle_id`, `driver_id`, `state` | Menjelang berangkat ditemukan lifecycle/kelayakan driver/dokumen bermasalah | EXCEPTION / Dispatcher/Compliance | Persyaratan sumber terpenuhi; alert bukan pengganti backend validation | B |

### 4.9. Asuransi & kontrak

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-071 / P1 | Perpanjangan polis asuransi | `fleetone.insurance.policy` — `date_end`, `renewal_notice_date`, `state` | Polis aktif masuk tanggal pemberitahuan/berakhir | LEGAL / Insurance Admin | Renewal sah dan coverage efektif terverifikasi | D |
| FO-RMD-072 / P1 | Coverage khusus berakhir lebih awal | `fleetone.insurance.policy.coverage` — `expiry_date`, `effective_date`, `active` | Coverage penting mempunyai expiry berbeda dari header polis | LEGAL / Insurance Admin | Coverage pengganti berlaku atau risiko operasi ditangani | D |
| FO-RMD-073 / P1 | Pembayaran premi asuransi | `fleetone.insurance.premium` — `due_date`, `paid`, `paid_date`, `amount` | Premi belum paid mendekati due_date | FINANCE / Finance AP | Bukti pembayaran dan status paid sumber diverifikasi | D |
| FO-RMD-074 / P2 | Klaim asuransi tidak bergerak | `fleetone.insurance.claim` — `reported_datetime`, `survey_datetime`, `paid_datetime`, `state`, `outstanding_amount` | Klaim terbuka tanpa kemajuan melewati SLA per tahap | STALE / Insurance Admin | Survey/approval/settlement bergerak sesuai kasus | B |
| FO-RMD-075 / P1 | Perpanjangan kontrak operasional/sewa | `fleetone.contract` — `date_end`, `notice_date`, `renewal_date`, `state` | Kontrak aktif masuk notice/renewal/expiry yang relevan | LEGAL / Contract Admin | Renewal/penutupan sah, coverage dan operasi ditangani | D |
| FO-RMD-076 / P2 | Perpanjangan kontrak vendor | `fleetone.vendor.contract` — `date_end`, `renewal_date`, `state` | Kontrak vendor akan berakhir | LEGAL / Purchasing/Contract Admin | Perpanjangan/penggantian vendor disetujui | D |
| FO-RMD-077 / P2 | Kontrak Fleet bawaan Odoo kedaluwarsa | `fleet.vehicle.log.contract` — `expiration_date`, `user_id`, `state` | Tanggal expiry native contract; harus memilih satu pengirim reminder dengan cron bawaan | LEGAL / Fleet Manager | Perpanjangan/penutupan di native contract tervalidasi | N |
| FO-RMD-078 / P1 | Denda pelanggaran belum dibayar | `fleetone.driver.violation` — `fine_due_date`, `balance_amount`, `state` | Saldo denda masih positif saat mendekati jatuh tempo | FINANCE / Driver Admin/Finance | Settlement sumber sah menurunkan saldo; acknowledge tidak berarti lunas | D |
| FO-RMD-079 / P1 | Batas pengajuan banding pelanggaran | `fleetone.driver.violation` — `appeal_deadline`, `is_appeal_window_open`, `state` | Batas banding segera berakhir pada kasus yang relevan | FINANCE / Driver Admin/Legal | Banding/keputusan tidak banding tercatat sah | D |

### 4.10. Inventory & purchase

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-080 / P1 | Stok parts/filter/oli di bawah minimum | `fleetone.inventory.master` — `available_quantity`, `low_level`, `high_level`, `is_low_stock`, `suggested_order_qty` | Available quantity di bawah low_level; per part dan lokasi | STOCK / Warehouse/Purchasing | Stok tersedia pulih; PO dibuat saja belum berarti stok tersedia | B |
| FO-RMD-081 / P1 | Stok tangki BBM rendah/kritis | `fleetone.fuel.tank` — `quantity_on_hand`, `reorder_level`, `critical_level`, `level_status` | Level melewati reorder atau critical | STOCK / Fuel Admin/Purchasing | Penerimaan BBM sah memulihkan level | B |
| FO-RMD-082 / P2 | Pengadaan menunggu persetujuan terlalu lama | `purchase.order` — `state`, `date_order` | Native RFQ/PO dalam tahap menunggu melewati SLA; field native diverifikasi saat integrasi | STALE / Purchasing Manager | Persetujuan/penolakan dilakukan melalui owner | N |
| FO-RMD-083 / P1 | Parts/oli/ban pesanan belum diterima | `purchase.order.line` — `date_planned`, `product_qty`, `qty_received`, `fleetone_remaining_qty` | Tanggal penerimaan lewat dan sisa qty positif; jangan pakai qty ordered saja | PURCHASE / Purchasing/Warehouse | Receipt benar atau penutupan remaining resmi | N |
| FO-RMD-084 / P2 | Transfer gudang belum selesai | `fleetone.inventory.transfer` — `state` | Transfer terbuka melewati SLA, gunakan create_date/write_date sebagai proksi bila perlu | STALE / Warehouse | Transfer posted/dibatalkan dengan bukti | B |
| FO-RMD-085 / P2 | Barang supplies belum dituntaskan | `fleetone.supplies.tx` — `state` | Transaksi supplies tertahan melewati SLA; bedakan dari alat yang wajib kembali | STALE / Warehouse/Admin | Posting/void sah; jangan mengarang kewajiban return untuk barang habis pakai | B |
| FO-RMD-086 / P2 | Harga/biaya pembelian perlu review | `fleetone.inventory.master` — `unit_cost`, `average_cost`, `preferred_vendor_id` | Deviasi harga melewati ambang terhadap baseline yang dipilih dan terdokumentasi | EXCEPTION / Purchasing/Finance | Review atau koreksi biaya oleh owner selesai | B |

### 4.11. Tools & inventaris alat

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-087 / P1 | Kalibrasi alat jatuh tempo | `fleetone.tool.inventory` — `calibration_due_date`, `is_overdue_calibration`, `state` | Alat yang membutuhkan kalibrasi mendekati due | INSPECTION / Tool Custodian/QA | Kalibrasi valid tercatat, tanggal berikutnya diperbarui | D |
| FO-RMD-088 / P2 | Maintenance alat jatuh tempo | `fleetone.tool.inventory` — `maintenance_due_date`, `is_overdue_maintenance` | Maintenance alat mencapai due | PM / Tool Custodian | Maintenance sah dan next due diperbarui | D |
| FO-RMD-089 / P2 | Inspeksi alat berikutnya | `fleetone.tool.inventory` — `next_inspection_date`, `last_inspection_date` | Tanggal inspeksi berikutnya mendekat | INSPECTION / Tool Custodian | Inspeksi terverifikasi selesai | D |
| FO-RMD-090 / P1 | Alat pinjaman belum dikembalikan | `fleetone.tool.assignment.line` — `expected_return_datetime`, `return_datetime`, `state`, `is_overdue` | Alat issued belum kembali melewati expected return | RETURN / Tool Custodian/Peminjam | Return/penanganan missing sah pada owner | D |
| FO-RMD-091 / P2 | Masa berlaku tool kit | `fleetone.tool.kit` — `expiration_date`, `kit_readiness_state`, `state` | Kit segera habis masa berlaku atau tidak ready untuk penugasan | INSPECTION / Tool Custodian | Kit diperbarui dan readiness valid | B |
| FO-RMD-092 / P2 | Garansi alat akan habis | `fleetone.tool.inventory` — `warranty_expiry_date`, `is_warranty_expired` | Garansi alat masuk window review | WARRANTY / Tool Custodian/Warranty Admin | Review perpanjangan/klaim selesai | D |

### 4.12. Compliance & people

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-093 / P1 | Task compliance jatuh tempo | `fleetone.compliance.task` — `due_date`, `next_review_date`, `state`, `attention_state` | Task belum selesai saat due/review mendekat | FOLLOWUP / Assigned Compliance Officer | Evidence dan review owner valid | D |
| FO-RMD-094 / P1 | Temuan audit/CAPA lewat deadline | `fleetone.compliance.violation` — `due_date`, `state`, `severity`, `owner_user_id` | Corrective action belum selesai pada due | FOLLOWUP / Owner Temuan/Compliance | Tindakan dan verifikasi penyelesaian tercatat | D |
| FO-RMD-095 / P2 | Jadwal audit belum dijalankan | `fleetone.compliance.audit` — `planned_date`, `actual_start`, `state` | Tanggal audit mendekat/terlewat tanpa mulai | REVIEW / Lead Auditor | Audit dilaksanakan atau perubahan jadwal disetujui | D |
| FO-RMD-096 / P1 | Sertifikat kepatuhan berakhir | `fleetone.compliance.certification` — `date_end`, `state`, `days_to_expire` | Sertifikat yang relevan mendekati batas | LEGAL / Compliance | Renewal/verifikasi sertifikat sah selesai | D |
| FO-RMD-097 / P1 | Insiden belum ditangani/ditutup | `fleetone.compliance.incident` — `incident_datetime`, `state`, `severity`, `owner_user_id` | Insiden terbuka melewati SLA respons/penanganan | EXCEPTION / Safety/Compliance | Tindakan korektif dan penutupan terverifikasi | B |
| FO-RMD-098 / P2 | Periode payroll menunggu validasi/penutupan | `fleetone.payroll.period` — `date_end`, `state`, `responsible_user_id` | Akhir periode terlewati dan validasi belum selesai | FINANCE / Payroll Admin | Period validated/closed sesuai owner; bukan bukti gaji dibayar | D |
| FO-RMD-099 / P2 | Jam kerja/time line belum lengkap | `fleetone.payroll.period` — `unaccounted_hours`, `line_count`, `state` | Ada jam belum teralokasi menjelang tutup periode | QUALITY / Payroll/Workshop | Data waktu direkonsiliasi dengan sumber | B |

### 4.13. Data quality & sistem

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-100 / P1 | Meter kendaraan lama tidak diperbarui | `fleetone.vehicle.meter` — `current_date`, `state`, `is_primary` | Meter primer unit operasional stale; jangan menganggap PM normal dari meter lama | QUALITY / Fleet Admin/Dispatcher | Pembacaan baru valid ter-post | B |
| FO-RMD-101 / P1 | Pembacaan meter anomali | `fleetone.vehicle.meter.line` — `validation_state`, `validation_note`, `delta`, `effective_delta`, `state` | Owner menandai lonjakan/backdate/ketidaksesuaian yang perlu review | EXCEPTION / Fleet Admin | Reading dikoreksi/ditolak/diverifikasi melalui owner | B |
| FO-RMD-102 / P1 | GPS/tracker offline | `fleetone.vehicle.tracker.device` — `last_ping_datetime`, `state`, `current_vehicle_id` | Device terpasang pada unit aktif kehilangan ping lebih dari toleransi | TRACKER / Dispatcher/IT | Ping sehat kembali atau insiden device ditangani | B |
| FO-RMD-103 / P2 | Garansi perangkat tracker berakhir | `fleetone.vehicle.tracker.device` — `warranty_end_date`, `responsible_id` | Warranty perangkat mendekati batas | WARRANTY / IT/Warranty Admin | Review/klaim/perpanjangan tercatat | D |
| FO-RMD-104 / P1 | Integrasi gagal/retry menumpuk | `fleetone.integration.event` — `state`, `next_retry_at`, `attempt_count`, `error_message` | Event gagal/retry melewati batas atau tertahan | SYSTEM / IT Integration | Event diproses/ditutup oleh owner dengan bukti | B |
| FO-RMD-105 / P1 | Sinkronisasi mobile tertunda | `fleetone.mobile.sync` — `state`, `queued_at`, `next_retry_at`, `attempt_count` | Antrian sync tertahan melewati SLA, berisiko meter/Trip belum masuk | SYSTEM / IT/Mobile Admin | Sync sukses atau konflik diselesaikan | B |
| FO-RMD-106 / P2 | Laporan terjadwal gagal/terlambat | `fleetone.reporting.schedule` — `next_run_date`, `last_run_at`, `state` | Jadwal aktif tidak menghasilkan run sukses sesuai deadline | SYSTEM / Reporting Admin | Run sukses/penanganan kegagalan tercatat | B |
| FO-RMD-107 / P1 | Rule reminder gagal atau tidak berjalan | `fleetone.alert.rule` — `last_run_at`, `last_run_state`, `last_run_message` | Engine FleetOne lama error/stale; sertakan kesehatan bridge AlertOne ketika tersedia | SYSTEM / IT/Alert Supervisor | Evaluasi berhasil kembali; bukan sekadar delivery berhasil | B |
| FO-RMD-108 / P2 | Anomali billing/meter tracker history | `fleetone.tracker.history` — `alert_candidate_state`, `alert_candidate_note`, `meter_validation_state`, `contract_bridge_state` | Adapter owner menyatakan variance billing, meter atau kontrak perlu review | EXCEPTION / Fleet Admin/Contract Admin | Rekonsiliasi melalui owner, bukan menandai invoice sudah dibayar | B |
| FO-RMD-109 / P1 | AlertOne/bridge/delivery tidak sehat | `alertone.alert.rule` — `next_evaluation_at`, `evaluation_interval_minutes` | Monitor engine dan delivery; next_evaluation_at saja bukan bukti evaluasi berhasil | SYSTEM / IT/Alert Supervisor | Run/delivery kembali sehat dengan pencatatan monitoring bridge | B |

### 4.14. Kebutuhan data tambahan

| ID / prioritas | Kebutuhan | Sumber dan field | Kondisi pemicu | Profil / PIC | Selesai ketika | Kesiapan |
|---|---|---|---|---|---|---|
| FO-RMD-110 / P1 | Cicilan loan/pembiayaan kendaraan | Belum ada schedule khusus | Butuh schedule per angsuran dengan due_date, nominal, outstanding, lender dan status settlement | FINANCE / Finance/Treasury | Settlement nyata atau penjadwalan ulang sah; jangan membuat tanggal dari kontrak umum saja | G |
| FO-RMD-111 / P1 | Tagihan vendor/lease yang belum dibayar | `account.move` — `invoice_date_due`, `amount_residual`, `payment_state` | Adapter accounting diperlukan; native model/field dan ACL belum diverifikasi dari snapshot FleetOne | FINANCE / Finance AP | Rekonsiliasi pembayaran melunasi saldo, bukan input note | G |
| FO-RMD-112 / P2 | Piutang pelanggan mendekati jatuh tempo | `account.move` — `invoice_date_due`, `amount_residual`, `payment_state` | Butuh sumber invoice pelanggan dan status rekonsiliasi aktual | FINANCE / Finance AR | Saldo terbuka lunas/penyesuaian sah | G |
| FO-RMD-113 / P1 | Tanggal pembayaran gaji | Belum ada schedule khusus | Payroll period FleetOne menyimpan waktu/biaya, belum payment schedule tanggal transfer bank | FINANCE / Payroll/Finance | Bukti payroll payment aktual dan rekonsiliasi | G |
| FO-RMD-114 / P2 | Expiry batch oli/coolant/parts | `stock.lot` — `expiration_date` | Butuh dukungan expiry lot dan penerimaan data batch; field bukan terverifikasi pada source ini | STOCK / Warehouse | Batch dipakai aman/diretur/dikeluarkan sesuai owner | G |
| FO-RMD-115 / P2 | Tenggat klaim warranty/RMA vendor | Belum ada schedule khusus | Warranty end ada, tetapi deadline pengajuan klaim/RMA yang berbeda butuh field/status tersendiri | WARRANTY / Warranty Admin/Purchasing | Klaim/RMA diajukan dan hasil tercatat | G |
| FO-RMD-116 / P2 | Pajak/kewajiban fiskal perusahaan | Belum ada schedule khusus | Kode pajak bukan kalender pembayaran; butuh objek kewajiban, periode, due dan settlement | FINANCE / Finance Tax | Pelaporan/pembayaran aktual tervalidasi | G |

## 5. Contoh lengkap dari pemicu sampai selesai

### 5.1 Ganti oli mesin: meter dan kalender

Contoh unit B 1234 ABC, replacement terakhir 14 Oktober 2026 pada 125.587 km; policy contoh 10.000 km atau 6 bulan. Berikutnya 135.587 km atau 14 April 2027, mana lebih dahulu. Produk contoh Shell Helix HX8 5W-30, kuantitas sesuai kapasitas unit yang disetujui; angka contoh bukan interval universal semua mesin.

Sumber utama: `fleetone.fluid.requirement`, dengan `service_point`, `preferred_product_id`, `next_due_date`, `next_due_km`, `next_due_hours`, `remaining_km`, `remaining_hours`, `status` dan `last_replacement_id`.

| Current odo | Due odo | Sisa | Dengan contoh threshold 2.000/500 km |
|---|---|---|---|
| 132.000 | 135.587 | 3.587 km | Normal jika trigger kalender/jam juga belum dekat |
| 134.000 | 135.587 | 1.587 km | Upcoming |
| 134.950 | 135.587 | 637 km | **Upcoming**, belum Due Soon pada threshold 500 km |
| 135.100 | 135.587 | 487 km | Due Soon |
| 135.587 | 135.587 | 0 km | Due |
| 135.700 | 135.587 | -113 km | Overdue |

Status gabungan harus mempertimbangkan trigger paling mendesak: sisa 3.587 km tidak membuat kondisi Normal bila tanggal kalender sudah due. Perbandingan jarak/jam harus sesuai satuan dan offset meter owner; jangan memakai raw odometer setelah penggantian alat ukur.

Contoh pesan:

> B 1234 ABC — Ganti oli mesin Due Soon. Current 135.100 km; due 135.587 km; sisa 487 km. Last replacement 14-10-2026 @125.587 km. Due kalender 14-04-2027. Periksa requirement dan buat/lanjutkan pekerjaan maintenance yang relevan.

FleetOne menentukan requirement dan next due; AlertOne mengingatkan dan mengeskalasi. Menekan Acknowledge, menutup popup, membuat RO, atau sekadar mencatat top-up tidak boleh dianggap penggantian oli selesai. Bridge baru resolve ketika owner menerima replacement/service completion yang memang memperbarui siklus terkait. Kunci siklus memakai last replacement/identitas baseline/target due yang stabil, bukan current odometer yang berubah setiap perjalanan.

### 5.2 Oli gardan dan transmisi mempunyai siklus berbeda

Satu kendaraan dapat mempunyai requirement Engine Oil, Transmission Oil, Differential Front dan Differential Rear. Contoh requirement gardan diberi interval ilustrasi 40.000 km/12 bulan, transmisi 60.000 km/24 bulan, sedangkan engine oil 10.000 km/6 bulan. Nilai riil mengikuti kebijakan unit/produk dan bukti pabrikan yang perusahaan pakai.

Masing-masing requirement mempunyai ID dan baseline sendiri. Penggantian oli mesin tidak boleh mereset oli gardan. Jika pekerjaan merupakan satu paket RO, tetap catat completion tiap service point agar AlertOne hanya menyelesaikan alert yang benar-benar sudah ditangani.

### 5.3 PM paket dan penggantian filter

Sumber PM memakai field bernama `next_due_miles`, `current_miles` dan `interval_miles` pada source. **Jangan otomatis menafsirkan semua angka tersebut sebagai kilometer.** Gunakan basis/satuan yang disampaikan owner, termasuk `service_distance_uom`, konfigurasi meter, `data_quality_state`, dan `history_confirmed`.

Contoh paket PM-10K mencakup oil filter dan inspeksi rem. Reminder paket membuat satu pekerjaan terencana, tetapi item keselamatan yang gagal tetap mempunyai tindak lanjut sendiri. Bila requirement oil change dan PM package mewakili pekerjaan yang sama, tentukan satu alert maintenance utama dengan referensi ke kedua sumber; jangan membanjiri Planner dengan dua popup identik.

### 5.4 SIM, STNK, pajak tahunan dan KIR

Contoh SIM driver Budi expiry 30 November 2026, dengan tahap H-30/H-14/H-7/H-1/H0/H+1:

| Tahap | Tanggal contoh |
|---|---|
| H-30 | 31 Oktober 2026 |
| H-14 | 16 November 2026 |
| H-7 | 23 November 2026 |
| H-1 | 29 November 2026 |
| H0 | 30 November 2026 |
| H+1 | 1 Desember 2026 |

PIC HR/Driver Admin; driver dapat menerima pemberitahuan bila mempunyai user/contact yang tepat dan diizinkan. Supervisor menerima eskalasi, bukan seluruh company sejak H-30.

Untuk STNK, pajak tahunan dan KIR, gunakan record/jenis dokumen yang benar pada register unit. Bila pajak tahunan jatuh tempo berbeda dari masa berlaku STNK, harus ada dua kewajiban/tanggal sumber yang jelas. Menyalin satu expiry STNK untuk semua kewajiban akan menghasilkan reminder salah.

Proyeksi `fleetone.vehicle.license` dan `fleetone.permit` dapat mempunyai `unit_license_id`. Pada daftar ini, reminder unit dipusatkan pada `fleetone.unit.license` untuk menghindari tiga pengingat atas bukti legal yang sama. Dokumen lampiran atau `fleetone.document` yang mereferensikan SIM/STNK bukan alasan membuat alert expiry kedua; hanya kekurangan bukti yang berbeda yang menjadi alert tersendiri.

Snooze reminder tidak memperpanjang masa berlaku SIM atau izin. AlertOne tidak boleh mengubah `operational_eligible`, mengabaikan compliance gate Trip, atau menyatakan kendaraan boleh berangkat ketika owner menolaknya.

### 5.5 Angsuran loan kendaraan — data tambahan yang memang diperlukan

Contoh kebutuhan bisnis: pembiayaan unit B 9123 XYZ, kreditur PT Pembiayaan Armada, angsuran ke-12 jatuh tempo 5 November 2026 senilai Rp15.500.000, saldo outstanding Rp15.500.000.

Snapshot FleetOne belum menyediakan record schedule angsuran khusus. Calon sumber dapat berupa bridge sistem finance atau model schedule baru yang disepakati; nama model belum ditetapkan pada dokumen ini. Minimal datanya:

| Data | Contoh |
|---|---|
| Company dan vehicle_id | Company pemilik pembiayaan; B 9123 XYZ |
| Kontrak/kreditur dan nomor angsuran | FIN-2026-001; angsuran 12 dari 36 |
| Due date | 05-11-2026 |
| Pokok, bunga, biaya dan total | Rincian sumber menghasilkan total Rp15.500.000 |
| Paid amount / outstanding | Rp0 / Rp15.500.000 |
| State dan payment reference | Outstanding; reference kosong sebelum dibayar |
| Responsible | Treasury company terkait |
| Reschedule/reversal reference | Bukti bila jadwal atau pembayaran berubah |

Usulan H-7 = 29 Oktober, H-3 = 2 November, H-1 = 4 November, H0 = 5 November, H+1 = 6 November. Bila rule baru diaktifkan 30 Oktober, tahap H-7 sudah memenuhi syarat dan boleh muncul sekarang; jangan mengirim tahapan masa lalu berulang-ulang.

Partial payment Rp5.000.000 masih meninggalkan Rp10.500.000, sehingga alert tetap terbuka. PO, biaya recurring native Fleet Contract, payment terms atau `contract_value` tidak membuktikan angsuran telah dibayar. Resolve mengikuti settlement/reconciliation yang sah. Bila pembayaran dibalik, bridge perlu membuka kembali atau membuat siklus koreksi yang beralasan, bukan menyembunyikan outstanding.

### 5.6 Premi asuransi dan kontrak Fleet bawaan

Premi sudah mempunyai sumber yang lebih siap: `fleetone.insurance.premium.due_date`, `paid`, `paid_date`, `amount`, `payment_reference`. Misalnya premi Rp8.000.000 jatuh tempo 15 November dan belum paid, Finance AP menerima reminder. Paid di sumber harus didukung bukti proses pembayaran; ini tidak otomatis merupakan rekonsiliasi accounting.

Native `fleet.vehicle.log.contract` memakai reminder scheduler bawaan dan expiry yang sebelumnya sudah dibahas. Jangan menjalankan email/activity native dan AlertOne untuk sasaran yang sama tanpa pembagian tugas. Pilih salah satu pengirim notifikasi, atau jadikan activity native sebagai evidence terkait alert yang sama. Migrasi reminder tidak boleh mematikan pengelolaan status kontrak yang masih dimiliki scheduler native.

### 5.7 Trip belum kembali dan inspeksi keselamatan

TRIP-2026-001 direncanakan kembali 30 Oktober pukul 17.00 WITA. Toleransi keterlambatan ditetapkan 30 menit. Pukul 17.30, jika operational phase masih Checked Out/In Transit dan belum ada Check In, Dispatcher menerima alert; Security dapat menjadi penerima tambahan. Pukul 18.00 tanpa penanganan, eskalasi ke supervisor sesuai SLA.

Saat gate check-in sah ter-post dengan meter valid, reminder belum-kembali selesai. Bila phase sudah Checked In tetapi review Complete belum dilakukan setelah dua jam, itu reminder berbeda dengan PIC Trip Manager. Jangan menunggu Completed untuk menyatakan kendaraan sudah kembali, dan jangan menutup Trip otomatis karena user acknowledge.

Temuan rem/ban tidak aman dari pre-trip langsung menjadi exception keselamatan. Pengulangan popup dapat dibatasi, tetapi validasi keberangkatan tetap ditegakkan oleh FleetOne, bukan oleh tombol Snooze pada AlertOne.

### 5.8 Stok minimum dan ban yang tidak aman

Stok oil filter tersedia 2 pcs, low level 5, high level 20. Warehouse/Purchasing menerima reminder restock dengan suggested order sesuai owner. Bila PO dibuat tetapi barang belum diterima, stok masih 2; alert low stock belum selesai. Terbitkan reminder receipt overdue yang berbeda bila PO lewat jadwal, tanpa mengulang notifikasi stok setiap baris transaksi.

Ban TIR-000287 mempunyai current tread 3,8 mm dan minimum terkonfigurasi 4,0 mm. Ini kondisi yang memerlukan tindakan segera menurut kebijakan perusahaan. Pesan harus memuat serial ban, kendaraan/posisi bila terpasang, hasil inspeksi dan rekomendasi, bukan hanya teks “ban overdue”. Nilai minimum contoh bukan ketentuan universal semua ban. Resolve mengikuti keputusan aman owner: inspeksi valid, penggantian, retread atau scrap, bukan sekadar memindahkan lokasi secara kosmetik.

## 6. Rancangan integrasi agar tidak menghasilkan spam atau keputusan salah

### 6.1 Pemilik proses dan pemilik notifikasi

FleetOne tetap menghitung due, memvalidasi transaksi, mengubah lifecycle dan menyimpan evidence. AlertOne mengelola inbox, PIC, pengiriman, Acknowledge/Snooze, escalation dan history. Bridge menghubungkan perubahan sumber dengan siklus alert.

Nama calon addon penghubung, misalnya `fleetone_alertone_bridge`, adalah **usulan**, belum merupakan addon yang dibuat pada pekerjaan ini. Core AlertOne tidak perlu diberi dependency ke semua model FleetOne.

Saat coding, pilih dua pola secara sadar:

1. **Sumber langsung:** bridge membaca owner model PM/license/fluid dan menghasilkan alertone.alert. Cocok jika kalkulasi existing FleetOne Alerts tidak lengkap untuk requirement baru.
2. **Adapter existing:** gunakan hasil/adapter fleetone_alerts yang sudah valid sebagai event sumber, lalu petakan state dan delivery ke AlertOne. Jangan mengirim dua kali melalui fleetone_alerts dan AlertOne.

Satu kebutuhan harus punya satu jalur canonical. Jangan memakai kedua pola untuk row yang sama tanpa kunci korelasi dan aturan resolusi yang jelas. Engine notifikasi lama dapat dinonaktifkan per channel/rule setelah pengujian, tanpa menghentikan proses domain yang masih diperlukan.

### 6.2 Kunci sumber, siklus dan tahapan

Simpan korelasi minimal company, kebutuhan/rule, source model, source record, siklus due dan tahap. Untuk dokumen, siklus berubah saat expiry/renewal evidence berubah. Untuk oli/PM, siklus memakai baseline service/completion dan target meter/tanggal yang stabil. Untuk stok/offline device, gunakan satu episode pelanggaran sampai pulih; reading berubah bukan alasan membuat alert baru.

Rule code pada AlertOne 19.0.1.0.6 unik global (`UNIQUE(code)`), bukan unik per company. Jika rule dibuat terpisah per company, gunakan kode berbeda, misalnya `FO_RMD_001_C21` dan `FO_RMD_001_C22`. Jangan membuat dua rule berkode sama hanya karena company berbeda.

Date evaluator existing mendukung penggantian tahap. Bridge untuk meter/condition harus secara eksplisit menutup/menggantikan tahap lama atau menaikkan alert yang sama. API create source yang diperiksa menghindari dedup key sama, tetapi tidak otomatis melaksanakan seluruh kebijakan supersession pada jalur bridge.

### 6.3 Penyelesaian dan kondisi yang hilang dari domain

Mengganti expiry ke tahun depan, mengarsipkan requirement, mengubah state, atau menutup RO dapat membuat sumber tidak lagi masuk domain rule. Evaluator tanggal yang tidak menemukan record lagi **tidak otomatis membuktikan alert lama sudah resolved**.

Bridge harus merekonsiliasi alert terbuka dengan sumber: resolved karena bukti selesai, cancelled karena requirement sah dibatalkan, atau exception karena sumber hilang/tidak bisa dibaca. Jangan menafsirkan record hilang akibat ACL/company salah sebagai sukses.

Acknowledge = petugas menerima tugas. Snooze = menunda pengiriman untuk waktu terbatas. Close popup = menutup tampilan. Dismissed = keputusan berhenti menindaklanjuti dengan alasan sesuai kewenangan. Tidak satu pun otomatis menggantikan bukti servis, pembayaran atau perpanjangan.

### 6.4 Data quality, unit Sold dan perubahan owner

- Due yang tidak dapat dihitung akibat meter/baseline kosong harus menghasilkan Data Review, bukan status Normal dan bukan tanggal due buatan.
- Computed field yang tidak stored/searchable dibaca melalui ORM/adapters owner; jangan menaruhnya dalam SQL/domain yang tidak didukung.
- Notifikasi maintenance baru untuk unit Sold umumnya dihentikan/cancelled sesuai kebijakan. **Kewajiban finance, klaim asuransi, denda, atau temuan historis tidak otomatis hilang karena kendaraan Sold.** Filter harus per jenis reminder.
- Unit Retired/Out of Service mungkin masih memerlukan kalibrasi alat terlepas, warranty claim, penyelesaian insiden atau kontrak. Jangan memakai satu filter “active vehicle only” untuk seluruh katalog.
- Ketika PIC pindah, user nonaktif atau hak company berubah, reassignment dan recipient snapshot AlertOne harus direkonsiliasi. Penerima harus dapat membuka source sesuai ACL; link alert tidak boleh membocorkan data lintas company.
- Perubahan data source tidak dilakukan dengan sudo umum hanya supaya alert bisa ditutup. Hak baca evaluasi dan hak transaksi bisnis adalah hal berbeda.

### 6.5 Escalation dan pengiriman

Tetapkan perbedaan SLA **belum acknowledge** dengan SLA **belum selesai**. Untuk SIM expired, oli overdue dan ban tidak aman, acknowledgement dapat menghentikan popup berulang tertentu tetapi supervisor masih perlu mengetahui risiko yang belum selesai. Jika escalation engine existing tidak mendukung kombinasi SLA yang dipilih secara langsung, bridge perlu aturan tambahan; jangan mengklaim semua variasi telah tersedia.

Usulan jalur: operator/PIC → supervisor domain → Fleet Manager/Finance Manager sesuai risiko. Maintenance dan tagihan jangan otomatis ditujukan ke HR, begitu pula medical jangan disebar ke Warehouse. Ringkas beberapa alert Info/Warning dalam digest; batasi popup Critical agar tetap terbaca dan tidak menjadi kebisingan.

Periksa delivery gagal, alamat email kosong, penerima tanpa user, dan popup yang tidak diterima karena user offline. Sticky popup bukan bukti user sudah membaca. History/delivery merupakan evidence terpisah dari acknowledgement dan penyelesaian.

## 7. Urutan implementasi yang disarankan

| Batch | Fokus | Hasil yang harus dapat diuji |
|---|---|---|
| 1 | SIM, STNK/pajak/KIR, PM/oli mesin/gardan/transmisi, meter quality | Reminder kritis pertama benar, satu sumber canonical, renewal/completion meresolve siklus lama |
| 2 | Trip/Gate, tickler, RO/workshop, ban, recall | Keterlambatan dan keselamatan bergerak sesuai tahap operasional; tidak menutup transaksi otomatis |
| 3 | Premi, polis, kontrak, denda, stock/parts/BBM, alat | Kewajiban outstanding dan stok aktual menentukan alert; bukan hanya ada PO atau note |
| 4 | Component lifecycle/warranty, compliance, vendor, payroll readiness, integrations | Alert aset individual dan pengecualian enterprise terhubung ke PIC yang tepat |
| 5 | Loan/cicilan, invoice AP/AR, pembayaran gaji, expiry lot dan deadline RMA | Sumber finance/stock tambahan ditetapkan dan direkonsiliasi; tidak membuat reminder dari data yang belum ada |

Batch bukan jumlah addon yang harus dibuat. Beberapa kebutuhan cukup konfigurasi Date Rule, sebagian membutuhkan bridge domain, dan sebagian menunggu data baru. Mulai dari sumber yang berkualitas; jangan menunggu semua kebutuhan G selesai untuk mengaktifkan reminder P1 yang sudah siap.

## 8. Data konfigurasi yang perlu disiapkan sebelum coding integrasi

Untuk tiap kebutuhan yang dipilih, tetapkan: company; jenis unit/driver/komponen; source canonical; field tanggal/meter dan satuannya; interval/ambang owner; pengecualian lifecycle; timezone; PIC user/team; penerima tambahan; kanal; tahap severity; interval repeat; batas Snooze; SLA acknowledgement dan penyelesaian; escalation; bukti resolve; kunci dedup/siklus; serta owner yang boleh melakukan koreksi.

Contoh sederhana: kebutuhan ganti oli mesin Company 21, source requirement ID tertentu, team Maintenance Planner, reminder awal in-app/digest, due-soon popup+activity, overdue eskalasi supervisor. Ketika servis ter-post, bridge memverifikasi siklus sudah berpindah sebelum menyelesaikan alert lama.

Financial schedule tambahan memerlukan juga nominal, saldo, status paid/partial/unpaid, referensi settlement dan reversal. Template yang hanya mempunyai due_date tidak cukup untuk menentukan kewajiban pembayaran masih terbuka.

## 9. UAT minimum integrasi

1. Tanggal trigger H-30/H-7/H0/H+1 tepat pada timezone yang dipilih; rule baru tidak membanjiri tahap lama.
2. Uji salah satu kilometer/jam/kalender mencapai batas terlebih dahulu, termasuk penggantian meter/offset dan satuan.
3. Oli mesin selesai tidak mereset oli gardan/transmisi; top-up tidak salah dianggap replacement.
4. Membuat RO, PO atau acknowledge tidak otomatis menyelesaikan kewajiban yang belum selesai.
5. Renewal dan source yang keluar dari domain menutup/mengganti siklus alert lama secara benar.
6. Simulasi dua cron/event bersamaan tidak membuat duplikat; partial payment tidak dianggap lunas.
7. Stage baru menggantikan stage lama pada Date dan Bridge dengan perilaku yang konsisten.
8. Rule dari dua company berkode berbeda, PIC/recipient dan link sumber tidak bocor lintas company.
9. User offline, email gagal, Snooze, Dismissed dan perubahan PIC mempunyai hasil/history yang jelas.
10. Unit Sold menghentikan reminder operasional yang tidak relevan tetapi tidak menghapus loan, denda atau klaim yang masih terbuka.
11. Driver tanpa user tetap dapat ditangani HR yang berwenang; tidak ada akses portal/push yang diasumsikan otomatis.
12. Due/baseline kosong, cron gagal dan antrean terlalu lama menimbulkan alert data quality/monitoring, bukan “semua aman”.

## 10. Referensi source dan batas hasil

Pemeriksaan katalog menggunakan field declaration dan inheritance pada composite FleetOne, termasuk mixin `fleetone.document.mixin`, `fleetone.license.cert.mixin`, dan `fleetone.license.mixin`. Contoh utama: `fleetone_fluid/models`, `fleetone_pm/models`, `fleetone_component/models`, `fleetone_license/models`, `fleetone_license_cert/models`, `fleetone_tire/models`, `fleetone_insurance/models`, `fleetone_trip/models`, `fleetone_alerts/models`, `fleetone_tool_inventory/models`, `fleetone_tool/models` dan domain lain yang dicantumkan pada indeks bukti di bagian berikut.

Field D/B telah diperiksa keberadaannya pada deklarasi source atau inheritance yang ditelusuri. Kode N/G sengaja tidak diklaim sebagai field custom yang sudah lengkap; core Odoo/provider terkait perlu verifikasi saat implementasi. Pemetaan tipe dokumen, produk, policy, master company, role dan data aktual database tidak dapat ditentukan hanya dari source.

Tidak ada perubahan addon, pembuatan rule database, email, popup atau automation yang dijalankan pada pekerjaan penyusunan daftar ini. Tidak ada tes runtime Odoo/PostgreSQL. Ambang dan interval dalam contoh adalah rancangan konfigurasi, bukan klaim semua reminder sudah aktif atau standar universal untuk semua kendaraan.

## 11. Indeks bukti pemetaan model

Indeks berikut memudahkan pengembang menelusuri sumber saat membangun bridge. Ini bukan daftar file yang harus diubah semuanya. Field inherited tetap harus dicek pada registry akhir saat runtime.

| Model | Contoh lokasi source dalam composite / paket |
|---|---|
| `alertone.alert.rule` | `alertone/models/alert_rule.py (ZIP AlertOne 19.0.1.0.6)` |
| `fleet.vehicle` | `fleetone_payroll_time/models/fleet_vehicle_inherit.py`, `fleetone_ai_predictive/models/predecessor_inherit.py`, `fleetone_vehicle/models/vehicle_governance.py` |
| `fleetone.alert.rule` | `fleetone_alerts/models/alert_rule.py` |
| `fleetone.assignment` | `fleetone_payroll_time/models/assignment_inherit.py`, `fleetone_trip/models/assignment_inherit.py`, `fleetone_tool/models/assignment_inherit.py` |
| `fleetone.compliance.audit` | `fleetone_compliance/models/compliance_audit.py` |
| `fleetone.compliance.certification` | `fleetone_alerts/models/compliance_certification_inherit.py`, `fleetone_compliance/models/compliance_certification.py` |
| `fleetone.compliance.incident` | `fleetone_compliance/models/compliance_incident.py` |
| `fleetone.compliance.task` | `fleetone_alerts/models/compliance_task_inherit.py`, `fleetone_compliance/models/compliance_task.py` |
| `fleetone.compliance.violation` | `fleetone_compliance/models/compliance_violation.py` |
| `fleetone.component.policy` | `fleetone_component/models/component_service_lifecycle.py` |
| `fleetone.component.registry` | `fleetone_documents/models/component_inherit.py`, `fleetone_component/models/component_service_lifecycle.py`, `fleetone_component/models/component_registry.py` |
| `fleetone.component.service` | `fleetone_component/models/component_service_lifecycle.py` |
| `fleetone.contract` | `fleetone_alerts/models/contract_inherit.py`, `fleetone_contract/models/contract.py`, `fleetone_insurance/models/contract_inherit.py` |
| `fleetone.document` | `fleetone_repair/models/document.py`, `fleetone_documents/models/document.py`, `fleetone_documents/models/document_enterprise.py` |
| `fleetone.driver.certification` | `fleetone_license_cert/models/driver_certification_enterprise.py`, `fleetone_license_cert/models/driver_certification.py`, `fleetone_documents/models/license_cert_inherit.py` |
| `fleetone.driver.license` | `fleetone_license_cert/models/driver_license.py`, `fleetone_license_cert/models/driver_license_enterprise.py`, `fleetone_documents/models/license_cert_inherit.py` |
| `fleetone.driver.medical` | `fleetone_license_cert/models/driver_medical.py`, `fleetone_documents/models/license_cert_inherit.py` |
| `fleetone.driver.training` | `fleetone_license_cert/models/driver_training.py`, `fleetone_payroll_time/models/training_inherit.py`, `fleetone_documents/models/license_cert_inherit.py` |
| `fleetone.driver.violation` | `fleetone_violation/models/driver_violation.py` |
| `fleetone.employee.license` | `fleetone_license/models/employee_license_compat.py` |
| `fleetone.fluid.requirement` | `fleetone_fluid/models/fluid_requirement.py` |
| `fleetone.fluid.ticket` | `fleetone_fluid/models/fluid_ticket.py`, `fleetone_fluid/models/fluid_service.py` |
| `fleetone.fuel.import.line` | `fleetone_fuel/models/import_batch.py` |
| `fleetone.fuel.tank` | `fleetone_fuel/models/fuel_tank.py` |
| `fleetone.fuel.tank.receipt` | `fleetone_fuel/models/tank_receipt.py` |
| `fleetone.fuel.ticket` | `fleetone_fuel/models/fuel_ticket.py`, `fleetone_pm/models/fuel_ticket_inherit.py`, `fleetone_tire/models/fuel_extension.py` |
| `fleetone.insurance.claim` | `fleetone_insurance/models/insurance_claim.py` |
| `fleetone.insurance.policy` | `fleetone_alerts/models/insurance_policy_inherit.py`, `fleetone_insurance/models/insurance_policy.py`, `fleetone_compliance/models/insurance_policy_inherit.py` |
| `fleetone.insurance.policy.coverage` | `fleetone_insurance/models/insurance_policy_coverage.py` |
| `fleetone.insurance.premium` | `fleetone_insurance/models/insurance_premium.py` |
| `fleetone.integration.event` | `fleetone_integration/models/integration_event.py` |
| `fleetone.inventory.master` | `fleetone_inventory/models/inventory_master.py` |
| `fleetone.inventory.transfer` | `fleetone_transfer/models/transfer.py` |
| `fleetone.mobile.sync` | `fleetone_mobile/models/mobile_sync.py` |
| `fleetone.payroll.period` | `fleetone_payroll_time/models/payroll_period.py`, `fleetone_violation/models/payroll_period_inherit.py` |
| `fleetone.recall.campaign` | `fleetone_recall/models/recall_campaign.py`, `fleetone_maintenance_recall/models/recall_campaign_inherit.py` |
| `fleetone.recall.unit.line` | `fleetone_recall/models/recall_unit_line.py` |
| `fleetone.repair.order` | `fleetone_payroll_time/models/repair_order_inherit.py`, `fleetone_ai_predictive/models/predecessor_inherit.py`, `fleetone_repair/models/vehicle_sold_guard.py` |
| `fleetone.reporting.schedule` | `fleetone_reporting/models/report_schedule.py` |
| `fleetone.supplies.tx` | `fleetone_supplies/models/supplies_transaction.py` |
| `fleetone.tire` | `fleetone_ai_predictive/models/predecessor_inherit.py`, `fleetone_tire/models/tire_catalogue_asset.py`, `fleetone_tire/models/tire.py` |
| `fleetone.tire.inspection` | `fleetone_tire/models/tire_inspection.py` |
| `fleetone.tool.assignment.line` | `fleetone_tool/models/tool_assignment_line.py` |
| `fleetone.tool.inventory` | `fleetone_tool_inventory/models/tool_inventory.py`, `fleetone_tool/models/tool_inventory_inherit.py` |
| `fleetone.tool.kit` | `fleetone_tool/models/tool_kit.py`, `fleetone_contract/models/tool_kit_inherit.py` |
| `fleetone.tracker.history` | `fleetone_alerts/models/tracker_history_inherit_alerts.py`, `fleetone_tracker/models/tracker_history.py`, `fleetone_contract/models/tracker_history_inherit_contract.py` |
| `fleetone.trip` | `fleetone_payroll_time/models/trip_inherit.py`, `fleetone_trip/models/vehicle_sold_guard.py`, `fleetone_trip/models/trip_resource_defaults.py` |
| `fleetone.trip.expense` | `fleetone_trip/models/trip_expense.py` |
| `fleetone.trip.stop` | `fleetone_trip/models/trip_stop.py` |
| `fleetone.unit.license` | `fleetone_documents/models/license_inherit.py`, `fleetone_license/models/unit_license_enterprise.py`, `fleetone_license/models/unit_license.py` |
| `fleetone.vehicle.meter` | `fleetone_meter/models/meter.py` |
| `fleetone.vehicle.meter.line` | `fleetone_pm/models/meter_reading_inherit.py`, `fleetone_meter/models/meter_reading.py`, `fleetone_tire/models/meter_extension.py` |
| `fleetone.vehicle.pm.schedule` | `fleetone_repair/models/service_record.py`, `fleetone_repair/models/pm_schedule.py`, `fleetone_pm/models/service_policy.py` |
| `fleetone.vehicle.tickler` | `fleetone_trip/models/tickler_inherit.py`, `fleetone_repair/models/tickler.py`, `fleetone_recall/models/tickler_inherit.py` |
| `fleetone.vehicle.tracker.device` | `fleetone_tracker/models/tracker_device.py` |
| `fleetone.vendor.contract` | `fleetone_contract/models/vendor_contract_inherit.py`, `fleetone_vendor/models/vendor_cron.py`, `fleetone_vendor/models/vendor_governance.py` |
| `fleetone.workshop.order` | `fleetone_workshop/models/workshop_order.py`, `fleetone_tool/models/workshop_order_inherit.py`, `fleetone_maintenance_history/models/workshop_order.py` |

### Identitas baseline dan pemeriksaan dokumen

- SHA-256 FleetOne: `acda72513e0ea351c854046e5dcedeaa2cb8c8121e75de55e596fe1e344c5276`.
- SHA-256 ZIP AlertOne: `19c9ca339db87708bad6354672eabe2d7ebcaaa65c2824c4c7d5f94bef5012d3`.
- 116 ID unik; seluruh model/field D/B dalam katalog lolos pemeriksaan deklarasi/inheritance source (create_date/write_date adalah field akses ORM standar). Pemeriksaan ini tidak membuktikan field computed searchable, tidak menguji data aktual, dan bukan tes runtime.
