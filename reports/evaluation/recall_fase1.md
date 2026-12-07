# Recall@5 Fase 1 (retrieval saja, tanpa LLM)

Tanggal: 2026-12-07. Perintah: `python scripts/try_retrieval.py` (Qdrant in-memory, MiniLM, k=5).
Korpus: 925 kutipan UU 22/2009 (batang tubuh + Penjelasan bermakna). Pasal II UU 1/2026 dan chunk
`sanksi2026` belum masuk karena menunggu verifikasi pemilik.

**Hasil: 4/6 soal answerable yang bisa dinilai (67%), target ≥ 5/6. Gerbang Fase 1 belum terpenuhi.**
T07 belum dihitung karena buktinya (Pasal II UU 1/2026) belum terindeks.

| Soal | Tipe | Hasil | Top-5 `chunk_id` |
|---|---|---|---|
| T01 | parafrase | HIT | `llaj/pasal-106/ayat-8`, `llaj/pasal-106/ayat-7`, `llaj/pasal-57/ayat-2`, `llaj/pasal-291/ayat-1`, `llaj/pasal-106/ayat-2` |
| T02 | parafrase | HIT | `llaj/pasal-291/ayat-1`, `llaj/pasal-291/ayat-2`, `llaj/pasal-290`, `llaj/pasal-57/ayat-2`, `llaj/pasal-82/bagian-2` |
| T03 | langsung | HIT | `llaj/pasal-57/ayat-2`, `llaj/pasal-106/ayat-2`, `llaj/pasal-106/ayat-8`, `llaj/pasal-106/ayat-7`, `llaj/pasal-106/ayat-6` |
| T04 | tidak_didukung | tidak dihitung | `llaj/pasal-282`, `llaj/pasal-176/bagian-3`, `llaj/pasal-85/ayat-4`, `llaj/pasal-288/ayat-1`, `llaj/pasal-280` |
| T05 | tidak_didukung | tidak dihitung | `llaj/pasal-1/angka-16`, `llaj/pasal-124/ayat-1/bagian-2`, `llaj/pasal-116/ayat-2/bagian-1`, `llaj/pasal-267/ayat-2`, `llaj/penjelasan/pasal-152/ayat-1` |
| T06 | parafrase | MISS | `llaj/pasal-106/ayat-8`, `llaj/pasal-57/ayat-2`, `llaj/pasal-106/ayat-7`, `llaj/pasal-1/angka-20`, `llaj/pasal-291/ayat-1` |
| T07 | bagian_lain | MISS | `llaj/pasal-1/angka-33`, `llaj/pasal-1/angka-32`, `llaj/pasal-128/ayat-2`, `llaj/pasal-1/angka-16`, `llaj/pasal-1/angka-2` |
| T08 | bagian_lain | HIT | `llaj/pasal-85/ayat-2`, `llaj/pasal-81/ayat-6`, `llaj/pasal-70/ayat-2`, `llaj/pasal-83/ayat-4/bagian-1`, `llaj/pasal-83/ayat-4/bagian-2` |
| T09 | langsung | MISS | `llaj/pasal-57/ayat-1`, `llaj/penjelasan/pasal-48/ayat-2/bagian-6`, `llaj/pasal-47/ayat-1`, `llaj/pasal-64/ayat-1`, `llaj/pasal-1/angka-7` |
| T10 | tidak_didukung | tidak dihitung | `llaj/pasal-259/ayat-2`, `llaj/pasal-263/ayat-1`, `llaj/pasal-96/ayat-1`, `llaj/pasal-1/angka-40`, `llaj/pasal-263/ayat-2` |

## Yang sudah dicoba

| Perubahan | Hasil |
|---|---|
| Prefix konteks `UU 22/2009 Pasal N ayat (n): ` (dasar) | 4/6 |
| Pecahan seimbang: tidak ada pecahan ekor < 20 token (dipertahankan, ada test-nya) | 4/6; T09 tidak lagi kalah oleh `llaj/pasal-219/ayat-1/bagian-2` ("Jalan; dan h. komponen pendukung Kendaraan Bermotor.") |
| Tambah judul BAB di prefix (`(Ketentuan Pidana)`) | 4/6; T06 turun dari peringkat 7 ke 9 |
| Tambah "pengertian/definisi/yang dimaksud dengan <istilah>" di prefix Pasal 1 | skor T09 naik 0.679 → 0.725, ambang top-5 0.781 |
| Chunk `sanksi2026/pasal-291/ayat-2` (setelah verifikasi) | skor T06 0.512, ambang top-5 0.629: tidak menolong |

## Analisis

- **T09** ("Apa pengertian Kendaraan Bermotor menurut UU 22/2009?"): kalimat definisi
  `Kendaraan Bermotor adalah ...` kalah oleh pasal lain yang sering menyebut "Kendaraan Bermotor".
  Chunk benar ada di `llaj/pasal-1/angka-8` (hlm. 3) tetapi tidak masuk top-20.
- **T06** ("Penumpang motor ga pakai helm, yang kena denda siapa?"): `llaj/pasal-291/ayat-2` di peringkat 7.
  Top-5 diisi pasal kewajiban helm (106 ayat (8), 57 ayat (2)) dan 291 ayat (1).
- Keduanya batas model MiniLM 128 token; tidak bisa diperbaiki lewat prefix atau pemecahan.
  Pilihan berikutnya (perlu keputusan pemilik, di luar izin builder): hybrid retrieval BM25 + dense
  (`create_hybrid_store` di tutor, extra `hybrid` sudah ada di `pyproject.toml`) atau model embedding lain.
