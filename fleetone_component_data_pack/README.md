# fleetone_component_data_pack 19.0.1.0.2 — koreksi penomoran Event

Baca `../PETUNJUK_PERBAIKAN_EVENT_ID.md`. Ganti dan upgrade kedua addon dari paket ini.
Event numbering diperbaiki pada owner Component; Data Pack memeriksa koreksi sebelum pengisian.
Tidak ada reset counter, penghapusan histori atau perubahan resep dataset.
Source/regression tests dijalankan; runtime Odoo belum diuji.

---

## Dokumentasi versi sebelumnya

# FleetOne Component Data Pack 19.0.1.0.1

Koreksi menu: Component Manager dan administrator dapat membuka layar paket tanpa
harus sudah mempunyai role baru Data Pack Manager. ACL, menu dan backend diselaraskan.
Izin pengisian owner Component +Meter tetap diperiksa; tidak ada sudo/perubahan role otomatis.

Jalur singkat: Home → FleetOne Master → Fleet Units → Paket Data Komponen.
Jalur lama: Home → FleetOne Master → Fleet Units → Vehicle Components → Operations → Paket Data Komponen.

Ganti folder penuh dan **upgrade** fleetone_component_data_pack, lalu login ulang.
Baca `../PERBAIKAN_MENU_DAN_UPGRADE_ID.md`.

Resep/fingerprint pengisian tetap sama. Upgrade tidak mengisi ulang data.
23 pemeriksaan source/role lulus; runtime Odoo belum diuji. Enam test database disertakan.

---

## Dokumentasi dataset sebelumnya

# FleetOne Component Data Pack 19.0.1.0.0

Addon baru untuk mengisi 108 komponen, 18 produk, master berjenjang, dua kendaraan khusus,
assembly, meter posted, service, policy, custody, garansi dan dokumen melalui UI.

Baca `../PANDUAN_PAKET_DATA_KOMPONEN_ID.md` untuk instalasi, role, input dan hasil.

Jalur: Home → FleetOne Master → Fleet Units → Vehicle Components → Operations → Paket Data Komponen.

Role: Component Data Pack Manager. Company latihan harus IDR. Instalasi tidak langsung
mengisi data; pengguna menekan Isi Data Komponen. Semua transaksi memakai owner APIs.
Tidak ada reset/overwrite record existing atau perubahan sequence/aturan meter global.

Source acuan: fleetone(20261017-050256).md. Component minimum kontrak 19.0.3.0.1 + Meter terbaru.
Validasi source: 12 pemeriksaan. Empat test database disertakan, belum dijalankan.
Instalasi/runtime Odoo belum diuji dalam lingkungan pembuat paket.

Jalankan pemeriksaan source ulang dengan Python standar:

    python fleetone_component_data_pack/scripts/validate_pack.py

Hasil transaksi aktual dicatat di record paket hanya ketika seluruh pengisian dan acceptance
berhasil. Jika error, savepoint membatalkan pengisian dan paket tetap Belum Diisi.


