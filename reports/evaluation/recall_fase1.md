# Recall@5 Fase 1 (retrieval saja, tanpa LLM)

Tanggal: 2026-12-07. Perintah: `python scripts/try_retrieval.py` (Qdrant in-memory, k=5).
Mode: **hybrid**, yaitu dense MiniLM ditambah sparse BM25 (`Qdrant/bm25` tanpa stemmer), digabung Qdrant dengan RRF.
Pembanding dense saja: `python scripts/try_retrieval.py --dense`.
Korpus: 925 kutipan UU 22/2009 (batang tubuh + Penjelasan bermakna). Pasal II UU 1/2026 dan chunk
`sanksi2026` belum masuk karena menunggu verifikasi pemilik.

**Hasil hybrid: 5/6 soal answerable yang bisa dinilai (83%), target ≥ 80%. Gerbang Fase 1 terpenuhi.**
Dense saja: 4/6 (67%). T07 belum dihitung karena buktinya (Pasal II UU 1/2026) belum terindeks;
`hasil_*.json` menulis 5/7 karena T07 ikut dihitung sebagai MISS.

Skor di output hybrid adalah skor fusi RRF (berbasis peringkat), bukan cosine, jadi tidak bisa dibandingkan dengan skor dense.

## Hybrid (dipakai)

| Soal | Tipe | Hasil | Top-5 `chunk_id` |
|---|---|---|---|
| T01 | parafrase | HIT | `llaj/pasal-106/ayat-8`, `llaj/pasal-57/ayat-2`, `llaj/pasal-291/ayat-1`, `llaj/pasal-106/ayat-7`, `llaj/pasal-291/ayat-2` |
| T02 | parafrase | HIT | `llaj/pasal-291/ayat-1`, `llaj/pasal-291/ayat-2`, `llaj/pasal-267/ayat-4`, `llaj/pasal-290`, `llaj/pasal-57/ayat-2` |
| T03 | langsung | HIT | `llaj/pasal-57/ayat-2`, `llaj/pasal-106/ayat-8`, `llaj/pasal-106/ayat-2`, `llaj/penjelasan/pasal-220/ayat-1`, `llaj/pasal-106/ayat-7` |
| T04 | tidak_didukung | tidak dihitung | `llaj/pasal-176/bagian-3`, `llaj/pasal-282`, `llaj/pasal-179/ayat-1/bagian-2`, `llaj/pasal-39/ayat-3`, `llaj/pasal-85/ayat-4` |
| T05 | tidak_didukung | tidak dihitung | `llaj/pasal-1/angka-16`, `llaj/pasal-113/ayat-1/bagian-1`, `llaj/pasal-124/ayat-1/bagian-2`, `llaj/penjelasan/pasal-53/ayat-3`, `llaj/pasal-116/ayat-2/bagian-1` |
| T06 | parafrase | HIT | `llaj/pasal-106/ayat-8`, `llaj/pasal-291/ayat-1`, `llaj/pasal-57/ayat-2`, `llaj/pasal-291/ayat-2`, `llaj/pasal-106/ayat-7` |
| T07 | bagian_lain | MISS | `llaj/pasal-1/angka-33`, `llaj/pasal-321`, `llaj/pasal-1/angka-32`, `llaj/pasal-324`, `llaj/pasal-128/ayat-2` |
| T08 | bagian_lain | HIT | `llaj/pasal-85/ayat-2`, `llaj/pasal-320`, `llaj/pasal-81/ayat-6`, `llaj/pasal-323`, `llaj/pasal-70/ayat-2` |
| T09 | langsung | MISS | `llaj/pasal-57/ayat-1`, `llaj/pasal-265/ayat-3`, `llaj/penjelasan/pasal-48/ayat-2/bagian-6`, `llaj/pasal-19/ayat-2/bagian-1`, `llaj/pasal-47/ayat-1` |
| T10 | tidak_didukung | tidak dihitung | `llaj/pasal-259/ayat-2`, `llaj/pasal-318`, `llaj/pasal-263/ayat-1`, `llaj/pasal-324`, `llaj/pasal-96/ayat-1` |

