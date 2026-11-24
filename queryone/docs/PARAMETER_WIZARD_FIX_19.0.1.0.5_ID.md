# QueryOne 19.0.1.0.5 — Perbaikan Execute / Continue

Log terbaru menunjukkan nilai `KLIEN01` masuk ke pembuatan `queryone.execute.wizard.line`, tetapi kolom wajib `parameter_id` tidak disertakan. Source view tidak memuat field referensi tersebut di list parameter; referensi readonly dari default_get tidak tersimpan bersama nilai yang diinput user.

## Perbaikan

- Field `parameter_id` ditambahkan sebagai kolom teknis tersembunyi dengan `force_save` pada list parameter.
- Query ID dan flag Preview ikut dipertahankan ketika wizard disimpan.
- Referensi ke wizard Execute juga disertakan dengan force_save pada dialog konfirmasi berikutnya.
- Saat membuat baris, nama, label, tipe, required dan sensitive diambil dari definisi parameter di server. Nilai user seperti KLIEN01 dipertahankan.
- Parameter harus berasal dari query yang sedang dijalankan. Dialog tidak lengkap, duplikat atau tidak sesuai definisi dihentikan sebelum eksekusi.
- Pembacaan tipe/required menggunakan definisi parameter yang sebenarnya, bukan metadata readonly yang dapat hilang pada round-trip browser.
- Perbaikan refresh Approve versi 19.0.1.0.4 tetap ada. Approval, policy, ACL, konfirmasi dan audit tetap digunakan.

## Pemasangan

1. Tutup seluruh dialog Execute/Preview/Confirm yang sedang terbuka.
2. Hentikan service Odoo.
3. Replace seluruh folder **`D:\projects\fleetone\queryone`** dengan folder `queryone` dari ZIP ini. Jangan membuat folder queryone di dalam queryone.
4. Jalankan service Odoo, buka Apps → QueryOne → **Upgrade**.
5. Tekan **Ctrl+F5**, buka ulang query 01 dari daftar. Jangan melanjutkan dialog lama.
6. Jika query sudah Approved, langsung Execute → isi Batch `KLIEN01` → Continue → centang konfirmasi dan isi EXECUTE bila diminta → Execute.
7. Jika status Draft/Validated, lakukan Validate/Approve terlebih dahulu.

Tidak perlu menghapus query, master, database atau mengganti constraint database. Addon bisnis FleetOne dan bridge tidak diganti dalam paket ini. Tetap gunakan fleetone_queryone_presentation 19.0.1.0.1 dari perbaikan kategori sebelumnya.

Alternatif upgrade melalui Python di PowerShell saat service dihentikan:

```powershell
& 'C:\Program Files\Odoo 19.0.20251214\python\python.exe' `
  'C:\Program Files\Odoo 19.0.20251214\server\odoo-bin' `
  -c 'C:\Program Files\Odoo 19.0.20251214\server\odoo.conf' `
  -d 'eam19a' -u 'queryone' --stop-after-init --no-http
```

Sesuaikan path/config/database bila berbeda. Jalankan kembali service setelah perintah selesai tanpa error.

## Bukti dan batas verifikasi

Baseline dibaca ulang dari `fleetone(20261102-050541).md`, QueryOne 19.0.1.0.4. Log yang digunakan: `odoo(20261102-041342).log`.

Compile dan static guardrail PASS; 13 pengujian terisolasi memakai method aktual dengan dependency doubles PASS. Delapan pengujian ORM baru disertakan untuk source wizard. Pengujian ORM, database, upgrade dan round-trip browser belum dijalankan di lingkungan Odoo saya. PASS terisolasi tidak menyatakan keseluruhan presentasi FleetOne sudah berjalan.

## UAT langsung

| Langkah | Hasil yang harus diperiksa | Status |
|---|---|---|
| Upgrade QueryOne | Tidak ada error registry atau XML | NOT RUN |
| Execute query 01 | Baris Batch tampil dengan nilai KLIEN01 | NOT RUN |
| Continue | Dialog tersimpan tanpa parameter_id kosong | NOT RUN |
| Konfirmasi | Query dan database yang benar tampil; confirmation tetap wajib | NOT RUN |
| Execute setelah konfirmasi | QueryOne membuat Execution record; hasil diperiksa | NOT RUN |
| Preview | Tidak beralih menjadi eksekusi live, parameter terbaca benar | NOT RUN |
| Restore Parameter Default | Mengembalikan nilai default tanpa kehilangan identitas | NOT RUN |
| Query integer company_id | Nilai dikirim sebagai integer, bukan nama field kosong | NOT RUN |
| Query tanpa parameter | Dialog kosong tetap dapat dijalankan sesuai policy | NOT RUN |
| Dialog lama/tidak lengkap | Dihentikan dengan instruksi membuka dialog ulang | NOT RUN |

Jika proses selanjutnya menghasilkan kegagalan handler bisnis, simpan Execution ID dan traceback tersebut. Error parameter wizard ini terjadi sebelum handler membuat data dan diperbaiki pada batas wizard, bukan dengan memaksa insert bisnis.
