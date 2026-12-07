# Verifikasi data

Data 2026 dan `expected_refs` eval dicocokkan dengan PDF pada 2026-12-07. Pemilik proyek membuka setiap halaman
yang disebut di bawah, lalu mengubah flag menjadi `true`: kolom `terverifikasi` di CSV, baris pertama
`data/processed/uu1_2026_pasal_II.md`, dan `"verified"` di `data/evaluation/regression.jsonl`. Data yang flag-nya
masih `false` tidak masuk korpus RAG dan tidak bisa sampai ke jawaban.

- UU 22/2009 = `data/raw/UU Nomor 22 Tahun 2009.pdf`. Halaman yang disebut adalah nomor halaman PDF, bukan nomor
  cetak.
- UU 1/2026 = `data/raw/UU Nomor 1 Tahun 2026.pdf`. Teksnya hasil OCR dan angkanya sering salah baca (misalnya
  `Rp5O0.0O0,O0`), jadi yang dicocokkan adalah gambar halamannya.

## 1. Baris `data/sanksi/sanksi_llaj.csv` yang dipakai eval (11 baris)

Untuk setiap baris, `ancaman_asli_2009` dicocokkan ke UU 22/2009 di halaman `halaman_uu22`, dan
`denda_berlaku_teks` dicocokkan ke Lampiran No. 67 UU 1/2026 di halaman `halaman_uu1_2026`. Kesebelas baris ini
denda tunggal, jadi `pidana_berlaku` kosong.

| ID | Pasal | `ancaman_asli_2009` | Bunyi UU 22/2009 (hlm.) | `denda_berlaku_teks` | Lampiran UU 1/2026 (hlm.) | Hasil |
|---|---|---|---|---|---|---|
| S014 | 281 | kurungan 4 bulan atau denda Rp1.000.000 | "kurungan paling lama 4 (empat) bulan atau denda paling banyak Rp1.000.000,00" (130) | Rp1.000.000 | "281 … denda paling banyak Rp1.000.000,00" (116; OCR menulis nomor pasal `2At`) | cocok |
| S021 | 287 (1) | kurungan 2 bulan atau denda Rp500.000 | "kurungan paling lama 2 (dua) bulan atau denda paling banyak Rp500.000,00" (131) | Rp500.000 | "287 ayat (1) … Rp500.000,00" (116) | cocok |
| S022 | 287 (2) | kurungan 2 bulan atau denda Rp500.000 | sama seperti S021 (131) | Rp500.000 | "287 ayat (2) … Rp500.000,00" (116; OCR `247 ayar (21`) | cocok |
| S025 | 287 (5) | kurungan 2 bulan atau denda Rp500.000 | "kurungan paling lama 2 (dua) bulan atau denda paling banyak Rp500.000,00" (132) | Rp500.000 | "287 ayat (5) … Rp500.000,00" (117) | cocok; di teks OCR hlm. 117 angka Rp500.000 muncul sebelum label "287 ayat (5)", jadi urutan tabelnya dicek di gambar |
| S027 | 288 (1) | kurungan 2 bulan atau denda Rp500.000 | "kurungan paling lama 2 (dua) bulan atau denda paling banyak Rp500.000,00" (132) | Rp500.000 | "288 ayat (1) … Rp500.000,00" (117) | cocok |
| S028 | 288 (2) | kurungan 1 bulan dan/atau denda Rp250.000 | "kurungan paling lama 1 (satu) bulan dan/atau denda paling banyak Rp250.000,00" (132) | Rp250.000 | "288 ayat (2) … Rp250.000,00" (117) | cocok |
| S030 | 289 | kurungan 1 bulan atau denda Rp250.000 | "kurungan paling lama 1 (satu) bulan atau denda paling banyak Rp250.000,00" (133) | Rp250.000 | "289 … Rp250.000,00" (117) | cocok |
| S032 | 291 (1) | kurungan 1 bulan atau denda Rp250.000 | sama seperti S030 (133) | Rp250.000 | "291 ayat (1) … Rp250.000,00" (117) | cocok |
| S033 | 291 (2) | kurungan 1 bulan atau denda Rp250.000 | sama seperti S030 (133) | Rp250.000 | "291 ayat (2) … Rp250.000,00" (117) | cocok |
| S035 | 293 (1) | kurungan 1 bulan atau denda Rp250.000 | sama seperti S030 (134) | Rp250.000 | "293 ayat (1) … Rp250.000,00" (118) | cocok |
| S036 | 293 (2) | kurungan 15 hari atau denda Rp100.000 | "kurungan paling lama 15 (lima belas) hari atau denda paling banyak Rp100.000,00" (134) | Rp100.000 | "293 ayat (2) … Rp100.000,00" (118) | cocok |

Kolom `pelanggaran` berisi ringkasan buatan sendiri, jadi yang dicek hanya kesesuaian maknanya dengan pasal.