## Pembanding: dense saja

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
| **Hybrid dense + BM25 (dipakai)** | **5/6**: T06 naik ke peringkat 4; T09 tetap di luar top-20 |
| Hybrid dengan stemmer Inggris bawaan fastembed | 5/6, tetapi stemmer Inggris tidak cocok untuk kata Indonesia; fastembed tidak punya stemmer Indonesia |
| Hybrid dengan `avg_len=36` (rata-rata kata per chunk) | 5/6, tidak ada perubahan; dipakai nilai bawaan |
| Sparse BM25 saja | 4/6 (T08 ikut meleset) |

## Analisis

- **T09** ("Apa pengertian Kendaraan Bermotor menurut UU 22/2009?"): kalimat definisi
  `Kendaraan Bermotor adalah ...` kalah oleh pasal lain yang sering menyebut "Kendaraan Bermotor".
  Chunk benar ada di `llaj/pasal-1/angka-8` (hlm. 3) tetapi tidak masuk top-20.
- **T06** ("Penumpang motor ga pakai helm, yang kena denda siapa?"): `llaj/pasal-291/ayat-2` di peringkat 7.
  Top-5 diisi pasal kewajiban helm (106 ayat (8), 57 ayat (2)) dan 291 ayat (1).
- **T06** diselamatkan BM25: kata "penumpang", "helm", dan "denda" muncul bersama di Pasal 291 ayat (2).
- **T09** tidak tertolong BM25: "Kendaraan Bermotor" muncul di ratusan pasal sehingga bobot IDF-nya rendah,
  dan kata "pengertian" tidak ada di Pasal 1 angka 8. Perbaikan berikutnya (opsional, butuh keputusan pemilik):
  model embedding lain, atau `lookup_pasal`/router untuk pertanyaan definisi.
- Efek samping BM25: pasal penutup (318-324) kadang masuk top-5 untuk soal yang menyebut "UU 22/2009";
  tidak menggeser rujukan yang benar di soal mana pun.

## Fase 2: setelah data 2026 diverifikasi

Korpus 955 kutipan (925 UU 22/2009 + 19 Pasal II UU 1/2026 + 11 sanksi 2026), Qdrant Cloud hybrid.
**Recall@5: 5/7 (71%), target ≥ 6/7 belum tercapai.** Miss: T07, T09.

| Perubahan | Recall@5 | Peringkat bukti |
|---|---|---|
| Data 2026 masuk, sanksi2026 ikut dicari | 4/7 | T06 turun ke 6: `sanksi2026/pasal-291/ayat-1` merebut slot |
| **sanksi2026 tidak ikut dicari, dilampirkan setelah pasal induknya (dipakai)** | **5/7** | T06 ke 3; LLM selalu menerima ancaman 2026 bersama pasalnya |
| + prefix Pasal II dengan judul "tentang Penyesuaian Pidana" | 5/7 | T07 tetap di luar top-20 |
| + kata "KUHP" di prefix Pasal II (tidak dipakai: menyetel ke bunyi soal) | 5/7 | T07 ke 10 |

- **T07** ("Sejak KUHP baru, pelanggar lalu lintas masih bisa dikurung?"): Pasal II ayat (3) memakai
  "pidana kurungan dihapuskan" dan ayat (4) menyebut "Undang-Undang Nomor 22 Tahun 2009", bukan "lalu lintas"
  atau "KUHP". Dense MiniLM tidak menghubungkannya dan BM25 tanpa stemmer membedakan "dikurung"/"kurungan".
- **T09**: tetap seperti Fase 1.
- Pilihan berikutnya butuh keputusan pemilik: model embedding yang lebih besar, atau router/`lookup_pasal`.
