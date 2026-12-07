# Kolom `data/sanksi/sanksi_llaj.csv`

63 baris, satu untuk setiap ayat ancaman pidana di BAB XX UU 22/2009 (Pasal 273-313). Pasal 314-317 tidak
dimasukkan karena isinya pidana tambahan, korporasi, penggolongan, dan nilai tukar, bukan ancaman untuk
perbuatan tertentu. Keempat pasal itu tetap diindeks di RAG.

## Sumber data

| Sumber | Dipakai untuk |
|---|---|
| `data/raw/UU Nomor 22 Tahun 2009.pdf`, hlm. PDF 127-141 | rumusan perbuatan, ancaman asli 2009, pasal kewajiban |
| `data/raw/UU Nomor 1 Tahun 2026.pdf`, Lampiran No. 67 (hlm. PDF 114-120) dan No. 166 (hlm. PDF 212) | ancaman yang berlaku sejak 2 Januari 2026 |
| Pasal 316 UU 22/2009 | kolom `kategori_uu` (pelanggaran atau kejahatan) |
| Pasal 79 KUHP (UU 1/2023) | konversi kategori denda ke rupiah |

Nilai kategori denda menurut Pasal 79 KUHP: I Rp1 juta, II Rp10 juta, III Rp50 juta, IV Rp200 juta,
V Rp500 juta, VI Rp2 miliar, VII Rp5 miliar, VIII Rp50 miliar.

## Kolom

| Kolom | Contoh | Keterangan |
|---|---|---|
| `id` | `S032` | ID baris, unik |
| `uu` | `22/2009` | UU asal pasal |
| `pasal`, `ayat` | `291`, `1` | `ayat` kosong untuk pasal tanpa ayat |
| `kategori_uu` | `pelanggaran` | Menurut Pasal 316: `pelanggaran` atau `kejahatan` |
| `pelanggaran` | `Pengemudi sepeda motor tidak mengenakan helm SNI` | Ringkasan untuk ditampilkan |
| `kata_kunci` | `ga pakai helm\|tanpa helm` | Frasa sehari-hari untuk router, dipisah `\|`. Terisi di 33 baris; baris yang kosong tidak dipakai kalkulator |
| `jenis_kendaraan` | `sepeda motor` | Subjek atau kendaraan yang diatur |
| `pasal_kewajiban` | `106:8` | Pasal yang dilanggar, format `pasal:ayat:huruf`, dipisah `\|` |
| `ancaman_asli_2009` | `kurungan 1 bulan atau denda Rp250.000` | Bunyi ancaman di UU 22/2009 |
| `pidana_berlaku` | `penjara 5 tahun` | Pidana badan yang berlaku sejak 2026. Kosong berarti hanya denda karena kurungan sudah dihapus |
| `bentuk_ancaman` | `tunggal` | `tunggal` (hanya denda), `atau`, `dan/atau` (bisa dijatuhkan bersamaan), atau `dihapus` (pasal tidak berlaku lagi) |
| `denda_berlaku_teks` | `Rp250.000` / `kategori IV` | Bunyi ancaman denda yang berlaku |
| `denda_maks_rupiah` | `250000` | Angka untuk kalkulator; kategori sudah dikonversi ke rupiah |
| `dasar_berlaku` | `UU 1/2026 Lampiran No. 67` | Dasar hukum angka yang berlaku |
| `halaman_uu22` | `133` | Halaman PDF UU 22/2009 |
| `halaman_uu1_2026` | `117` | Halaman PDF UU 1/2026 |
| `versi_data` | `berlaku-2026-01-02` | Dinaikkan kalau ada revisi UU LLAJ yang berlaku |
| `terverifikasi` | `true` | `true` hanya untuk baris yang sudah dicocokkan dengan kedua PDF. Baris `false` tidak masuk korpus |
| `catatan` | | Hal yang perlu diperhatikan saat verifikasi |

## Baris dengan catatan khusus

| ID | Pasal | Catatan |
|---|---|---|
| S051 | 308 | Dihapus UU 6/2023 (Cipta Kerja) menurut daftar perubahan sekunder; pasal ini juga tidak tercantum di Lampiran UU 1/2026. `bentuk_ancaman=dihapus`, jadi tidak dijadikan chunk sanksi dan tidak dipakai kalkulator |
| S006 | 274 ayat (2) | Tidak tercantum di Lampiran, tetapi ancamannya merujuk ayat (1), jadi disamakan |
| S045, S048 | 302, 305 | Diubah UU 6/2023. Angkanya sesuai Lampiran No. 166, rumusan perbuatannya masih versi 2009. Tetap dijadikan chunk dengan catatan |
| S021, S024 | 287(1), 287(4) | Kata kunci "lawan arah" dan "strobo" adalah tafsiran umum, tidak tertulis di pasal |
| S016 | 283 | "main hp" dan "mabuk" didukung Penjelasan Pasal 106 ayat (1) (menggunakan telepon, minuman beralkohol) |

## Aturan kalkulator (`sanksi.py`, opsional, belum dibuat)

- Hanya memakai baris yang `kata_kunci`-nya terisi, `terverifikasi=true`, dan `pidana_berlaku`-nya kosong
  (denda tunggal). Pasal yang ancamannya penjara (kecelakaan, ugal-ugalan, tabrak lari) dijawab lewat RAG.
- Kata kunci dicocokkan mulai dari frasa terpanjang, lalu bagian teks yang sudah cocok ditandai. Dengan begitu
  "penumpang ga pakai helm" hanya cocok ke 291 ayat (2) dan tidak ikut cocok ke 291 ayat (1).
