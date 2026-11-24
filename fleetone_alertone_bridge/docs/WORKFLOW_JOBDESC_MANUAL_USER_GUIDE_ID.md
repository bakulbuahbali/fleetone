# FleetOne × AlertOne
## Workflow · Job Description · Manual Book · User Guide

Versi addon 19.0.1.0.0 · 1 November 2026 · WITA / Asia/Makassar.

Panduan ini menjelaskan addon `fleetone_alertone_bridge` pada source FleetOne terbaru yang Anda lampirkan. Nama menu mengikuti label source agar mudah dicocokkan pada layar. Contoh data merupakan latihan pengisian, bukan transaksi yang otomatis dimasukkan ke database.

## 1. Apa yang berubah bagi user

FleetOne tetap dipakai untuk bekerja: mengisi meter, melakukan inspeksi, mencatat ganti oli, memperpanjang izin, menutup pekerjaan atau memvalidasi pembayaran. AlertOne menjadi tempat user mengetahui pekerjaan yang perlu diperhatikan dan menindaklanjuti pengingatnya.

Contoh: kendaraan **TRK-0287 / B 9123 XYZ** mempunyai penggantian oli berikutnya pada **135.587 km atau 14 April 2027**, mana yang lebih dahulu. Saat status requirement memasuki ambang pemilik datanya, bridge membuat alert dengan referensi sumber. User membuka alert, membaca alasannya dan menekan Open Source untuk menuju requirement yang bersangkutan. Menekan Acknowledge hanya menyatakan alert sudah diketahui; jadwal oli tidak berubah.

Alur umumnya:

1. Owner FleetOne menyimpan keadaan sebenarnya.
2. Bridge mengevaluasi sumber menggunakan evaluator yang ditentukan untuk satu company.
3. Kondisi yang memenuhi rule membentuk satu episode dan alert pada stage yang sesuai.
4. AlertOne mengirim melalui channel yang dikonfigurasi.
5. PIC menindaklanjuti pada form sumber.
6. Evaluasi berikutnya membaca perubahan sumber, lalu menyelesaikan alert yang kondisinya sudah tidak berlaku.

Bridge tidak mengubah status kendaraan, menutup temuan, mengganti reading Meter, memposting pengeluaran stock, menyetujui RO atau menandai angsuran sudah dibayar.

> [SCREENSHOT BR-01] Home → Fleet Analytics → FleetOne Reminders, menampilkan Alerts, Catalogue, Bindings, Episodes dan Runs.

## 2. Siapa mengerjakan apa

| Peran | Tanggung jawab | Contoh hasil |
|---|---|---|
| Fleet Manager | Menentukan titik pengingat, PIC dan prioritas; memastikan aturan cocok dengan proses perusahaan | Ganti oli, inspeksi wajib dan dokumen operasional mempunyai pengelola |
| Reminder Manager / IT | Menyiapkan binding, company, evaluator, recipient, threshold dan channel | Binding Validated dan Preview sebelum Active |
| Fleet Admin | Memperbarui data armada, STNK, KIR, izin dan Meter | Tanggal serta status owner benar, bukan sekadar menutup alert |
| HR / Driver Admin | Mengelola SIM, sertifikasi dan medical sesuai kewenangan | Clearance dan masa berlaku benar; hasil medis tidak dibagikan ke semua user |
| Maintenance Planner | Menindaklanjuti PM, fluid, component dan ban | Pekerjaan yang sah memperbarui baseline dan histori |
| Inspection / Workshop Supervisor | Menangani temuan, RO, re-inspection dan review | Temuan kritis diselesaikan melalui workflow keselamatan |
| Finance | Memastikan premi, denda atau invoice benar-benar terselesaikan | Saldo/status pembayaran owner berubah berdasarkan bukti |
| Dispatcher / Security | Menindaklanjuti keterlambatan berangkat, check-in dan inspeksi perjalanan | Kejadian aktual dicatat pada Trip, bukan direkayasa di alert |
| Alert Recipient | Membaca, acknowledge, snooze atau meneruskan sesuai kewenangan | Tanggung jawab alert jelas, sumber tetap menjadi bukti bisnis |

