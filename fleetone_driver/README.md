

# Release 19.0.2.1.0 (13 Oktober 2026)

Lihat `README_BATCH_ID.md` pada root paket untuk perubahan dan prosedur terbaru. Source/static validation dan 11 isolated logic tests telah dijalankan; runtime Odoo/PostgreSQL dan PDF belum dijalankan. Dokumentasi berikut dipertahankan dari source asal.

# FleetOne Driver — Odoo 19 Community

`fleetone_driver` is addon #7 in the standalone FleetOne development order. It owns the FleetOne **Employee / Driver Master** layer and keeps Odoo `hr.employee`, `res.partner`, and `fleet.vehicle` synchronized through explicit, auditable contracts.

## Authoritative baseline

- Current active FleetOne export supplied on 14 Aug 2026.
- Every file whose basename begins with `0` is a user backup and is excluded.
- Functional blueprint: FleetWise Documentation Version 6, Employee Forms pages 35–40.
- Predecessors used directly: `fleetone_base`, `fleetone_security`, and `fleetone_vehicle`.
- Core247 is not a dependency or integration target.

## Driver-owned scope

The addon implements the FleetWise Employee Master responsibilities:
- stable Employee/Driver Code;
- driver and mechanic roles;
- default Repair Order billing rate for mechanics;
- employee number, hire / termination dates, emergency contact, and notes;
- operational lifecycle with controlled status transitions;
- unlimited structured notes;
- immutable lifecycle status history;
- Odoo HR Employee, Contact, and Unit integration;
- current Unit smart navigation;
- company isolation, audit trail, and backend authorization.

The FleetOne Unit continues to be `fleet.vehicle`; this addon never creates a second vehicle master.

## Ownership boundaries

The original Driver source mixed later FleetOne transaction domains into addon #7. They are accounted for, not silently deleted:

