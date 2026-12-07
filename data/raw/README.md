# Dokumen Sumber

## Isi dataset

UU 22/2009 mengatur lalu lintas dan angkutan jalan: definisi (Pasal 1), kendaraan dan persyaratannya,
SIM, tata cara berlalu lintas (termasuk kewajiban helm di Pasal 106), kecelakaan, hingga ketentuan pidana
(BAB XX, Pasal 273-317) yang menjadi dasar tilang. Penjelasannya menerangkan maksud pasal tertentu.
UU 1/2026 Pasal II mengubah cara membaca ancaman pidana itu sejak 2 Januari 2026: pidana kurungan di
pasal yang mengancam kurungan dan denda sekaligus dihapus, sedangkan nominal denda UU 22/2009 tetap.

Hasil `python scripts/inspect_pdf.py` (2026-12-07) untuk UU 22/2009:

| Cek | Hasil |
|---|---|
| Jumlah halaman | 203, semua berteks (bukan hasil scan) |
| Batang tubuh | hlm. PDF 1-143, 326 judul pasal unik |
| Penjelasan | mulai hlm. PDF 144 (judul berspasi `P E N J E L A S A N`) |
| Judul `Pasal 291` | hlm. 133 (batang tubuh) dan hlm. 200 (Penjelasan) |
| Noise | nomor halaman `- 133 -` dan kata sambung `Pasal 292 . . .`; judul pasal diawali spasi |

| Nama file | Dokumen | Kualitas teks | Catatan |
|---|---|---|---|
| `UU Nomor 22 Tahun 2009.pdf` | UU 22/2009 tentang Lalu Lintas dan Angkutan Jalan | Bersih, 203 halaman | Batang tubuh hlm. 1-143, Penjelasan mulai hlm. 144. Bab XX (Ketentuan Pidana) hlm. 127-141. |
| `UU Nomor 1 Tahun 2026.pdf` | UU 1/2026 tentang Penyesuaian Pidana | **Hasil OCR, banyak salah baca**, 260 halaman | Yang relevan: Pasal II ayat (1)-(11) (hlm. 3-6), Penjelasan Pasal II (hlm. 54-55), Lampiran No. 67 UU 22/2009 (hlm. 114-120), Lampiran No. 166 UU 6/2023 bagian LLAJ (hlm. 212). |

## Catatan untuk ingestion (Tahap 2-4)

- **UU 22/2009:** noise yang perlu dibuang adalah nomor halaman `- 133 -` dan kata sambung seperti
  `Pasal 292 . . .`. Pada hasil ekstraksi pypdf, kata sambung ini muncul di **atas** halaman, bukan di bawah.
- **UU 1/2026:** jangan indeks 260 halaman penuh. Sebagian besar isinya penyesuaian UU lain dan hasil OCR-nya kotor
  ("Tah:un", "ancarnan", "2ao" untuk 280). Cukup indeks Pasal II beserta Penjelasannya, dan bersihkan manual
  bagian itu kalau perlu. Angka dari Lampiran sudah dipindahkan ke `data/sanksi/sanksi_llaj.csv`.
- **UU 6/2023 (Cipta Kerja)** mengubah beberapa pasal UU 22/2009 (minimal Pasal 302 dan 305, kemungkinan 308).
  Belum diunduh. Kalau ingin akurat untuk pasal-pasal itu, ambil bagian LLAJ dari UU 6/2023.

| Nama file | Tanggal unduh | Sumber |
|---|---|---|
| `UU Nomor 22 Tahun 2009.pdf` | 2026-12-07 | |
| `UU Nomor 1 Tahun 2026.pdf` | 2026-12-07 | |