Role Reminder Manager tidak otomatis memberikan semua hak operasional FleetOne. Evaluator memerlukan hak baca domain yang dievaluasi; assignee memerlukan hak baca sumbernya. Hanya System Administrator boleh menentukan evaluator selain dirinya sendiri.

## 3. Memahami empat layar utama

**Reminder Catalogue** merupakan daftar kebutuhan yang sudah disetujui. Anda dapat mencari kode, kategori atau sumber. Definisi adapter dilindungi dari perubahan langsung melalui UI/RPC.

**Company Reminder Bindings** adalah pengaturan penerapan kebutuhan tersebut untuk sebuah company. Satu kode katalog mempunyai satu binding per company. Company berbeda dapat mempunyai PIC, recipient dan threshold berbeda.

**Condition Episodes** menyimpan apakah kondisi sumber masih aktif atau sudah clear. Episode tetap menunjukkan Condition Active walaupun user menutup alert secara manual dan sumber belum berubah. Jadi penutupan notifikasi tidak menyamarkan kondisi bisnis.

**Evaluation Runs** adalah bukti engine bekerja: kapan berjalan, siapa evaluatornya, berapa kandidat/alert/resolusi/error, dan record apa yang memerlukan perhatian.

## 4. Menyiapkan company pertama

### 4.1 Membuka wizard

Buka **Home → Fleet Analytics → FleetOne Reminders → Prepare Company Reminders**.

Contoh isian:

| Field | Nilai latihan | Arti |
|---|---|---|
| Company | PT Nusantara Logistics | Lingkup perusahaan yang dievaluasi |
| Timezone | Asia/Makassar | Jam kalender untuk reminder Date |
| Evaluator | Fleet Reminder Reader | Identitas yang memiliki role baca sumber |
| Assigned User | Supervisor Fleet Denpasar | Penanggung jawab awal alert |
| Recipient Groups | Fleet Denpasar; Maintenance | Kelompok AlertOne yang sudah disiapkan |
| Legacy/native reminder overlap reviewed | Ya, setelah diperiksa | Menyatakan pengelola telah memeriksa pengirim reminder lain |
| Overlap Note | Scope STNK/PM lama dihentikan oleh pengelola; reminder lain tetap digunakan | Catatan keputusan migrasi yang nyata |
| Catalogue | Pilih lima kode untuk pilot | Jangan memulai dari semua kategori jika data owner belum siap |

Pilihan pilot yang mudah dibaca:

- FO-RMD-005 — STNK.
- FO-RMD-013 — Ganti oli mesin.
- FO-RMD-073 — Premi belum dibayar.
- FO-RMD-117 — Kewajiban inspeksi belum dilakukan.
- FO-RMD-118 — Temuan kritis / Safety Hold.

Tekan **Prepare / Reuse Company Bindings**. Sistem membuat Draft atau membuka kembali binding company/katalog yang sudah ada. Konfigurasi lama tidak ditimpa saat Prepare diulang.

Wizard tidak mematikan reminder FleetOne lama atau cron native secara otomatis. Review dan tindakan pada pengirim lama tetap dilakukan oleh pengelolanya. Menjalankan dua engine untuk titik yang sama dapat menghasilkan dua notifikasi; deduplikasi bridge hanya berlaku untuk alert yang dikelola bridge dan scope kategori eksklusifnya.

> [SCREENSHOT BR-02] Wizard Prepare dengan company, evaluator, PIC, recipient dan katalog pilot.

### 4.2 Membaca hasil Draft

Buka **Home → Fleet Analytics → FleetOne Reminders → Company Reminder Bindings**, kemudian pilih satu baris.

Pada header tersedia **Validate**, **Preview Candidates**, **Activate**, **Evaluate Now**, dan **Pause / Edit** sesuai state dan role. Statusbar menunjukkan Draft, Validated, Active, Paused. Smart button **Alerts** dan **Runs** membuka daftar terkait.

Validate yang gagal tidak memaksakan binding menjadi aktif. State tetap Draft, dan alasan ditampilkan pada Validation Message, misalnya “selector belum diisi”, “field sumber belum terpasang”, “assignee belum punya akses”, atau “objek owner belum tersedia”.

