# QueryOne 19.0.1.2.0 — Status-Aware Workflow Assistant

## Upgrade
Backup database dan addon queryone. Stop Odoo service port 8070. Merge/overwrite folder queryone dari ZIP ke addons path aktif (misalnya D:\projects\fleetone). Start service, Apps → QueryOne → Upgrade. Ctrl+F5. Jangan uninstall. Pastikan versi 19.0.1.2.0. Tidak perlu rerun data AD-03/04.

## Quick start
QueryOne → Workspace → Queries → pilih query → Validate → Approve → Preview → Preview pada wizard → Result Table. Untuk paket demo: Related Scenarios → pilih Scenario → Validate → Activate → Run Scenario → centang acknowledgement → ketik RUN → Run Scenario. Jika status sudah Approved/Active, lewati tahap yang sudah selesai. Setelah Run, Review Results atau baca Execution Error. Status Guide tersedia di form.

## Batasan
Upgrade hanya tampilan dan dokumentasi; tidak mengubah engine, approval, policy, security, reset, atau transaksi. Preview handler bergantung pada kontrak handler. Tidak ada klaim runtime PASS.

## Query

### Draft
- Arti: Definisi masih dapat disiapkan atau diperbaiki.
- Dampak: Save hanya menyimpan konfigurasi QueryOne; belum menjalankan query bisnis.
- Tindakan: Isi Definition dan Parameters, Save, lalu Validate. Jika tombol tidak ada, hubungi Manager.

### Validated
- Arti: Definisi lulus pemeriksaan; belum memperoleh approval.
- Dampak: Validasi tidak menjalankan query bisnis.
- Tindakan: Klik Approve (Manager). Jika definisi perlu diubah, Reopen Draft lalu validasi ulang.

### Approved
- Arti: Definisi disetujui; policy dan hak akses tetap diperiksa setiap eksekusi.
- Dampak: Approval bukan eksekusi. Preview dan Execute adalah tindakan berbeda.
- Tindakan: Klik Preview, klik Preview lagi pada wizard, lalu periksa Result Table. Untuk paket data pilih Related Scenarios; untuk query mandiri pilih Execute dan konfirmasi.

### Disabled
- Arti: Definisi tidak tersedia untuk eksekusi normal.
- Dampak: Disable tidak menghapus data bisnis atau histori.
- Tindakan: Jika perlu digunakan lagi, Manager memilih Reopen Draft, Validate, Approve.

## Scenario

### Draft
- Arti: Scenario belum siap dijalankan.
- Dampak: Penyimpanan konfigurasi tidak membuat data bisnis.
- Tindakan: Periksa Steps dan query Approved, lalu Validate (Manager).

### Validated
- Arti: Scenario telah melewati validasi definisi.
- Dampak: Belum menjalankan langkah bisnis.
- Tindakan: Klik Activate (Manager). Jika perlu mengubah Steps, Reopen Draft.

### Active
- Arti: Scenario tersedia untuk Run, sesuai policy dan hak akses.
- Dampak: Aktivasi sendiri tidak menulis data bisnis; Run dapat membuat atau mengubah data.
- Tindakan: Klik Run Scenario, periksa database dan environment, isi parameter bila diperlukan, centang persetujuan, ketik RUN, klik Run Scenario. Periksa halaman run.

### Disabled
- Arti: Scenario dinonaktifkan.
- Dampak: Data bisnis dan histori sebelumnya tidak dihapus oleh Disable.
- Tindakan: Manager dapat Reopen Draft, Validate, Activate jika dibutuhkan.

## Query Execution

### Queued
- Arti: Catatan eksekusi menunggu proses.
- Dampak: Belum ada bukti perubahan berhasil dari status ini.
- Tindakan: Refresh dan periksa waktu serta status; jangan membuat eksekusi duplikat. Jika menetap, hubungi Manager.

### Running
- Arti: Eksekusi sedang berlangsung.
- Dampak: Perubahan mungkin masih dalam transaksi; jangan anggap sudah tersimpan.
- Tindakan: Tunggu proses selesai, refresh bila perlu. Jangan menjalankan ulang.

### Success
- Arti: Eksekusi selesai secara teknis; bukan jaminan kelengkapan data bisnis.
- Dampak: Preview dimaksudkan hanya membaca; handler wajib mematuhi kontrak preview. Eksekusi aktual dapat menulis sesuai operation type; hasil Scenario masih bergantung pada outcome run.
- Tindakan: Klik Open Result jika tersedia. Untuk Preview, kembali ke Definition atau Related Scenarios; untuk eksekusi aktual, verifikasi data bisnis. Jika terkait Scenario, periksa Open Scenario Run.

### Failed
- Arti: Eksekusi menemui exception saat diproses.
- Dampak: Perubahan langkah yang gagal dibatalkan pada savepoint normal; langkah lain dapat tetap tersimpan.
- Tindakan: Baca Penyebab kegagalan. Jika terkait Scenario, buka Open Scenario Run. Perbaiki error sebelum mengulang dari Definition atau Scenario.

