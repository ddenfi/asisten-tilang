# Kamus Kolom `sanksi_llaj.csv`

63 baris: setiap ayat ancaman pidana di Bab XX UU 22/2009 (Pasal 273-313).
Pasal 314-317 tidak masuk karena bukan ancaman untuk perbuatan tertentu
(pidana tambahan, korporasi, penggolongan, nilai tukar). Pasal-pasal itu tetap diindeks di RAG.

## Sumber data

| Sumber | Dipakai untuk |
|---|---|
| `data/raw/UU Nomor 22 Tahun 2009.pdf`, hlm. PDF 127-141 | rumusan perbuatan, ancaman asli 2009, pasal kewajiban |
| `data/raw/UU Nomor 1 Tahun 2026.pdf`, Lampiran No. 67 (hlm. PDF 114-120) dan No. 166 (hlm. PDF 212) | **ancaman yang berlaku sejak 2 Januari 2026** |
| Pasal 316 UU 22/2009 | kolom `kategori_uu` (pelanggaran / kejahatan) |
| Pasal 79 KUHP (UU 1/2023) | konversi kategori denda ke rupiah |

Nilai kategori denda (Pasal 79 KUHP): I Rp1 juta, II Rp10 juta, III Rp50 juta, IV Rp200 juta,
V Rp500 juta, VI Rp2 miliar, VII Rp5 miliar, VIII Rp50 miliar.

## Kolom

| Kolom | Contoh | Keterangan |
|---|---|---|
| `id` | `S032` | ID baris, unik |
| `uu` | `22/2009` | UU asal pasal |
| `pasal`, `ayat` | `291`, `1` | Ayat kosong kalau pasal tidak berayat |
| `kategori_uu` | `pelanggaran` | Menurut Pasal 316: `pelanggaran` atau `kejahatan` |
| `pelanggaran` | `Pengemudi sepeda motor tidak mengenakan helm SNI` | Ringkasan untuk ditampilkan |
| `kata_kunci` | `ga pakai helm\|tanpa helm` | Frasa santai untuk router, dipisah `\|`. Kosong = tidak dipakai kalkulator. Diisi untuk 33 baris. |
| `jenis_kendaraan` | `sepeda motor` | Subjek/kendaraan yang diatur |
| `pasal_kewajiban` | `106:8` | Pasal yang dilanggar, format `pasal:ayat:huruf`, dipisah `\|` |
| `ancaman_asli_2009` | `kurungan 1 bulan atau denda Rp250.000` | Teks asli UU 22/2009, untuk sejarah dan sitasi |
| `pidana_berlaku` | `penjara 5 tahun` | Pidana badan yang berlaku sejak 2026. **Kosong = hanya denda** (kurungan sudah dihapus) |
| `bentuk_ancaman` | `tunggal` | `tunggal` (hanya denda), `atau`, `dan/atau` (bisa dijatuhkan bersamaan), `dihapus` (pasal sudah tidak berlaku) |
| `denda_berlaku_teks` | `Rp250.000` / `kategori IV` | Bunyi ancaman denda yang berlaku |
| `denda_maks_rupiah` | `250000` | Angka untuk kalkulator. Untuk kategori, sudah dikonversi ke rupiah |
| `dasar_berlaku` | `UU 1/2026 Lampiran No. 67` | Dasar hukum angka yang berlaku |
| `halaman_uu22` | `133` | Halaman PDF UU 22/2009 |
| `halaman_uu1_2026` | `117` | Halaman PDF UU 1/2026 |
| `versi_data` | `berlaku-2026-01-02` | Naikkan versi kalau revisi UU LLAJ berlaku |
| `terverifikasi` | `false` | Ubah ke `true` hanya setelah kamu cocokkan sendiri dengan kedua PDF |
| `catatan` | | Hal yang perlu diperhatikan saat verifikasi |

## Baris yang perlu perhatian khusus

| ID | Pasal | Masalah |
|---|---|---|
| S051 | 308 | **Dihapus UU 6/2023 (Cipta Kerja)** menurut daftar perubahan sekunder, konsisten dengan tidak tercantumnya di Lampiran UU 1/2026. `bentuk_ancaman=dihapus`, tidak dijadikan chunk sanksi dan tidak dipakai kalkulator. |
| S006 | 274 ayat (2) | Tidak tercantum di Lampiran, tapi ancamannya merujuk ayat (1), jadi disamakan. |
| S045, S048 | 302, 305 | Diubah UU 6/2023. Angka sudah sesuai Lampiran No. 166, rumusan perbuatan masih versi 2009. Tetap dijadikan chunk dengan catatan. |
| S021, S024 | 287(1), 287(4) | Pemetaan kata kunci "lawan arah", "strobo" adalah interpretasi umum, bukan bunyi pasal. |
| S016 | 283 | "main hp" dan "mabuk" didukung Penjelasan Pasal 106 ayat (1) (menggunakan telepon, minuman beralkohol). |

## Aturan untuk kalkulator (`sanksi.py`)

- Pakai hanya baris dengan `kata_kunci` terisi, `terverifikasi=true`, dan `pidana_berlaku` kosong
  (denda tunggal). Pasal yang ancamannya penjara (kecelakaan, ugal-ugalan, tabrak lari) dijawab lewat RAG,
  bukan dengan angka dari kalkulator.
- Pencocokan kata kunci: **frasa terpanjang dulu, lalu tandai bagian teks yang sudah cocok.**
  "penumpang ga pakai helm" harus cocok ke 291 ayat (2) saja, bukan ke 291 ayat (1) juga.