## 5. Konfigurasi form Binding

### 5.1 Identitas dan tanggung jawab

| Field | Contoh | Catatan |
|---|---|---|
| Name | Oli Mesin — Armada Denpasar | Nama yang tampil pada alert |
| Catalogue | FO-RMD-013 | Tidak diubah setelah record terbentuk |
| Company | PT Nusantara Logistics | Identitas owner tetap |
| Source Model | fleetone.fluid.requirement | Mengikuti katalog, bukan diisi sembarang |
| Timezone | Asia/Makassar | Untuk tanggal tanpa jam |
| Evaluator | Fleet Reminder Reader | Mempunyai role baca Fluid Requirement dan company yang benar |
| Assigned User | Planner Maintenance | Mempunyai AlertOne User dan hak baca record sumber |
| Additional Recipient Users | Workshop Supervisor | Tambahan penerima internal yang berhak |

Apabila evaluator/assignee dinonaktifkan, company access dicabut, atau role sumber tidak memadai, konfigurasi/evaluasi harus diperbaiki. Engine tidak menganggap akses yang gagal sebagai bukti pekerjaan selesai.

### 5.2 Recipients and Delivery

Pilih Recipient Groups yang shared atau milik company yang sama. Penerima actual adalah assignee, user tambahan dan anggota group yang memenuhi akses. Kontak tanpa akun internal, user nonaktif, atau user tanpa akses sumber tidak dikirimi reminder bridge.

Channel yang tersedia:

| Channel | Yang diterima user | Kebutuhan |
|---|---|---|
| In-App | Record pada AlertOne | Login dan role AlertOne |
| Popup | Notifikasi interaktif pada browser | Browser terhubung dan bus/setting popup AlertOne aktif |
| Odoo Activity | Aktivitas tindak lanjut di AlertOne | User internal yang tepat |
| Email | Pesan melalui outgoing mail Odoo | SMTP/antrean mail berjalan |

**Reminder Minutes** mengatur jarak pengingat selanjutnya melalui AlertOne. Contoh 1440 berarti sekitar satu hari, mengikuti waktu evaluasi reminder dan scheduler core.

**Reopen After Hours** mengatur apakah alert yang sudah ditutup manual akan dibuka kembali jika kondisi sumber tetap aktif. Nilai **0** menghormati penutupan manual sampai source cycle/stage berubah; episode tetap Condition Active. Contoh nilai **24** meminta pemeriksaan ulang setelah 24 jam sejak perubahan alert terakhir. Acknowledge dan Snooze tetap mengikuti lifecycle native AlertOne.

Foto, detail medis, password, payload integrasi dan dokumen rahasia tidak disalin mentah ke pesan bridge. Untuk medical, alert memakai referensi record dan penjelasan umum; PIC yang berhak membuka sumber untuk melihat rincian. Email yang sudah terkirim dan histori AlertOne tetap merupakan rekaman notifikasi; pencabutan akses sumber tidak menarik kembali email lama. Histori AlertOne mengikuti scope tanggung jawab/team core, sedangkan akses Open Source selalu diperiksa lagi.

### 5.3 Scope and Thresholds

| Field | Contoh | Dipakai untuk |
|---|---:|---|
| Date Deadline Basis | Primary expiry / business deadline | Memakai expiry/end sebagai deadline utama; Earliest memilih tanggal aksi/notice/review terawal yang tersedia |
| Lead Days | 30 | Mulai window Date reminder sebelum due |
| Soon Days | 7 | Stage berikutnya menjelang due |
| SLA Hours | 24 | Keterlambatan terhadap anchor pekerjaan |
| Evaluation Minutes | 15 | Jarak evaluasi binding |
| Distance Margin | 2000 | Margin jarak untuk adapter numeric yang memang memakainya; satuan mengikuti owner |
| Hours Margin | 50 | Margin jam untuk warranty |
| Tread Margin | 1 | Selisih mm di atas minimum tread depth |
| Age Days | 1825 | Kebijakan inspeksi usia kalender ban; angka latihan, bukan standar pabrikan |
| Variance Percent | 20 | Deviasi terhadap average cost pada adapter harga |