### Blocked
- Arti: Persiapan eksekusi ditolak, atau Scenario mencatat AccessError/UserError pada langkah.
- Dampak: Langkah yang ditolak tidak menyelesaikan transaksi bisnis; langkah lain mungkin berhasil.
- Tindakan: Baca Error Message: periksa approval, policy, environment, akses, parameter atau aturan bisnis. Jangan menonaktifkan pengamanan hanya untuk memaksa berhasil.

### Rolled Back
- Arti: Langkah sempat berhasil tetapi dibatalkan karena kegagalan Scenario.
- Dampak: Perubahan langkah ini dibatalkan; audit tetap tersedia.
- Tindakan: Klik Open Scenario Run, cari langkah penyebab Failed/Blocked, koreksi lalu jalankan ulang sesuai rerun policy.

### Cancelled
- Arti: Langkah dapat dilewati karena kondisi parameter tidak terpenuhi.
- Dampak: Status ini tidak membuktikan adanya perubahan bisnis; periksa langkah lain.
- Tindakan: Periksa parameter dan kondisi Step melalui Open Scenario Run. Ulang hanya jika memang diperlukan.

## Scenario Run

### Draft
- Arti: Catatan Run belum berjalan.
- Dampak: Belum ada bukti perubahan bisnis dari Run ini.
- Tindakan: Klik Open Scenario untuk memeriksa Steps dan parameter.

### Running
- Arti: Scenario sedang memproses langkah.
- Dampak: Transaksi mungkin masih berjalan; belum ada kepastian hasil akhir.
- Tindakan: Tunggu dan refresh. Jangan menjalankan Scenario yang sama lagi.

### Success
- Arti: Scenario selesai secara teknis. Langkah bersyarat dapat dilewati.
- Dampak: Langkah sukses dapat menyimpan data; nol Created/Updated tidak membuktikan tidak ada perubahan (provenance hanya menghitung yang tercatat).
- Tindakan: Klik Review Results. Periksa Acceptance, data bisnis dan Provenance. Jika INCOMPLETE, lengkapi dahulu.

### Partial
- Arti: Ada kegagalan langkah opsional tanpa kegagalan required yang menentukan status Failed.
- Dampak: Langkah sukses dapat tetap tersimpan, termasuk pada Atomic Whole Scenario tanpa abort.
- Tindakan: Klik Executions, periksa Failed/Blocked; Review Results dan Provenance untuk data yang berhasil. Perbaiki sebelum rerun.

### Failed
- Arti: Scenario memiliki kegagalan required atau dihentikan oleh aturan stop on error.
- Dampak: Atomic per Step: langkah sukses sebelumnya dapat tersimpan. Atomic Whole Scenario: abort membatalkan langkah sukses sebelumnya (Rolled Back); tanpa abort, langkah sukses dapat tetap tersimpan.
- Tindakan: Baca Execution Error di atas, klik Executions untuk status tiap langkah. Periksa atomicity, stop on error, data aktual dan rerun policy sebelum mencoba lagi.

### Reset
- Arti: Run ditandai Reset setelah tidak ada lagi provenance Created yang aktif.
- Dampak: Reset hanya menghapus record Created yang eligible melalui ORM; bukan pemulihan seluruh database atau histori update.
- Tindakan: Klik Provenance, periksa Deleted/Missing dan data existing; Open Scenario bila ingin menjalankan kembali.

### Cancelled
- Arti: Run ditandai dibatalkan; status saja tidak menjelaskan seluruh outcome.
- Dampak: Periksa Execution dan Provenance sebelum menyimpulkan perubahan data.
- Tindakan: Periksa alasan di Message, buka Executions, lalu Open Scenario jika perlu menjalankan kembali.

## Demo Record

### Active
- Arti: Referensi provenance masih aktif, bukan jaminan record bisnis masih ada.
- Dampak: Ownership menentukan apakah record eligible untuk reset.
- Tindakan: Klik Open Business Record jika tersedia; periksa Ownership sebelum reset.

### Deleted by Reset
- Arti: Record tercatat dihapus oleh reset.
- Dampak: Penghapusan target dilakukan melalui ORM; audit tetap ada.
- Tindakan: Periksa hasil reset; jangan menghapus audit.

### Already Missing
- Arti: Target sudah tidak ditemukan saat reset.
- Dampak: Tidak ada penghapusan tambahan untuk target ini.
- Tindakan: Periksa identitas dan histori jika diperlukan.

### Skipped
- Arti: Provenance ditandai dilewati.
- Dampak: Tidak dapat menyimpulkan target dihapus dari status ini.
- Tindakan: Periksa Note dan record bisnis sebelum tindakan lanjut.

## Verifikasi setelah upgrade
Buka Query Definition Approved, Scenario Active, riwayat Failed dan Success, serta Result lama. Periksa panel dinamis, tab Status Guide, tombol lama dan tabel hasil. Jangan menjalankan ulang transaksi hanya untuk menguji UI. Uji dengan query SELECT yang disetujui bila perlu.
