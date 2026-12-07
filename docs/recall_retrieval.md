# Recall@5 retrieval

Retrieval dievaluasi sendiri, tanpa LLM, sebelum jawaban dievaluasi. Perintahnya
`python scripts/try_retrieval.py` (Qdrant in-memory, k=5); tambah `--dense` untuk pembanding dense saja.
Soal ada di `data/evaluation/regression.jsonl`. Sebuah soal dihitung HIT bila minimal satu `expected_refs`
muncul di top-5. Kutipan Penjelasan tidak dihitung.

## Hasil akhir

Korpus 955 kutipan (925 UU 22/2009, 19 Pasal II UU 1/2026, 11 ancaman 2026), retrieval hybrid: dense MiniLM
ditambah BM25 (`Qdrant/bm25` tanpa stemmer), digabung Qdrant dengan RRF. Recall@5 5/7 (71%), target ≥ 6/7
belum tercapai. Yang meleset T07 dan T09.

Skor yang dicetak untuk mode hybrid adalah skor fusi RRF yang dihitung dari peringkat, jadi tidak bisa
dibandingkan dengan skor cosine dense.

Chunk `sanksi2026` tidak ikut dicari. Setiap chunk itu dilampirkan tepat setelah pasal UU 22/2009 induknya
kalau pasal tersebut terambil, sehingga top-5 bisa berisi lebih dari lima kutipan.

## Yang sudah dicoba

Sebelum data 2026 masuk (korpus 925, T07 tidak dihitung):

| Perubahan | Recall@5 | Catatan |
|---|---|---|
| Prefix konteks `UU 22/2009 Pasal N ayat (n): ` | 4/6 | dasar |
| Pecahan seimbang, tidak ada pecahan ekor < 20 token | 4/6 | T09 tidak lagi kalah oleh `llaj/pasal-219/ayat-1/bagian-2` ("Jalan; dan h. komponen pendukung Kendaraan Bermotor."). Dipertahankan, ada test-nya |
| Judul BAB di prefix (`(Ketentuan Pidana)`) | 4/6 | T06 turun dari peringkat 7 ke 9 |
| "pengertian/definisi/yang dimaksud dengan <istilah>" di prefix Pasal 1 | 4/6 | skor T09 naik dari 0.679 ke 0.725, ambang top-5 0.781 |
| Hybrid dense + BM25 (dipakai) | 5/6 | T06 naik ke peringkat 4; T09 tetap di luar top-20 |
| Hybrid dengan stemmer Inggris bawaan fastembed | 5/6 | stemmer Inggris tidak cocok untuk kata Indonesia, dan fastembed tidak punya stemmer Indonesia |
| Hybrid dengan `avg_len=36` (rata-rata kata per chunk) | 5/6 | tidak berubah, jadi dipakai nilai bawaan |
| BM25 saja | 4/6 | T08 ikut meleset |

Setelah data 2026 diverifikasi dan masuk (korpus 955):

| Perubahan | Recall@5 | Catatan |
|---|---|---|
| `sanksi2026` ikut dicari | 4/7 | `sanksi2026/pasal-291/ayat-1` merebut slot dan T06 turun ke peringkat 6 |
| `sanksi2026` dilampirkan ke pasal induknya (dipakai) | 5/7 | T06 di peringkat 3, dan LLM selalu menerima ancaman 2026 bersama pasalnya |
| Judul "tentang Penyesuaian Pidana" di prefix Pasal II | 5/7 | T07 tetap di luar top-20 |
| Kata "KUHP" di prefix Pasal II | 5/7 | T07 naik ke peringkat 10. Tidak dipakai karena sama saja dengan menyesuaikan prefix ke bunyi soal |

## Soal yang meleset

- T07 ("Sejak KUHP baru, pelanggar lalu lintas masih bisa dikurung?"). Pasal II ayat (3) berbunyi "pidana
  kurungan dihapuskan", dan ayat (4) menyebut "Undang-Undang Nomor 22 Tahun 2009"; kata "lalu lintas" dan "KUHP"
  tidak muncul. MiniLM tidak menghubungkan keduanya, dan BM25 tanpa stemmer menganggap "dikurung" dan
  "kurungan" kata yang berbeda.
- T09 ("Apa pengertian Kendaraan Bermotor menurut UU 22/2009?"). Definisinya ada di `llaj/pasal-1/angka-8`
  (hlm. 3), tetapi tidak masuk top-20 di dense, BM25, maupun hybrid. "Kendaraan Bermotor" muncul di ratusan pasal
  sehingga bobot IDF-nya rendah, dan kata "pengertian" tidak ada di Pasal 1 angka 8.
- T06 sempat meleset di dense (peringkat 7) karena top-5 terisi pasal kewajiban helm (106 ayat (8), 57 ayat (2))
  dan 291 ayat (1). BM25 menolongnya karena "penumpang", "helm", dan "denda" muncul bersama di Pasal 291 ayat (2).

BM25 kadang memasukkan pasal penutup (318-324) ke top-5 untuk soal yang menyebut "UU 22/2009". Sejauh ini hal
itu tidak menggeser rujukan yang benar di soal mana pun.

Langkah berikutnya perlu diputuskan pemilik: model embedding yang lebih besar, atau router/`lookup_pasal` untuk
pertanyaan definisi.

## Top-5 per soal sebelum data 2026 masuk

Hybrid:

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

Dense saja:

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