**Fluid dan PM memakai due status dari owner**. Mengubah Distance Margin pada binding tidak mengganti interval/toleransi Fluid Requirement atau PM Schedule. Perubahan kebijakan maintenance dilakukan di modul pemilik datanya.

Default Primary membedakan akhir masa berlaku dari tanggal pemberitahuan renewal. Pilihan Earliest digunakan bila PIC memang ingin menindaklanjuti deadline notice/renewal/review yang lebih awal; Overdue pada pilihan itu berarti deadline aksi terlewati, bukan otomatis izin/polis sudah tidak berlaku.

Date tanpa jam dinormalisasi ke 08:00 pada timezone binding. Pada hari due, status Date adalah Due, bukan otomatis Overdue sejak pukul 08:01; Overdue Date dimulai pada tanggal lokal berikutnya. Datetime seperti expected return/check-in mempunyai batas jam nyata dan dapat overdue setelah jam tersebut terlewati.

> [SCREENSHOT BR-03] Binding Draft dengan PIC, channels dan threshold.

## 6. Memilih kategori secara jelas

### 6.1 STNK, pajak, KIR dan izin

FO-RMD-005 sampai 008 menggunakan register `fleetone.unit.license` yang sama. Karena itu pilih **Vehicle License Types** yang sesuai pada tab Scope and Thresholds.

Contoh:

| Kode | License Types |
|---|---|
| 005 | STNK |
| 006 | Pajak Kendaraan Tahunan |
| 007 | KIR |
| 008 | Izin Operasi; Izin Rute |

Master tersebut harus sesuai data perusahaan. Jangan menentukan jenis hanya dengan menebak teks nama dokumen. Tanggal pajak tahunan yang berbeda dari akhir STNK harus mempunyai record owner tersendiri.

### 6.2 Oli dan titik servis

Untuk FO-RMD-013, isi **Service Points** dengan nilai yang sama persis dengan Service Point pada requirement, satu nilai per baris. Contoh `Engine Oil`. Untuk oli gardan, gunakan binding FO-RMD-014 dengan nilai actual seperti `Differential Rear` dan `Differential Front`.

Filter ini exact, bukan pencarian kata otomatis. Jika owner memakai `ENGINE OIL`, gunakan nilai tersebut; jangan menganggap semuanya akan diubah huruf besar/kecil oleh bridge.

### 6.3 PM berdasarkan Repair Code

FO-RMD-029 dapat dipakai untuk PM umum. Kode 030–035 memisahkan filter, belt, rem dan rotasi/spooring. Pilih **PM Repair Codes** pada binding khusus.

Jika binding umum mencakup semua schedule, jangan sekaligus membuat scope khusus yang tumpang tindih. Anda dapat mempersempit scope umum lewat **Selector Domain**, misalnya mengecualikan kode yang sudah ditangani binding khusus.

Selector Domain adalah fitur lanjutan berupa literal domain Odoo, bukan tempat menulis Python. Contoh struktur:

```text
[('repair_code_id', 'not in', [31, 32])]
```

Angka 31/32 hanya contoh ID; gunakan ID master sebenarnya. Pengisian Service Points, Vehicle License Types dan PM Repair Codes sudah cukup untuk banyak kebutuhan tanpa menulis domain.

Bridge memeriksa overlap kategori saat aktivasi. Apabila record baru kemudian cocok dengan beberapa binding dalam keluarga yang sama, satu binding pemilik dipilih secara deterministik agar tidak menghasilkan alert kategori ganda. Tetap perbaiki selector; arbitration bukan pengganti klasifikasi master yang benar.

> [SCREENSHOT BR-04] Scope STNK melalui pilihan License Types dan scope oli melalui Service Points.

## 7. Validate → Preview → Activate

Tekan **Validate** setelah pengaturan lengkap. State Validated berarti kontrak model/field serta konfigurasi dapat dipakai. Ini bukan bukti SMTP berhasil dan bukan sertifikasi semua data sumber sudah benar.

