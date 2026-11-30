# QueryOne 19.0.1.1.0 — Guided Workflow

Upgrade dari source 19.0.1.0.5 di fleetone(2).zip (arsip berisi fleetone.md). Tidak mengubah SQL/ORM executor, policy, runner, ACL, record rules, reset atau registered handler API. Tidak mengubah data atau konfigurasi environment secara otomatis.

## Instalasi

1. Backup database dan folder queryone. Stop Odoo Service yang melayani port 8070.
2. Salin/merge folder `queryone` dari ZIP ke `D:\projects\fleetone\queryone`. Jangan hapus file lokal tambahan (misalnya icon binary atau perubahan setelah snapshot sumber). Bila ada revisi lokal, bandingkan sebelum overwrite.
3. Start Service. Home → Apps → cari technical name `queryone` → Upgrade. Pastikan 19.0.1.1.0. Jangan uninstall.
4. Refresh browser. AD03/AD04 tidak perlu di-upgrade atau diulang hanya karena upgrade UI ini.

## A. Query mandiri

Home → QueryOne → Workspace → Queries → buka definisi atau New.
- Draft: isi Definition/parameter dan Save, Validate.
- Validated: Quick Guide meminta Approve (Manager; high risk memerlukan Administrator).
- Approved: Preview → Preview pada dialog (jika kosong, tidak ada parameter). Raw SQL write tidak mendukung dry-run otomatis.
- Execution: jika berhasil, klik Open Result. Result Table menampilkan data dalam tabel; JSON asli tetap tersedia. Tabel dibatasi 200 baris, 50 kolom, 1000 karakter per sel; tidak memperbesar batas penyimpanan/policy.
- Jika memang hendak menjalankan query mandiri, klik Execute Query dari hasil preview atau Execute pada definisi, isi ulang parameter yang sesuai, Continue, lalu konfirmasi. SELECT mungkin tidak perlu konfirmasi. Write membutuhkan acknowledgement, dan high risk memerlukan EXECUTE. Parameter preview tidak otomatis diteruskan; tinjau lagi sebelum menjalankan.
- Jika query adalah step scenario, jangan jalankan query mandiri dan scenario sekaligus. Gunakan jalur B.

## B. Paket demo / Scenario

Home → QueryOne → Workspace → Queries → buka query paket → Validate → Approve (jika belum Approved) → Preview → Preview → Open Result. Klik Related Scenarios pada Result atau Definition. Jika ada satu scenario yang bisa dibaca, langsung terbuka; jika lebih dari satu, pilih scenario yang benar. Jika tidak ada, kembali ke Definition.

Alternatif: Home → QueryOne → Demo & Scenarios → Scenarios → buka scenario.
- Draft: pastikan query setiap step Approved, klik Validate.
- Validated: Activate.
- Active: Run Scenario. Periksa database/environment. Biarkan {} bila tidak ada parameter. Centang persetujuan, ketik RUN, klik Run Scenario.
- Run Success: Review Results, periksa hasil handler dan data aplikasi. Success teknis bukan bukti seluruh indikator bisnis lengkap. Bila tidak ada hasil yang disimpan, periksa Executions dan data aplikasi.
- Run Failed/Partial: lihat Penyebab kegagalan — Execution Error di halaman run. Menampilkan sampai 20 execution bermasalah yang dapat dibaca user. Jika tidak terlihat, minta Manager memeriksa. Whole Scenario dapat rollback; partial run dapat menyimpan sebagian perubahan. Perbaiki akar masalah sebelum rerun. Open Scenario atau Executions tetap tersedia.
- Result dari scenario: Back to Scenario Run tersedia untuk operator; tidak ada tombol Execute Query pada hasil scenario.

## C. Contoh AD04

Query `FO-AD04-VEHICLE-DETAIL-V1` → Preview → Open Result → Related Scenarios → `FO-AD04-SCENARIO-V1` → Run Scenario. Jangan menjalankan ulang bila data sudah benar dan scenario tidak perlu diulang. Setelah berhasil, periksa Acceptance dan FO-TRK-001 melalui FleetOne Master → Fleet Units → Vehicles. QueryOne tetap generik, tidak hardcode FleetOne atau AD04.

## Validasi

Static guardrail verifier lulus; semua Python dan XML diparse. Native Odoo tests ditambahkan untuk navigasi, tabel escaped dan error scenario, tetapi belum dijalankan karena tidak ada instance Odoo 19/database pengguna. Perubahan view dan hasil HTML perlu diuji pada Odoo aktual. Source teks tidak memuat binary yang mungkin ada pada instalasi lokal; paket ini harus di-merge, bukan menghapus folder lama. Pengaturan keamanan asli tetap wajib.
