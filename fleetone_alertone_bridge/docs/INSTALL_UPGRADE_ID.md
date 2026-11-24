# Instalasi dan Upgrade — FleetOne AlertOne Bridge

## 1. Identitas paket

Technical addon: `fleetone_alertone_bridge`, versi 19.0.1.0.0, Odoo 19 CE. Baseline source: fleetone(20261101-100910).md. AlertOne yang ditemukan pada lampiran: 19.0.1.0.6. Paket ini memasang satu addon baru dan menggunakan `_inherit`; tidak mengganti folder core AlertOne maupun tujuh addon Digital Inspections.

## 2. Sebelum instalasi

Backup database beserta filestore dan konfigurasi Odoo. Gunakan salinan database untuk uji instalasi. Pastikan folder lama fleetone_dashboard sudah memakai koreksi 19.0.3.0.1 yang terdapat pada baseline terbaru. Hentikan service/proses Odoo yang memakai database saat menjalankan CLI agar tidak terjadi lock upgrade.

Salin folder addon ke:

`D:\projects\fleetone\fleetone_alertone_bridge`

Path tersebut harus berisi `__manifest__.py` secara langsung. `addons_path` pada odoo.conf harus mencakup `D:\projects\fleetone`.

## 3. Instalasi pertama melalui PowerShell

```powershell
& "C:\Program Files\Odoo 19.0.20251214\python\python.exe" "C:\Program Files\Odoo 19.0.20251214\server\odoo-bin" -c "C:\Program Files\Odoo 19.0.20251214\server\odoo.conf" -d "eam19a" -i "fleetone_alertone_bridge" --stop-after-init --no-http
if ($LASTEXITCODE -ne 0) { throw 'Instalasi gagal. Periksa odoo.log sebelum restart service.' }
```

Ganti path atau nama database bila instalasi Anda berbeda. `-i` dipakai untuk pemasangan pertama. Setelah addon sudah terpasang dan kelak Anda menerima versi koreksi, gunakan `-u "fleetone_alertone_bridge"`.

Setelah exit code 0, restart service Odoo dan refresh browser. Alternatif UI: Apps → Update Apps List → cari FleetOne AlertOne Bridge → Install. Jangan menjalankan upgrade/install UI dan CLI bersamaan.

## 4. Role dan identitas evaluator

**FleetOne Reminder Viewer** memberikan menu bridge dan AlertOne User. **FleetOne Reminder Manager** memberikan pengelolaan binding serta AlertOne Manager. Role tersebut tidak memberi hak umum menulis transaksi FleetOne.

Evaluator adalah user internal yang dipakai engine untuk membaca sumber. Berikan role baca sumber yang diperlukan, misalnya License/PM/Repair/Trip/Inventory Viewer, serta company yang sesuai. Gunakan identitas operasional khusus bila perusahaan menginginkan pemisahan tugas. Hanya System Administrator yang boleh mengonfigurasi evaluator selain dirinya sendiri.

User assignee harus mempunyai AlertOne User dan hak membaca model serta record sumber. Penerima kelompok diperiksa kembali terhadap hak baca sumber pada saat notifikasi. Kontak eksternal tanpa user internal tidak dikirimi reminder bridge. Hindari beberapa akun internal berbagi partner yang sama; apabila salah satunya tidak berhak atas sumber, partner tersebut dikeluarkan dari penerima untuk mencegah kebocoran.

## 5. Konfigurasi pertama

Home → Fleet Analytics → FleetOne Reminders → Prepare Company Reminders. Pilih company, evaluator, assignee, Recipient Groups dan katalog. Prepare menghasilkan Draft, atau memakai binding company/katalog yang sudah ada tanpa menimpa pengaturan.

Periksa reminder FleetOne lama dan reminder native contract Odoo. Tentukan handler utama per kondisi. Bridge tidak menonaktifkan rule/cron lama otomatis. Isi checkbox review dan catatan migrasinya. Ini pengakuan review operasional, bukan deduplikasi otomatis antar-engine yang berbeda.

Isi selector khusus, threshold dan channel. Validate memeriksa kebutuhan sumber serta konfigurasi. Jika tetap Draft, baca Validation Message. Preview Candidates menampilkan hasil terbatas tanpa membuat alert/episode. Activate membuat rule AlertOne bertipe Condition (Bridge) dan mengaktifkan evaluasi.

## 6. Email dan eskalasi

Email menggunakan SMTP/Odoo outgoing mail server yang sudah ada; bridge tidak menyimpan password SMTP. Uji saluran email terlebih dahulu pada akun internal yang Anda tentukan. Status Delivery queued berarti masuk antrean, bukan bukti diterima mailbox tujuan.

Untuk eskalasi, buka binding → Migration and Validation → Open AlertOne Rule / Escalation Policy. Konfigurasikan chain menggunakan fasilitas AlertOne. Source, code, company dan routing utama rule dikelola binding dan dikunci terhadap edit langsung. Kebijakan Snooze/Acknowledge/notification/escalation native yang tidak dikelola binding tetap tersedia.

## 7. Uji database

```powershell
& "C:\Program Files\Odoo 19.0.20251214\python\python.exe" "C:\Program Files\Odoo 19.0.20251214\server\odoo-bin" -c "C:\Program Files\Odoo 19.0.20251214\server\odoo.conf" -d "fleetone_alert_test" -i "fleetone_alertone_bridge" --test-enable --test-tags fleetone_alertone_bridge --stop-after-init --no-http
```

Gunakan `-u` jika addon sudah terpasang pada database uji tersebut. `fleetone_alert_test` harus sudah disiapkan lengkap dengan dependency FleetOne. Perintah ini tidak membuat salinan database secara otomatis.

Uji kebijakan tanpa Odoo:

```powershell
& "C:\Program Files\Odoo 19.0.20251214\python\python.exe" "D:\projects\fleetone\fleetone_alertone_bridge\tests\test_policies_standalone.py"
```

Pengujian standalone menggunakan pustaka timezone `pytz` yang tersedia pada runtime Odoo. Ini tidak menggantikan pengujian ORM/registry atau UAT.

## 8. Pemeliharaan

Pause menghentikan evaluasi baru dan notifikasi bridge untuk binding tersebut. Alert/episode historis tetap ada; Pause bukan pembayaran, penyelesaian inspeksi, atau service.

Untuk mengubah pengaturan, Pause → edit → Validate → Activate. Perubahan definisi katalog pada upgrade berikutnya membuat binding aktif memerlukan revalidasi; digest definisi mencegah perubahan perilaku diam-diam.

Jangan menghapus tabel audit untuk mengatasi error. Simpan odoo.log, kode katalog, company, run dan referensi sumber. Paket ini tidak memerlukan UPDATE SQL atas transaksi FleetOne.