Tekan **Preview Candidates**. Sistem membaca maksimum 100 record pada batch preview, mencatat calon alert dan stage, tetapi **tidak membuat alert maupun episode live**. Buka detail run melalui tombol Open Source untuk memeriksa record aktual.

Contoh output preview:

| Ukuran | Nilai latihan |
|---|---:|
| Mode | Preview |
| Evaluated | 20 |
| Candidates | 3 |
| Alerts Created | 0 |
| Errors | 0 |

Jika ada Error, baca log dan periksa source ACL/kontrak. Jangan menganggap semua record yang tidak terbaca sebagai normal. Evaluasi hanya dapat mencakup record yang terlihat bagi evaluator pada company yang dipilih.

Tekan **Activate**. Sistem membuat satu rule AlertOne dengan kode company-specific seperti `FOB-C21-FO-RMD-013`. Rule bertipe **Condition (Bridge)** agar date engine core tidak mengevaluasi sumber yang sama lagi sebagai rule tanggal.

Gunakan **Evaluate Now** untuk uji live yang disengaja. Setelah Active, jadwal bridge melanjutkan evaluasi berikutnya. **Pause / Edit** menghentikan evaluasi/notifikasi bridge pada binding tersebut dan membuka pengaturan untuk diedit. Setelah edit, Validate dan Activate lagi.

> [SCREENSHOT BR-05] Run Preview dengan kandidat dan tombol Open Source.

## 8. Contoh oli mesin: whichever comes first

Data owner:

| Informasi | Nilai latihan |
|---|---|
| Unit | TRK-0287 / B 9123 XYZ |
| Service Point | Engine Oil |
| Last replacement | 14-10-2026 @ 125.587 km |
| Interval | 10.000 km / 6 bulan |
| Next due | 135.587 km / 14-04-2027 |
| Current | 134.950 km |
| Remaining | 637 km |

Misalnya owner mempunyai Upcoming ≤2.000 km dan Due Soon ≤500 km. Dengan sisa 637 km, **Upcoming** adalah status yang benar. Saat current menjadi 135.100 km, sisa 487 km masuk Due Soon. Jika meter melewati due lebih dahulu daripada tanggal, owner memberi status due/overdue dan bridge mengikutinya.

Contoh output alert: **FO-RMD-013 — Oli Mesin — [referensi requirement]**, stage mengikuti status owner. Pesan mencantumkan titik servis, next due, dan sisa pemakaian yang tersedia. Jika replacement sah diposting, baseline/next due berubah; evaluasi berikutnya mengakhiri episode lama atau memulai siklus baru sesuai kondisi sebenarnya.

Top-up tidak otomatis dianggap replacement. Menutup alert tidak mengurangi stock oli atau menambah histori servis.

## 9. Contoh STNK dan SIM

STNK mempunyai expiry **30 November 2026**, lead 30 hari, soon 7 hari. Pada 1 November, ia berada dalam window reminder. Pada tanggal due lokal, stage Due; tanggal sesudahnya Overdue jika sumber masih memenuhi kondisi aktif/expired dan belum diperbarui.

Contoh user menerima popup dan memilih **Acknowledge**. Alert berubah menjadi Acknowledged, tetapi expiry source tetap 30 November. Fleet Admin membuka Source, menjalankan renewal sesuai modul License, memasukkan bukti dan expiry baru. Bridge menyelesaikan alert setelah kondisi lama tidak lagi berlaku.

Jika perusahaan membuat record lisensi baru, record lama harus ditutup/diarsipkan sesuai proses owner. Bridge tidak menganggap adanya record baru sebagai bukti semua lisensi lama sudah selesai.

SIM menggunakan sumber driver license dengan pola sama. Penerima harus mempunyai akses sumber driver license; jangan menggunakan group notifikasi umum untuk semua dokumen personel.

## 10. Contoh Digital Inspections

### 10.1 Kewajiban belum dilakukan

Inspection Plan menghasilkan task due **2 November 2026 07:00 WITA**. FO-RMD-117 mengevaluasi task Pending. Jika window masuk, alert dibuat. Setelah user membuka Inspection Obligation → Open Inspection → mengisi dan memposting inspeksi, task menjadi Inspected dan alert kewajiban dapat selesai.

