# QueryOne 19.0.2.0.0 — Unified Preview & Simplified Workflow

Baseline: source dump queryone.md dari queryone.zip (19.0.1.2.0), 90 file teks. Addon technical name dan XML ID lama dipertahankan. Tidak ada penghapusan model/data atau perubahan ACL/policy existing. Ini incremental V2 workspace, bukan penyelesaian seluruh roadmap V2.

## Keputusan desain
- Prepare Query menggabungkan Validate dan Approve untuk user yang sudah memiliki hak keduanya; tombol lama tetap tersedia. Tidak menghapus role atau approval policy. Tidak ada grant otomatis. Critical tetap ditolak di runtime.
- Preview/Execute tanpa parameter melewati wizard parameter kosong. Write tetap memiliki konfirmasi; untuk high risk development/test/demo cukup acknowledgment, tanpa mengetik EXECUTE. Staging/production high risk tetap membutuhkan frasa.
- Preview result table dan message ditampilkan langsung di Execution. Execute tersedia untuk preview manual sukses milik user/company/environment yang sama, definisi masih approved dan checksum/version sama, dan readiness tidak BLOCKED. UNKNOWN bukan READY; user harus memeriksa hasil. Execute tetap menjalankan pemeriksaan server aktual. Tidak ada jaminan bahwa kondisi bisnis tidak berubah sejak Preview.
- Parameter dipertahankan dalam transient wizard milik user, bukan mengambil masked audit snapshot. Bila transient expired, parameter diminta ulang. Refresh Preview membuka parameter baru/default (tidak menjamin mempertahankan parameter lama). Scenario tetap melalui alur Scenario.
- Kontrak handler opsional `readiness`: `ready`, `blocked`, `unknown`. Untuk bridge lama, kolom bernama persis `decision` dengan nilai eksplisit READY/BLOCKED dikenali jika hasil tidak truncated dan bentuk tabel valid. Tidak menebak dari pesan Success. AD07 memakai kontrak legacy tersebut. Preview lama juga dibaca dari hasil tersimpan bila tersedia.
- Error Description dan Database Impact masing-masing separuh sheet; Handler dan Purpose memakai span penuh. Next Action pada workflow assistant dicetak tebal.
- Tidak mengubah bisnis FieldOne atau bridge. Tidak ada estimasi waktu QA otomatis, dependency graph, safe retry otomatis atau batch redesign baru dalam paket ini. Preview handler tetap mengikuti kontrak read-only yang sudah ada; bukan sandbox SQL write.

## Upgrade
Backup database dan filestore. Uji clone QA dahulu. Stop service Odoo yang benar, pindahkan folder queryone lama ke luar addons_path, ekstrak folder queryone baru, start service, Apps > QueryOne > Upgrade (bukan uninstall). Refresh browser Ctrl+F5. Jangan mengganti bridge.

## UAT wajib
1. AD07: buka definition approved, klik Preview sekali. Execution menampilkan READY atau BLOCKED, tabel dan pesan. BLOCKED tidak menampilkan Execute. Bila READY klik Execute, acknowledgment, Execute. Periksa 33 affected rows dan 3 attendance jika fixture belum ada; jangan mengulang actual success.
2. Uji preview AD07 dengan QA_WINDOW dan duplicate: status bisnis BLOCKED walaupun technical Success. Tidak ada perubahan bisnis.
3. SQL SELECT tanpa parameter: preview langsung, tabel terbaca; Execute tanpa konfirmasi bila policy tidak mewajibkan. SQL write tetap membutuhkan global switch, policy, confirmation; raw SQL write preview tidak didukung.
4. Parameter query: isi parameter, preview, Execute; pastikan nilai dipertahankan. Uji parameter sensitif, wizard expired, perubahan definisi, pergantian company/user/environment.
5. Uji Prepare Query dengan manager/admin dan user tanpa hak, high/critical, disabled. Uji ORM create/write/unlink, scenario, rollback, provenance, reset dan bridge lain.
6. Periksa layout error panjang, Handler/Purpose, semua Next Action, ukuran layar 1366x768.

Static verification tidak menggantikan native Odoo registry/ORM/browser tests. Seluruh UAT di atas belum dijalankan di database pengguna.
