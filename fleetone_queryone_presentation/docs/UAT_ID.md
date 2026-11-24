# UAT — Status Awal NOT RUN

Semua kasus berikut memerlukan Odoo 19 CE dan database development Anda. Jangan mengubah status menjadi PASS sebelum hasil benar-benar diamati. Snapshot source bukan database runtime.

| No | Langkah | Hasil yang diharapkan | Status |
|---|---|---|---|
| 01 | Install addon pendamping | Registry dimuat tanpa error, 14 query muncul | NOT RUN |
| 02 | Buka Workspace → FleetOne Presentasi | Form/list/search QueryOne tetap tersedia | NOT RUN |
| 03 | Environment Production, coba Execute | Ditolak server tanpa sumber baru | NOT RUN |
| 04 | User tanpa admin/operator/owner role | Ditolak dengan daftar role | NOT RUN |
| 05 | Validate/Approve 8 handler | Handler ditemukan dan Approved | NOT RUN |
| 06 | Preview profil dengan batch valid | Tidak ada master/alert baru | NOT RUN |
| 07 | Batch invalid atau Row Limit <100 | Ditolak sebelum sumber dibuat | NOT RUN |
| 08 | Execute 01 dengan auto-create primary meter aktif | Satu primary meter saja, dua reading Posted | NOT RUN |
| 09 | Tahap Register dan lifecycle | Diubah melalui wizard, alasan tercatat | NOT RUN |
| 10 | Execute 02 | Enam kategori legalitas membentuk alert sumber | NOT RUN |
| 11 | Open Source dari SIM/STNK | Form yang sesuai terbuka, company benar | NOT RUN |
| 12 | Execute 03 | Sembilan replacement Posted, policy snapshot dan next due benar | NOT RUN |
| 13 | Company Post Fluid Meter aktif | Engine Oil due km 135.587, remaining 637 | NOT RUN |
| 14 | Company Post Fluid Meter nonaktif | Trigger kalender tetap berjalan, tidak memalsukan meter posting | NOT RUN |
| 15 | Auxiliary tanpa baseline | FO-RMD-024 muncul dari no_baseline | NOT RUN |
| 16 | Draft top-up lima hari | FO-RMD-023 muncul tanpa memaksa Posted | NOT RUN |
| 17 | Execute 04 | PM umum/spesifik terpisah, tidak tumpang tindih scope | NOT RUN |
| 18 | PM review dan no follow-up | FO-RMD-036 dan 037 mempunyai sumber benar | NOT RUN |
| 19 | Execute 05 | Gagal inspeksi menghasilkan finding melalui owner | NOT RUN |
| 20 | Critical finding | FO-RMD-118 dan Safety Hold benar-benar aktif | NOT RUN |
| 21 | Noncritical defer | Wizard memasukkan alasan dan H+3, FO-RMD-120 muncul | NOT RUN |
| 22 | Plan overdue + Generate | Task Pending dibuat dan FO-RMD-117 muncul | NOT RUN |
| 23 | Plan generator tertinggal | FO-RMD-123 muncul saat belum dinormalkan cron owner | NOT RUN |
| 24 | Execute 06 | Polis, coverage, premium, vendor/operational contract mempunyai alert | NOT RUN |
| 25 | Premium reminder | paid tetap False, tidak menganggap loan sudah ada | NOT RUN |
| 26 | Execute 07 | 11 kode operasional mempunyai alert terbuka | NOT RUN |
| 27 | Execute 08 | Tiga kode ban mempunyai sumber asset dan custody gudang | NOT RUN |
| 28 | Ulang batch yang sama | Tidak ada primary meter/master/transaksi baru; alert tidak digandakan | NOT RUN |
| 29 | Batch kedua | Unit/identitas baru; binding milik paket menampung scope yang tepat | NOT RUN |
| 30 | Binding foreign sudah ada | Profil gagal, konfigurasi foreign tidak berubah | NOT RUN |
| 31 | Alert ditutup manual, ulang profil | Tidak membuat duplikat untuk meniadakan penutupan | NOT RUN |
| 32 | Acknowledge/Snooze/Open Source | Workflow AlertOne tetap berjalan, sumber tidak dituntaskan otomatis | NOT RUN |
| 33 | Popup enabled dan sesi user aktif | Popup diamati, delivery state diperiksa | NOT RUN |
| 34 | Popup disabled | Inbox tetap ada; tidak mengklaim popup terkirim | NOT RUN |
| 35 | Query 00,90–94 | SELECT berhasil, company scope sesuai, angka cocok UI | NOT RUN |
| 36 | Dua eksekusi bersamaan | Company advisory lock mencegah duplikasi XML ID/binding | NOT RUN |
| 37 | Error dalam satu profil | Seluruh perubahan profil rollback; query failure audit tersimpan | NOT RUN |
| 38 | Company user berbeda | Tidak membaca/membuat data company lain melalui handler | NOT RUN |
| 39 | 125 katalog | Tepat 50 resep, 71 belum diresepkan, 4 Source Gap eksplisit | NOT RUN |
| 40 | Audit dan query 94 | Ownership namespace benar, nomor sumber dapat ditelusuri | NOT RUN |

Jika gagal, simpan Query Code, batch, company, Execution ID dan traceback pertama. Jangan lakukan retry tanpa batas atau SQL UPDATE untuk melewati proteksi owner.