- driver licenses / certifications / medical / training → `fleetone_license_cert` (#8);
- driver document records → `fleetone_documents` (#10);
- assignment history / clash engine → `fleetone_assignment` (#26);
- non-RO/payroll time → `fleetone_payroll_time` (#28);
- traffic violations → `fleetone_violation` (#29);
- shared mail-thread helper → already owned by `fleetone_base`.

See `docs/FLEETONE_DRIVER_MASTER_MODEL_REGISTRY.md`.

## Enterprise UI

The Driver form has a real lifecycle statusbar and controlled action buttons. Smart buttons open current Units, HR Employee, Contact, Notes, lifecycle History, and Base audit logs. Notes and lifecycle history use embedded One2many lists with row-level **Open** buttons. Driver, Note, and History models have dedicated Odoo 19 list/form/search actions.

## Security

UI visibility is not a security boundary. Driver lifecycle, identity edits, archive/delete rules, immutable history, and company consistency are enforced in Python plus ACLs/record rules. Driver User is read-only on the Driver Master, Compliance Officer can maintain non-lifecycle profile information, and Driver Manager controls lifecycle/identity administration.

## Validation status

The package includes deterministic static validation and meaningful Odoo test sources. The package has **not** been installed or executed against the user's Windows Odoo runtime by ChatGPT. Fresh install, upgrade, view-registry, security-runtime, and business smoke acceptance remain separate runtime gates.





# FleetOne Driver — Perbaikan Foto Contact V2

26 November 2026 · addon existing `fleetone_driver` · versi `19.0.2.2.3`.
Baseline source: `fleetone(2).zip`, addon Driver `19.0.2.2.1`.
Paket lengkap ini menggantikan paket Contact Photo V1 (`19.0.2.2.2`).

## Perbaikan

Foto Driver dibaca langsung dari **Contact yang dipilih pada field Contact (`partner_id`)**, memakai `res.partner.image_1920`. Foto tetap di sebelah kiri Driver Name dan Driver Code: bingkai desktop 220 px, tinggi gambar maksimal 260 px, proporsional tanpa pemotongan. Ukuran menyesuaikan layar kecil.

Widget image pada binary milik Driver dapat menggunakan `write_date` Driver sebagai penanda cache. Mengganti foto Contact tidak selalu mengubah `write_date` Driver. V2 menghindari jalur cache tersebut: URL mengarah langsung ke foto Contact, dengan fingerprint isi foto. Foto baru mendapat URL berbeda walaupun Driver tidak disimpan ulang dan ukuran file foto sama.

Renderer membaca ulang sumber saat form Driver dibuka, Contact diganti, nilai sumber diperbarui pada form, atau jendela mendapat fokus kembali. Tidak memakai polling/timer berkala. Respons permintaan lama tidak boleh menimpa foto Contact yang baru dipilih.

Screenshot menunjukkan foto pada Contact sudah tersimpan, sedangkan Driver masih menampilkan inisial. Source/DB yang berjalan pada localhost tidak dapat diperiksa dari sini; cache dan form yang dipulihkan merupakan jalur yang diperbaiki, bukan diagnosis runtime yang sudah dikonfirmasi.

## Ketentuan sumber foto

| Keadaan | Hasil |
|---|---|
| Contact dipilih dan mempunyai foto yang boleh dibaca | Foto tampil di kiri nama dan kode |
| Contact kosong atau tidak memiliki foto | Area foto disembunyikan |
| Foto Contact diganti | Foto dibaca ulang dengan penanda cache baru |
| Foto Contact dihapus | Foto hilang setelah pembacaan ulang |
| Contact diganti | Foto mengikuti Contact baru |
| Contact tidak boleh dibaca / sudah dihapus | Foto disembunyikan |
| Hanya HR Employee terisi | Tidak memakai fallback foto Employee |

Tidak memakai `avatar_1920`/inisial otomatis. Foto readonly pada Driver; penggantian foto dilakukan di Contact. Tidak ada penyalinan attachment, pembuatan Contact, perubahan assignment Driver/Vehicle, addon baru, atau dependency tambahan. Hak akses Contact tetap memakai pengguna aktif, tanpa `sudo`.

Field V1 `contact_image_1920` tetap tersedia agar view tersimpan dari versi sebelumnya tetap valid selama upgrade. View V2 menggunakan field tampilan `contact_photo_url` dan renderer readonly di addon Driver yang sama. Field URL adalah elemen tampilan, bukan master atau relasi Driver baru.

## Pemasangan

1. Stop service Odoo yang menjalankan FleetOne.
2. Salin **seluruh folder `fleetone_driver`** dari ZIP ini ke folder addons existing, misalnya `D:\projects\fleetone\fleetone_driver`, menggantikan versi sebelumnya. Sertakan folder `static/src/js`, CSS, Python, dan XML.
3. Start kembali service Odoo.
4. Pada **Apps**, cari technical name **`fleetone_driver`** / **FleetOne - Driver Management** dan klik **Upgrade**. Hapus filter Apps bawaan bila perlu.
5. Setelah upgrade berhasil, tekan **Ctrl+F5** untuk memuat asset JavaScript/CSS terbaru.
6. Buka ulang Driver Ardi Pratama. Periksa field **Contact** pada Organization: harus menunjuk Contact Ardi Pratama yang fotonya sudah tersimpan. Nama yang sama saja tidak menghubungkan dua record.

Tidak perlu mengunggah foto lagi atau menyimpan ulang identitas Driver hanya untuk menyegarkan foto. Paket ini memperbarui addon Driver; addon Vehicle 360 dan addon lain tidak disertakan/diubah.

## Pemeriksaan setelah upgrade

- Ardi Pratama dengan Contact berfoto: foto tampil di kiri Driver Name/Code, bukan huruf A.
- Ganti foto pada Contact, simpan, lalu kembali/buka ulang Driver: foto terbaru tampil.
- Contact tanpa foto atau Contact dikosongkan: tidak ada kotak foto besar kosong.
- Ganti Contact: sumber foto berubah mengikuti relasi baru.

## Validasi paket

- 10 pemeriksaan Python atas helper/compute produksi, cache berdasarkan isi foto, pergantian sumber, penghapusan, dan pembatasan akses: lulus melalui objek ORM pengganti.
- 12 pemeriksaan metode renderer JavaScript: lulus melalui pengganti OWL/service; mencakup pemulihan form, fokus, pergantian Contact, respons terlambat, dan kegagalan akses.
- Komposisi view minimal dan seluruh extension source: lulus, masing-masing 1 dan 13 inherited views. Field/modifier existing dan urutan foto–identitas terpelihara.
- Sintaks Python/XML/JavaScript, manifest, serta asset paths diperiksa.
- Tiga pengujian Odoo TransactionCase disertakan. **Belum dijalankan pada server Odoo/PostgreSQL atau browser Odoo nyata.** Verifikasi runtime dilakukan setelah upgrade pada instalasi Anda.

Dari root hasil ekstraksi ZIP, pemeriksaan standalone dapat dijalankan dengan:

```bash
python3 -m unittest discover -s validation -p 'test_*.py' -v
node validation/test_contact_photo_widget.cjs
```

Pengujian Odoo pada database development memakai selector `--test-tags /fleetone_driver:TestDriverContactPhoto` bersama `--test-enable --stop-after-init` saat upgrade, sesuai interpreter/konfigurasi instalasi Anda.
