# Dataset

## Isi

UU 22/2009 mengatur lalu lintas dan angkutan jalan: definisi (Pasal 1), kendaraan dan persyaratannya, SIM,
tata cara berlalu lintas (kewajiban helm ada di Pasal 106), kecelakaan, dan ketentuan pidana (BAB XX,
Pasal 273-317) yang menjadi dasar tilang. Bagian Penjelasan menerangkan maksud pasal tertentu.

UU 1/2026 Pasal II mengubah ancaman pidana itu sejak 2 Januari 2026. Kurungan dihapus dari pasal yang mengancam
kurungan dan denda sekaligus, dan nominal denda UU 22/2009 tetap.

| Dokumen | Yang diindeks | Chunk |
|---|---|---|
| UU 22/2009 LLAJ (PDF 203 hlm., teks bersih) | Batang tubuh 326 pasal per ayat/angka, ditambah Penjelasan yang isinya bukan sekadar "Cukup jelas." (463 entri dibuang) | 925 |
| UU 1/2026 Penyesuaian Pidana, Pasal II (PDF hasil OCR) | Teks yang dibersihkan manual di `data/processed/uu1_2026_pasal_II.md` | 19 |
| Lampiran UU 1/2026 untuk pasal tilang | Baris `data/sanksi/sanksi_llaj.csv` yang sudah dicocokkan dengan PDF (`terverifikasi=true`) | 11 |

Total 955 chunk. Setiap chunk paling panjang 128 token dan diawali prefix konteks, misalnya
`UU 22/2009 Pasal 291 ayat (1): ...`. Contohnya ada di `data/processed/chunks.jsonl`. Kolom CSV sanksi dijelaskan
di [data_sanksi.md](data_sanksi.md), dan hasil pencocokan data 2026 dengan PDF ada di
[verifikasi_data.md](verifikasi_data.md).

## File sumber (`data/raw/`)

| Nama file | Dokumen | Kualitas teks | Halaman penting |
|---|---|---|---|
| `UU Nomor 22 Tahun 2009.pdf` | UU 22/2009 tentang Lalu Lintas dan Angkutan Jalan | Bersih, 203 halaman | Batang tubuh hlm. 1-143, Penjelasan mulai hlm. 144, BAB XX (Ketentuan Pidana) hlm. 127-141 |
| `UU Nomor 1 Tahun 2026.pdf` | UU 1/2026 tentang Penyesuaian Pidana | Hasil OCR, banyak salah baca, 260 halaman | Pasal II ayat (1)-(11) hlm. 3-6, Penjelasan Pasal II hlm. 54-55, Lampiran No. 67 (UU 22/2009) hlm. 114-120, Lampiran No. 166 (UU 6/2023 bagian LLAJ) hlm. 212 |

| Nama file | Tanggal unduh | Sumber |
|---|---|---|
| `UU Nomor 22 Tahun 2009.pdf` | 2026-12-07 | |
| `UU Nomor 1 Tahun 2026.pdf` | 2026-12-07 | |

## Hasil inspeksi PDF

`python scripts/inspect_pdf.py` (2026-12-07) untuk UU 22/2009:

| Cek | Hasil |
|---|---|
| Jumlah halaman | 203, semua berteks (bukan hasil scan) |
| Batang tubuh | hlm. PDF 1-143, 326 judul pasal unik |
| Penjelasan | mulai hlm. PDF 144 (judulnya ditulis berspasi: `P E N J E L A S A N`) |
| Judul `Pasal 291` | hlm. 133 (batang tubuh) dan hlm. 200 (Penjelasan) |
| Noise | nomor halaman `- 133 -`, kata sambung `Pasal 292 . . .`, dan judul pasal yang diawali spasi |

## Catatan ingestion

- UU 22/2009: nomor halaman `- 133 -` dan kata sambung seperti `Pasal 292 . . .` dibuang. Di hasil ekstraksi
  pypdf, kata sambung ini muncul di atas teks halaman.
- UU 1/2026 tidak diindeks penuh. Sebagian besar isinya penyesuaian UU lain, dan hasil OCR-nya kotor
  ("Tah:un", "ancarnan", "2ao" untuk 280). Yang diindeks hanya Pasal II dan Penjelasannya, dari markdown yang
  dibersihkan manual. Angka dari Lampiran ada di `data/sanksi/sanksi_llaj.csv`.
- UU 6/2023 (Cipta Kerja) mengubah beberapa pasal UU 22/2009, setidaknya Pasal 302 dan 305, dan kemungkinan 308.
  PDF-nya belum diunduh. Untuk pasal-pasal itu, ambil bagian LLAJ dari UU 6/2023 kalau butuh rumusan yang akurat.
