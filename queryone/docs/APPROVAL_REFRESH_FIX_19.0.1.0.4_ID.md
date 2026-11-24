# QueryOne 19.0.1.0.4 — Refresh Approve dan Preview

Perbaikan berada pada addon **queryone**, bukan pada generator data FleetOne. Folder `queryone` dalam ZIP adalah addon lengkap pengganti QueryOne 19.0.1.0.3.

## Gejala dan penyebab pada source

Gambar menunjukkan form masih menampilkan Validated. Preview mempunyai aturan tampil `state == approved` dan hanya tersedia bagi QueryOne Query User. Source action Validate/Approve mengubah state server, tetapi sebelumnya hanya mengembalikan display_notification tanpa next action reload. Ini dapat meninggalkan statusbar dan tombol pada snapshot form yang lama. Gambar saja tidak membuktikan nilai state database belum berubah.

Versi ini menambahkan reload setelah notifikasi Validate/Approve. Tidak ada SQL UPDATE state, force approval, pelemahan high-risk approval atau penghapusan policy. Tombol Preview tetap membutuhkan Approved dan role yang sesuai. Role Manager/Admin secara normal sudah mengimplikasikan QueryOne Query User sesuai hierarchy source.

## Cara memasang

1. Hentikan service Odoo.
2. Replace seluruh folder `D:\projects\fleetone\queryone` dengan folder `queryone` dari ZIP ini. Pastikan tidak menjadi `queryone\queryone`.
3. Jalankan kembali service Odoo.
4. Buka Apps → cari QueryOne → **Upgrade**.
5. Refresh browser dengan Ctrl+F5, kemudian buka ulang query 01.
6. Jika sudah Approved, tombol Preview dan Execute seharusnya terlihat. Jika masih Validated, tekan Approve sekali; form sekarang akan reload setelah notifikasi.
7. Gunakan Preview → isi batch → Preview. Eksekusi data tetap mengikuti policy dan konfirmasi QueryOne.

**Tidak perlu menghapus query atau data.** Jangan mengubah Owner OdooBot hanya untuk mengatasi refresh. Itu adalah owner definisi XML dan bukan alasan tombol Preview hilang.

Tetap gunakan `fleetone_queryone_presentation` versi **19.0.1.0.1** yang memperbaiki field category.code dari kiriman sebelumnya. ZIP ini hanya mengganti QueryOne core; tidak mengganti bridge maupun source bisnis FleetOne.

Alternatif CLI PowerShell saat service Odoo dihentikan:

```powershell
& 'C:\Program Files\Odoo 19.0.20251214\python\python.exe' `
  'C:\Program Files\Odoo 19.0.20251214\server\odoo-bin' `
  -c 'C:\Program Files\Odoo 19.0.20251214\server\odoo.conf' `
  -d 'eam19a' -u 'queryone' --stop-after-init --no-http
```

Sesuaikan path/config/database jika berbeda. Aktifkan service setelah upgrade selesai tanpa error.

## Validasi dan batas

- Compile Python dan verifier hard gate source QueryOne: PASS.
- Delapan pengujian terisolasi memakai method action aktual dengan dependency doubles: PASS. Ini memeriksa alur, payload reload, blokir Draft/high-risk/critical, serta aturan tampil Preview; bukan test ORM/database/browser.
- Empat pengujian ORM regresi disertakan: belum dijalankan pada runtime Odoo.
- Browser, upgrade database dan presentasi pada komputer Anda belum diuji oleh saya.

## UAT singkat

| Langkah | Hasil yang diperiksa | Status |
|---|---|---|
| Upgrade QueryOne | Tidak ada error registry/XML | NOT RUN |
| Validate query Draft | State Validated setelah form reload | NOT RUN |
| Approve query Validated | State Approved setelah reload; Preview/Execute terlihat | NOT RUN |
| Buka ulang query | State Approved tetap tersimpan | NOT RUN |
| Preview query Approved | Wizard parameter terbuka | NOT RUN |
| Ubah definisi material | State kembali Draft, Preview ditolak | NOT RUN |
| Approve high-risk tanpa admin | Tetap ditolak server | NOT RUN |

Bila setelah refresh state tetap Validated dan tidak ada notifikasi sukses, periksa error/notifikasi yang muncul serta odoo.log. Jangan menjalankan SQL untuk memaksa Approved.