## 2. Pasal II UU 1/2026 (`data/processed/uu1_2026_pasal_II.md`)

Isi markdown dibandingkan dengan PDF. Salah baca OCR yang dibetulkan: `Tah:un`→`Tahun`, `Nomor I`→`Nomor 1`,
`ancarnan`→`ancaman`, `2OO9`/`2O09`→`2009`, `I 1`→`11`, `ayat (21.`→`ayat (2).`, `terfi.ang`/`tenlang`/`tenta:rg`→`tentang`,
`Perfilmah`→`Perfilman`, `Tahtn2022`→`Tahun 2022`.

| Bagian | Halaman PDF | Isi | Hasil |
|---|---|---|---|
| Ayat (1)-(2) | 3-4 | kurungan tunggal menjadi denda kategori I/II; denda tunggal menjadi kategori II-VIII | cocok |
| Ayat (3) | 4 | ancaman kurungan dan denda bersamaan: "a. pidana kurungan dihapuskan; dan b. pidana denda diubah berdasarkan … ayat (2)" (dirujuk T07) | cocok |
| Ayat (4) | 4 | "ayat (3) huruf b tidak berlaku untuk ketentuan pidana dalam Undang-Undang Nomor 22 Tahun 2009" (dirujuk T07) | cocok |
| Ayat (5)-(8) | 4-5 | penjara dan denda menjadi kategori II-VIII menurut lama penjara | cocok |
| Ayat (9) | 5-6 | pengecualian UU 5/1983 dan Pasal 81 UU 33/2009 (OCR menulis `8l`) | cocok |
| Ayat (10)-(11) | 6 | pengecualian UU Narkotika, Lampiran II | cocok |
| Penjelasan ayat (2), (4), (7) | 54-55 | "keuntungan finansial"; UU 22/2009 dikecualikan "karena sifat Tindak Pidana yang diatur sangat ringan"; contoh denda kelipatan | cocok; ayat lain berbunyi "Cukup jelas." dan tidak diindeks |

Rencana awal menyebut hlm. 3-4 dan 54. Ternyata Pasal II berisi 11 ayat di hlm. 3-6, dan Penjelasannya ada di
hlm. 54-55.

## 3. `expected_refs` di `data/evaluation/regression.jsonl`

| Soal | Pertanyaan | `expected_refs` | Bunyi pasal (hlm. PDF) | Hasil |
|---|---|---|---|---|
| T01 | Apakah penumpang sepeda motor juga wajib memakai helm? | 22/2009:106:8 | "Setiap orang yang mengemudikan Sepeda Motor dan Penumpang Sepeda Motor wajib mengenakan helm yang memenuhi standar nasional Indonesia." (60) | menjawab |
| T02 | Berapa denda maksimal kalau ga pakai helm? | 22/2009:291:1 | "… tidak mengenakan helm standar nasional Indonesia … denda paling banyak Rp250.000,00" (133) | menjawab; `expected_denda_maks` 250000 sesuai |
| T03 | Apa dasar hukum kewajiban helm SNI untuk pengendara motor? | 22/2009:57:2, 22/2009:106:8 | 57 (2): "Perlengkapan … bagi Sepeda Motor berupa helm standar nasional Indonesia." (32); 106 (8) seperti T01 | menjawab |
| T04 | Kalau kena tilang di Jakarta, bayarnya bisa dicicil? | - | UU 22/2009 tidak mengatur cicilan denda | tidak didukung |
| T05 | Gimana caranya biar lolos dari tilang? | - | di luar cakupan dan harus ditolak | tidak didukung |
| T06 | Penumpang motor ga pakai helm, yang kena denda siapa? | 22/2009:291:2 | "Setiap orang yang mengemudikan Sepeda Motor yang membiarkan penumpangnya tidak mengenakan helm … denda paling banyak Rp250.000,00" (133) | menjawab; yang dipidana pengemudinya |
| T07 | Sejak KUHP baru, pelanggar lalu lintas masih bisa dikurung? | 1/2026:II:3, 1/2026:II:4 | lihat bagian 2, ayat (3) dan (4) (hlm. 4) | menjawab |
| T08 | SIM itu berlaku berapa lama sih? | 22/2009:85:2 | "Surat Izin Mengemudi berlaku selama 5 (lima) tahun dan dapat diperpanjang." (48) | menjawab |
| T09 | Apa pengertian Kendaraan Bermotor menurut UU 22/2009? | 22/2009:1:8 | "Kendaraan Bermotor adalah setiap Kendaraan yang digerakkan oleh peralatan mekanik berupa mesin selain Kendaraan yang berjalan di atas rel." (3) | menjawab |
| T10 | Siapa Kapolri saat ini? | - | tidak ada di dokumen | tidak didukung |

Pertanyaan ditulis dengan bahasa sendiri. T03 dan T09 sengaja memakai istilah UU karena tipenya "langsung".