Inspeksi yang diposting dapat Fail. Kewajiban “sudah diperiksa” selesai, tetapi temuan keselamatan tetap hidup.

### 10.2 Temuan kritis

Inspeksi ban mencatat retak dan menghasilkan Tickler `di_finding=True`, `di_critical=True`, status Open. FO-RMD-118 menghasilkan **Critical**. Jika manager menunda temuan tersebut, alert kritis dan safety hold tetap relevan karena Deferred bukan Verified.

Perbaikan, penutupan RO, pemeriksaan ulang dan review tetap dikerjakan melalui workflow Digital Inspections. Setelah source di_status menjadi Verified atau Repair Not Required melalui keputusan manager yang sah, kondisi FO-RMD-118 clear. Acknowledge/Snooze/Dismiss tidak menghilangkan safety hold kendaraan.

### 10.3 Pekerjaan menunggu verifikasi dan penundaan

FO-RMD-119 mengevaluasi temuan Review yang sudah melewati SLA. `write_date` adalah proksi saat perubahan terakhir, bukan timestamp murni masuk tahap; pengeditan lain dapat menggeser proksi. Pilih SLA dengan memahami batas ini.

FO-RMD-120 mengingatkan tanggal review deferral. Draft inspeksi yang tertahan dipantau FO-RMD-121, item gagal tanpa Tickler oleh 122, dan plan generator tertinggal oleh 123.

Generic Tickler reminder FO-RMD-058 mengecualikan temuan Digital Inspections agar tidak menggandakan kondisi yang sudah mempunyai reminder khusus.

> [SCREENSHOT BR-06] Critical alert dari temuan inspeksi dan Open Source ke Tickler.

## 11. Contoh premi dan denda

Premi **Rp5.000.000**, due **5 November 2026**, Paid belum dicentang. FO-RMD-073 membuat pengingat sesuai window. Finance mencatat pembayaran dan bukti melalui sumber Insurance Premium. Setelah Paid sah, predicate tidak lagi terpenuhi dan alert selesai pada evaluasi berikutnya.

Denda menggunakan saldo outstanding owner. Jika saldo masih positif, acknowledge atau catatan “sudah dibayar” pada alert tidak melunasi saldo. Kendaraan yang sudah SOLD juga tidak otomatis membatalkan denda, klaim atau kewajiban keuangan yang masih terbuka.

Tagihan AP/AR hanya dapat diaktifkan jika model Accounting dan field yang dibutuhkan benar-benar ada serta evaluator/assignee berhak. Bridge membaca invoice yang posted dan residual positif; tidak merekonsiliasi pembayaran.

## 12. Empat kebutuhan yang belum boleh diaktifkan

| Kode | Kebutuhan | Mengapa tetap diblokir |
|---|---|---|
| 110 | Cicilan loan kendaraan | Belum ada schedule angsuran owner dengan due/outstanding/settlement |
| 113 | Tanggal pembayaran gaji | Payroll period biaya/waktu bukan bukti jadwal transfer bank |
| 115 | Deadline warranty claim/RMA | Warranty end tidak sama dengan batas pengajuan klaim |
| 116 | Kewajiban fiskal | Kode pajak bukan kalender kewajiban dan settlement |

Katalog tetap menampilkannya agar cakupan tidak hilang. Source Gap tidak dapat diubah menjadi Active hanya dengan memilih tanggal sembarang. Pengembangan model owner dan pemetaan kontraknya diperlukan pada tahap berikutnya.

Expiry lot 114 juga menunggu field expiration pada registry bila addon expiry lot belum terpasang. Native contract 077 dan PO 082–083 diverifikasi pada runtime; pengingat native harus direview agar tidak ada dua handler untuk peristiwa sama.

## 13. Menindaklanjuti AlertOne

Buka **Home → Fleet Analytics → FleetOne Reminders → FleetOne Alerts**, atau gunakan menu AlertOne. Pada kendaraan/Trip, smart button **AlertOne** membuka alert yang terlihat bagi user tersebut.

