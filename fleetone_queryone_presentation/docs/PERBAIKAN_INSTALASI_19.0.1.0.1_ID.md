# Perbaikan Instalasi 19.0.1.0.1

Log `odoo(20261102-015357).log` menunjukkan instalasi gagal ketika membuat `queryone.query.category`: field `code` wajib, tetapi record `presentation_category` dalam `data/queries.xml` hanya berisi `name`.

Perbaikan: kategori sekarang mempunyai `code = FLEETONE_PRESENTATION_REMINDERS`. Nama teknis addon, XML ID kategori, 14 query, 13 parameter dan proses bisnis dipertahankan. Generator paket ikut diperbaiki agar field ini tidak hilang saat source dibangun ulang.

Pemeriksaan diperluas ke semua record kategori/query/parameter dalam XML: field wajib yang tidak mempunyai default ORM harus disediakan. Metadata field berasal dari source QueryOne 19.0.1.0.3. Enam pengujian instalasi/regresi ditambahkan; total 25 pengujian standalone lulus. Ini bukan pengganti instalasi runtime Odoo.

## Cara memasang pengganti

1. Hentikan service Odoo.
2. Ganti seluruh folder `D:\projects\fleetone\fleetone_queryone_presentation` dengan folder bernama sama dari ZIP ini. Jangan menumpuk folder menjadi dua tingkat.
3. Jalankan service Odoo kembali.
4. Buka Apps, cari **FleetOne QueryOne Presentation**. Jika status belum Installed karena instalasi sebelumnya gagal, tekan **Install/Activate** lagi. Jika sudah Installed, tekan **Upgrade**.
5. Setelah berhasil, buka Home → QueryOne → Workspace → FleetOne Presentasi.

Tidak perlu menghapus database, menghapus kategori atau melakukan SQL UPDATE untuk mengatasi error ini. Instalasi yang gagal tidak menjadi alasan untuk memodifikasi constraint database.

Contoh instalasi pertama melalui PowerShell saat service dihentikan:

```powershell
& 'C:\Program Files\Odoo 19.0.20251214\python\python.exe' `
  'C:\Program Files\Odoo 19.0.20251214\server\odoo-bin' `
  -c 'C:\Program Files\Odoo 19.0.20251214\server\odoo.conf' `
  -d 'eam19a' -i 'fleetone_queryone_presentation' --stop-after-init --no-http
```

Sesuaikan path/config/database bila berbeda. Gunakan `-u` sebagai pengganti `-i` hanya jika addon sudah terpasang. Aktifkan service setelah perintah selesai tanpa error.

Cakupan tetap 50 kondisi dengan resep, 71 kondisi tanpa resep insert, dan empat Source Gap. Pengujian ORM, PostgreSQL, cron dan popup pada komputer Anda belum dijalankan oleh saya.
