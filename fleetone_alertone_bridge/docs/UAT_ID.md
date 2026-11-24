# UAT — FleetOne AlertOne Bridge

Seluruh pengujian runtime di bawah berstatus **BELUM DIJALANKAN** pada saat paket dibuat. Catat hasil, user, company, kode katalog, source ID, run dan alert reference. Gunakan salinan database lengkap dengan filestore.

## Persiapan

Siapkan dua company, Manager, Viewer, evaluator read-only lintas domain yang diperlukan, assignee dan user tanpa akses sumber. Siapkan Recipient Group, SMTP uji internal, license, fluid/PM, Trip, kewajiban inspeksi, temuan kritis dan premi latihan. Pastikan proses sumber berfungsi sebelum menilai bridge.

## Penerimaan

| ID | Uji | Hasil wajib |
|---|---|---|
| AB-01 | Install addon pada baseline terbaru | Registry/UI berhasil; tidak ada missing import/file/XML/button target |
| AB-02 | Lihat Catalogue | 125 entri; seluruh 116 kode sebelumnya ada; empat gap terlihat |
| AB-03 | Prepare company/katalog dua kali | Tidak menggandakan binding atau menimpa konfigurasi lama |
| AB-04 | Validate dengan source/field optional belum terpasang | Tetap Draft dan pesan jelas; tidak ada rule aktif palsu |
| AB-05 | Isi selector legal/fluid/PM melalui field pilihan | Kandidat sesuai tipe/service point/kode actual |
| AB-06 | Selector tumpang tindih kategori aktif | Aktivasi ditolak bila overlap terdeteksi; record baru tidak menghasilkan kategori ganda |
| AB-07 | Masukkan Python/code sebagai selector | Ditolak sebagai domain tidak valid; tidak dieksekusi |
| AB-08 | Preview | Ada run/kandidat; tidak ada live alert/episode baru |
| AB-09 | Activate tanpa Validate | Ditolak pada server |
| AB-10 | Viewer memanggil activation/write state lewat RPC | Ditolak walaupun mengetahui method/ID |
| AB-11 | Ubah evaluator ke user lain sebagai non-System Administrator | Ditolak |
| AB-12 | Sumber company B dievaluasi oleh binding company A | Tidak dibuat alert lintas company |
| AB-13 | Assignee tidak memiliki akses model/record sumber | Validasi/evaluasi gagal dengan evidence; tidak mengirim data ke user tersebut |
| AB-14 | Group berisi user eksternal/tidak berhak | Snapshot penerima hanya berisi user internal yang berhak |
| AB-15 | Setelah alert dibuat, cabut akses sumber lalu kirim reminder | Penerima yang tidak lagi berhak dipangkas; Open Source tetap menolak akses |
| AB-16 | Assign/escalate ke user/team tidak berhak | Ditolak; identitas sumber tidak dapat diganti untuk melewati proteksi |
| AB-17 | Evaluasi source/stage/cycle sama berulang | Tetap satu current alert, tidak ada spam create |
| AB-18 | Dua proses evaluasi binding sama bersamaan | Lock mencegah duplikasi episode/alert |
| AB-19 | Stage low → high → medium | Riwayat stage tersimpan; current alert baru tidak memakai record lama yang sudah closed |
| AB-20 | Kondisi clear lalu aktif lagi / renewal cycle berubah | Generation baru; histori lama tetap ada |
| AB-21 | Acknowledge dan Snooze | Tidak mengubah source due, stock, meter, safety hold atau paid |
| AB-22 | Resolve manual dengan Reopen After Hours=0 | Alert closed; episode tetap aktif bila sumber masih bermasalah |
| AB-23 | Reopen After Hours>0 pada kondisi tetap aktif | Dibuka kembali setelah batas; tidak menggandakan source episode |
| AB-24 | STNK/SIM diperpanjang melalui owner | Alert lama diselesaikan setelah source tidak memenuhi kondisi lama |
| AB-25 | Tanggal due hari ini pada WITA | Date stage Due sepanjang hari lokal; bukan Overdue sejak 08:01 |
| AB-26 | Datetime check-in terlewati | Overdue menurut batas jam, berbeda dari Date-only |
| AB-27 | Oli sisa 637 km; owner Upcoming, due-soon threshold 500 | Bridge mengikuti Upcoming; tidak memaksakan Due Soon |
| AB-28 | Meter mencapai batas lebih dahulu dari tanggal | Status owner due/overdue menghasilkan reminder yang sesuai |
| AB-29 | Owner baseline/meter menjadi data_review | Alert lama dipertahankan, Run Partial/Error; tidak dianggap selesai |
| AB-30 | Replacement/service sah ter-post | Source next due berubah, siklus lama selesai/diganti sesuai kondisi |
| AB-31 | Kewajiban inspeksi due lalu inspection ter-post Fail | Alert kewajiban dapat selesai; temuan kritis tetap dipantau |
| AB-32 | Temuan kritis Deferred | Alert kritis tetap aktif; safety hold tidak dilepas bridge |
| AB-33 | Closed RO + re-inspection + review Verified | Owner menutup temuan; bridge baru kemudian resolve kondisi kritis |
| AB-34 | Premi Paid / saldo denda nol | Alert selesai; bridge tidak membuat payment atau journal |
| AB-35 | Unit SOLD | Pengingat operasional yang terkait dihentikan sesuai scope; denda/keuangan tidak dibatalkan otomatis |
| AB-36 | Source keluar selector, archived, deleted atau pindah company | Reconcile menutup monitor dengan catatan lingkup; bukan bukti pembayaran/service |
| AB-37 | Source tidak dapat dibaca saat recheck | Alert dipertahankan; error terlihat pada run |
| AB-38 | Lebih dari 100 kandidat dan 100 episode | Cursor maju, batch dibatasi, record berikutnya diproses pada run selanjutnya |
| AB-39 | Pause binding | Evaluasi dan notifikasi bridge berhenti; histori serta transaksi sumber tetap ada |
| AB-40 | Core AlertOne lain di luar bridge | Workflow/delivery lama tetap berjalan tanpa proses bisnis baru |
| AB-41 | Popup | Penerima sah memperoleh tombol native; Close popup bukan Resolve source |
| AB-42 | Email | Uji antrean dan mailbox; queued tidak dicatat sebagai bukti diterima |
| AB-43 | Delivery failed lalu delivered berikutnya pada recipient/channel sama | Health condition 124 dapat clear sesuai bukti berikutnya |
| AB-44 | Evaluasi binding error/stale | Last Run berbeda dari Last Success; health 125 dapat mendeteksi keterlambatan |
| AB-45 | Semua worker berhenti | Tidak mengklaim in-app monitor tetap dapat mengirim; pemantauan eksternal diuji terpisah |
| AB-46 | Buka smart button Vehicle/Trip | Hanya alert sesuai scope user yang terlihat; form lama tetap berfungsi |
| AB-47 | Uji source workflow Trip, Meter, RO, stock dan inspeksi | Tidak ada perubahan transaksi akibat acknowledge/snooze/resolve alert |
| AB-48 | Upgrade definisi katalog berikutnya | Digest memaksa Pause/Validate/Activate bila definisi berubah; tidak mengubah perilaku aktif diam-diam |
| AB-49 | Loan/payroll-payment/RMA/fiskal source gap | Tidak bisa diaktifkan; tidak ada kewajiban fiktif dibuat |
| AB-50 | Pengguna mencoba menghapus audit atau mengganti provenance | Ditolak pada server, termasuk lewat import/write langsung |

## Tes ORM yang disertakan

22 kasus bertag `fleetone_alertone_bridge`, mencakup catalogue, konfigurasi, controlled state, dedup, source clear, cycle/stage, reopen, preview, audit, provenance, source gap, selector, invariant source-write dan role Viewer. Belum dieksekusi di lingkungan target.

## Kriteria penerimaan

Kasus security, company, source preservation, dedup dan resolution wajib lulus. Pengujian email/popup tidak boleh digantikan oleh keberhasilan parse XML. Empat source gap serta ketergantungan native/optional harus tetap terlihat sebagai batas cakupan, bukan dipaksakan PASS.