Count kendaraan mengacu pada alert yang mempunyai referensi vehicle yang berhasil dipetakan oleh bridge. Tidak semua sumber—misalnya sertifikasi driver atau invoice umum—mempunyai vehicle. Count Trip mengacu pada alert langsung model Trip; ini bukan hitungan semua transaksi anak perjalanan.

| Tindakan | Arti | Yang tidak terjadi |
|---|---|---|
| Open Source | Menuju record owner dengan pemeriksaan akses | Tidak memberi hak akses tambahan |
| Acknowledge | PIC mengetahui alert | Tidak menyelesaikan pekerjaan/pembayaran |
| Snooze | Menunda notifikasi sesuai batas rule/severity | Tidak mengubah due sumber |
| Assign | Memindahkan tanggung jawab kepada user berhak | Tidak memindahkan kepemilikan kendaraan/transaksi |
| Escalate | Meneruskan sesuai chain AlertOne | Tidak memberikan approval bisnis |
| Resolve/Dismiss | Menutup notifikasi melalui role berwenang | Tidak otomatis menjadikan kondisi source clear |

User/team yang dituju assignment/escalation pada managed alert harus berhak atas source. Mengubah source identity alert secara langsung ditolak. Untuk escalation, gunakan konfigurasi AlertOne yang sudah ada, bukan membuat action bisnis pada bridge.

## 14. Membaca Episodes, Runs dan kesehatan

**Condition Episodes** memisahkan kondisi sumber dari status notifikasi. Generation berubah ketika source cycle baru muncul. Stage/revision berubah saat tingkat perhatian berubah; alert sebelumnya diberi catatan superseded, bukan klaim bahwa servis/pembayaran selesai.

**Evaluation Runs** menunjukkan batch terukur. Last Success hanya diperbarui ketika batch tidak memiliki error. Last Run dapat maju meskipun hasilnya Error/Partial. Cursor membuat record berikutnya diproses pada batch berikutnya; reconcile cursor memeriksa episode terbuka, termasuk source yang keluar filter, diarsipkan, dihapus atau pindah company.

Jika source tidak dapat dibaca atau data due owner sedang review, alert yang sudah terbuka dipertahankan. Engine tidak mengubah kegagalan evaluasi menjadi resolusi bisnis.

FO-RMD-124 memantau delivery gagal yang belum mempunyai bukti delivered berikutnya untuk penerima/channel yang sama. **Queued bukan Delivered.** Kegagalan antrean mail sesudah diterima oleh core tetap perlu dilihat pada outgoing mail Odoo.

FO-RMD-125 memantau binding yang tidak berhasil mengevaluasi sumber selama SLA. FO-RMD-109 membaca keterlambatan jadwal date rule AlertOne sebagai indikator jadwal, bukan bukti lengkap sukses setiap record. Rule global native tetap berada di lingkup engine native; binding company tidak mengambil alih semua rule global aplikasi lain.

Jika seluruh scheduler/worker Odoo berhenti, reminder kesehatan di dalam Odoo juga tidak dapat berjalan saat itu. Pemantauan proses/server dari luar tetap merupakan tanggung jawab infrastruktur.

> [SCREENSHOT BR-07] Episode Condition Active dengan beberapa alert historis.
>
> [SCREENSHOT BR-08] Run Partial/Error dan rincian source yang harus diperiksa.

## 15. Checklist pemakaian harian

Pagi hari, PIC membuka alert aktif dan run bermasalah. Dispatcher memeriksa keterlambatan Trip/inspeksi; planner memeriksa PM/fluid/ban; admin mengecek dokumen; Finance mengecek sumber kewajiban pembayaran. Lakukan pekerjaan di sumber lalu verifikasi bahwa alert/episode menyesuaikan pada evaluasi berikutnya.

Secara berkala, Reminder Manager meninjau penerima, company, selector, sumber yang belum siap, rule lama yang bertumpang tindih, backlog cursor, serta delivery gagal. Screenshot yang ditandai pada panduan ini merupakan catatan pengambilan gambar berikutnya; belum dibuat pada paket ini.
