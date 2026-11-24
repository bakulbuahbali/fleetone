# FleetOne AlertOne Bridge — Odoo 19 CE

Versi **19.0.1.0.0** · 1 November 2026 · Bahasa Indonesia.

Addon baru `fleetone_alertone_bridge` menghubungkan kondisi FleetOne dengan **AlertOne 19.0.1.0.6** pada source `fleetone(20261101-100910).md`. Tidak ada folder addon lama yang diganti. Semua model bisnis tetap menjadi pemilik transaksi, pembayaran, meter, inspeksi dan pekerjaan perbaikan.

## Cakupan yang benar-benar disertakan

- **125 entri katalog**: 116 kebutuhan pada dokumen yang disepakati, 7 Digital Inspections, dan 2 kesehatan bridge/delivery.
- **121 definisi evaluasi konkret**, dengan pemeriksaan model/field/ACL sebelum aktif. Ini bukan 121 rule yang otomatis menyala setelah instalasi.
- **4 kebutuhan diblokir karena objek sumber belum ada**: jadwal cicilan loan, jadwal pembayaran gaji, deadline klaim/RMA, dan kewajiban fiskal. Semuanya tetap terlihat; bridge tidak membuat sumber pembayaran fiktif.
- AP/AR, expiry lot dan beberapa field native Odoo diperiksa lagi pada registry saat Validate. Fitur terkait tetap Draft jika modul/field sumber belum terpasang.
- Konfigurasi per company, evaluator, assignee, Recipient Groups, saluran, selector dan ambang; workflow Draft → Validated → Active → Paused.
- Preview tanpa membuat alert, scheduler bertahap, log evaluasi, episode kondisi, deduplikasi, supersession, auto-resolve dari kondisi sumber, dan auto-reopen opsional.
- Alur native AlertOne untuk Acknowledge, Snooze, Dismiss, Resolve, reminder, escalation chain, Popup, In-App, Activity dan Email tetap digunakan.
- Tombol AlertOne pada kendaraan dan Trip; pencarian, filter dan grouping pada semua model persisten bridge.

## Instalasi singkat

1. Backup database dan filestore. Gunakan database uji terlebih dahulu.
2. Salin **folder `fleetone_alertone_bridge`** ke `D:\projects\fleetone`, sejajar dengan folder addon lainnya. Jangan menyalin isi folder secara terpisah.
3. Pastikan AlertOne, Trip, Reporting, Dashboard, Mobile dan dependency FleetOne sudah terpasang. Baseline lampiran berisi AlertOne 19.0.1.0.6 dan Digital Inspections versi 19.0.3.0.0, dengan Dashboard 19.0.3.0.1.
4. Restart Odoo, Update Apps List dalam developer mode, cari **FleetOne AlertOne Bridge**, lalu Install. Alternatif CLI lengkap tersedia di `docs/INSTALL_UPGRADE_ID.md`.
5. Tambahkan role **FleetOne Reminder Manager** untuk pengelola dan **FleetOne Reminder Viewer** untuk pembaca yang membutuhkan menu. Admin Settings memperoleh Manager melalui implied group; hak baca sumber bisnis tetap diperiksa tersendiri.
6. Buka **Home → Fleet Analytics → FleetOne Reminders → Prepare Company Reminders**.
7. Siapkan binding, isi selector/threshold/penerima, review reminder lama, lalu **Validate → Preview Candidates → Activate**. Instalasi tidak memilih penerima bisnis secara diam-diam dan tidak langsung mengaktifkan semua binding.

## Mulai dari kondisi yang penting

Untuk uji awal, aktifkan FO-RMD-117 (kewajiban inspeksi), FO-RMD-118 (temuan kritis), FO-RMD-013 (oli mesin, isi Service Point), FO-RMD-005 (STNK, pilih License Type) dan FO-RMD-073 (premi belum dibayar). Setelah hasilnya benar, lanjutkan kategori lain sesuai PIC.

Scheduler berjalan setiap menit, memilih maksimum 20 binding yang due per eksekusi. Setiap binding memproses maksimum 100 kandidat baru dan 100 episode terbuka. Interval binding umumnya 15 menit; kewajiban/temuan inspeksi penting disiapkan 1 menit dan Trip 5 menit. Waktu aktual dipengaruhi cron, worker dan antrean; ini bukan jaminan real-time pada saat transaksi disimpan.

Email memerlukan konfigurasi outgoing mail server Odoo. `queued` bukan bukti email diterima. Popup memakai bus AlertOne ketika browser user sedang terhubung. Tidak ada WhatsApp, SMS atau webhook baru pada addon ini.

## Dokumen dalam paket

- `docs/ENTERPRISE_DEVELOPMENT_GUARDRAIL.md`: hard gate 0–15, struktur dan batas implementasi.
- `docs/WORKFLOW_JOBDESC_MANUAL_USER_GUIDE_ID.md`: menu, form, contoh data, output dan catatan screenshot.
- `docs/COVERAGE_MATRIX.md`: seluruh 125 entri, adapter, kebutuhan scope dan gap.
- `docs/STRUCTURAL_INVENTORY.md`: model, file, menu, ACL dan UI/UX matrix.
- `docs/INSTALL_UPGRADE_ID.md`: instalasi/upgrade Windows dan PowerShell.
- `docs/UAT_ID.md`: uji end-to-end, akses, scheduler, dedup, resolusi dan delivery.
- `docs/STATIC_VALIDATION.json`, `docs/POLICY_TEST_RESULT.txt`: bukti pemeriksaan yang benar-benar dijalankan.
- `docs/APPROVED_REMINDER_REFERENCE.md`: dokumen kebutuhan asli yang dijadikan referensi.

**Status pengujian:** pemeriksaan statis dan pengujian kebijakan dijalankan saat pembuatan. Registry Odoo/PostgreSQL, browser, cron dan SMTP di komputer Anda belum dapat diuji dari lingkungan ini. Dua puluh dua pengujian ORM disertakan untuk database uji; jangan menganggapnya sudah lulus sebelum dijalankan.
