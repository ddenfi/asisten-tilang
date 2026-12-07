# Dokumen Sumber

| Nama file | Dokumen | Kualitas teks | Catatan |
|---|---|---|---|
| `UU Nomor 22 Tahun 2009.pdf` | UU 22/2009 tentang Lalu Lintas dan Angkutan Jalan | Bersih, 203 halaman | Batang tubuh hlm. 1-143, Penjelasan mulai hlm. 144. Bab XX (Ketentuan Pidana) hlm. 127-141. |
| `UU Nomor 1 Tahun 2026.pdf` | UU 1/2026 tentang Penyesuaian Pidana | **Hasil OCR, banyak salah baca**, 260 halaman | Yang relevan: Pasal II (hlm. 3-4), Penjelasan Pasal II ayat (4) (hlm. 54), Lampiran No. 67 UU 22/2009 (hlm. 114-120), Lampiran No. 166 UU 6/2023 bagian LLAJ (hlm. 212). |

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
