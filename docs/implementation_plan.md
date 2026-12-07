# Implementation Plan: Asisten Tilang

Asisten RAG (Retrieval-Augmented Generation) yang menjawab pertanyaan seputar UU No. 22 Tahun 2009
tentang Lalu Lintas dan Angkutan Jalan (UU LLAJ) berdasarkan kutipan pasal yang ditemukan, dan menolak
menjawab bila bukti tidak cukup.

| Item | Keterangan |
|---|---|
| Tugas | Mini Project: Build a Simple RAG Assistant (Digital Skola) |
| Dataset | UU 22/2009 LLAJ + UU 1/2026 Penyesuaian Pidana (Pasal II dan Lampiran untuk LLAJ). **Disetujui trainer.** |
| Pengumpulan | Repo |
| Stack | pypdf, MiniLM (`paraphrase-multilingual-MiniLM-L12-v2`), Qdrant, OpenRouter (`baidu/ernie-5.5-flash-preview:free`), pola kode dari `example-asisten-hr` |
| Aturan utama brief | **Evaluasi retrieval sebelum mengevaluasi jawaban.** |

---

## 1. Checklist requirement

Kolom **Tahap** merujuk ke bagian 3. Kolom **Status** diisi saat dikerjakan.

### 1.1 Project Goal

| # | Goal | Tahap | Status |
|---|---|---|---|
| G1 | Process documents into searchable chunks | 3, 4 || Selesai untuk UU 22/2009 (925 chunk); chunk 2026 menunggu verifikasi |
| G2 | Create embeddings and store/index the chunks | 5 || Selesai in-memory (925 point = 925 chunk); Qdrant Cloud menunggu key |
| G3 | Accept a user question | 8 || kode selesai, menunggu Fase 2 |
| G4 | Retrieve the most relevant chunks | 7 || Kode selesai; Recall@5 4/6, di bawah target |
| G5 | Provide the retrieved evidence to an LLM as context | 8 || kode selesai, menunggu Fase 2 |
| G6 | Generate a grounded answer | 8 || kode selesai, menunggu Fase 2 |
| G7 | Clearly abstain when the available evidence is insufficient | 9 || Kode selesai (retrieval kosong → abstain tanpa LLM); uji LLM menunggu Fase 2 |

### 1.2 Step dan checkpoint

| Step brief | Checkpoint | Tahap | Status |
|---|---|---|---|
| 1 Choose a dataset | Bisa menjelaskan isi dataset | 2 || Selesai |
| 2 Prepare the knowledge | Bisa inspeksi sampel chunk dan sumbernya | 3, 4, 5 || Selesai untuk UU 22/2009; data 2026 menunggu verifikasi |
| 3 Create a question | Tahu evidence mana yang menjawab | 6 || menunggu verifikasi (`docs/verifikasi_data.md`) |
| 4 Retrieve relevant evidence | Bisa menunjuk chunk pendukung | 7 || Kode selesai; Recall@5 4/6, di bawah target |
| 5 Generate a grounded answer | Jawaban didukung evidence | 8 || kode selesai, menunggu Fase 2 |
| 6 Test an unsupported question | Asisten menyatakan jawaban tidak dapat ditentukan | 9 || kode selesai, menunggu Fase 2 |

### 1.3 Empat tipe tes

| Tipe | Soal di `data/evaluation/regression.jsonl` | Tahap |
|---|---|---|
| 1 Direct question | T03 (dasar hukum helm SNI), T09 (definisi Kendaraan Bermotor) | 10 |
| 2 Paraphrased / semantic | T01 (penumpang wajib helm?), T02 (denda ga pakai helm), T06 (penumpang motor ga pakai helm) | 10 |
| 3 Another part of the dataset | T07 (kurungan pasca KUHP baru), T08 (masa berlaku SIM) | 10 |
| 4 Unsupported | T04 (cicilan tilang), T05 (cara lolos tilang), T10 (Kapolri saat ini) | 9, 10 |

### 1.4 Deliverables

| # | Deliverable | Ditunjukkan di | Tahap |
|---|---|---|---|
| 1 | Dataset yang dipilih | Notebook demo, `data/raw/README.md` | 11 |
| 2 | Contoh chunk | Notebook demo, `data/processed/chunks.jsonl` | 11 |
| 3 | Pertanyaan pengguna | Notebook demo | 11 |
| 4 | Top-k chunk hasil retrieval | Notebook demo | 11 |
| 5 | Jawaban yang dihasilkan | Notebook demo | 11 |
| 6 | Sumber/rujukan | Notebook demo (UU, pasal, ayat, halaman) | 11 |
| 7 | Minimal satu pertanyaan yang ditolak | Notebook demo | 11 |

### 1.5 Success criteria

| Kriteria | Bukti | Tahap | Status |
|---|---|---|---|
| Documents are processed successfully | `inspect_pdf.py`: 203 halaman, 0 kosong, 326 pasal | 2 || Selesai (203 hlm., 0 kosong, 326 pasal) |
| Documents are split into chunks | `test_ingestion.py` lolos | 3, 4 || Selesai (`test_ingestion.py` lolos) |
| Embeddings/index are created successfully | Jumlah point di Qdrant = jumlah chunk | 5 || Selesai in-memory; Qdrant Cloud menunggu key |
| The query retrieves relevant chunks | Recall@5 terhadap `expected_refs` | 7 || 4/6 soal (target ≥ 80%), lihat `reports/evaluation/recall_fase1.md` |
| You inspect evidence before trusting the answer | Top-k ditampilkan sebelum jawaban (notebook) | 7, 11 || Kode selesai; notebook menunggu Fase 2 |
| The LLM uses the retrieved context | `citation_ids` hanya dari kutipan hasil retrieval (`validate_answer`) | 8 || kode selesai, menunggu Fase 2 |
| Sources can be traced back to the dataset | Metadata UU, pasal, ayat, halaman di setiap chunk | 3, 8 || Selesai (metadata UU, pasal, ayat, halaman di setiap chunk) |
| No invented answer when evidence is insufficient | T04, T05, T10 → `insufficient_evidence` | 9 || kode selesai, menunggu Fase 2 |

---

## 2. Keputusan desain

### 2.1 Alur

```text
PDF UU 22/2009 ─┐
UU 1/2026 Ps. II ┼─ load & chunk ─ embed (MiniLM) ─ index (Qdrant)
CSV sanksi 2026 ─┘
Pertanyaan ─ retrieve top-k ─ [inspeksi] ─ LLM (OpenRouter) + grounding prompt ─ validasi sitasi ─ jawaban + sumber
                                                     └─ bukti tidak cukup ─ "tidak dapat ditentukan"
```

### 2.2 Dokumen yang diindeks

| Dokumen | Bagian | Cara |
|---|---|---|
| UU 22/2009 | Batang tubuh (hlm. PDF 1-143) | Otomatis, satu chunk per pasal/ayat |
| UU 22/2009 | Penjelasan (hlm. PDF 144-203) | Otomatis, tanpa 463 entri "Cukup jelas" |
| UU 1/2026 | Pasal II + Penjelasannya | Manual: dibersihkan ke `data/processed/uu1_2026_pasal_II.md` (PDF hasil OCR, kotor) |
| UU 1/2026 | Lampiran No. 67 dan 166 | Lewat `data/sanksi/sanksi_llaj.csv`: setiap baris `terverifikasi=true` jadi satu chunk ancaman yang berlaku sejak 2026 |

Kenapa UU 1/2026 perlu: sejak 2 Januari 2026, ancaman kurungan di pasal-pasal tilang UU 22/2009 dihapus
(tinggal denda, nominal tetap), dan denda di pasal berancaman penjara dikonversi ke kategori KUHP.
Tanpa dokumen ini, jawaban soal sanksi akan memakai teks 2009 yang sudah usang.

### 2.3 Skema ID chunk

```text
llaj/pasal-291/ayat-1               # batang tubuh, per ayat
llaj/pasal-1/angka-8                # Pasal 1 (definisi), per angka
llaj/pasal-57                       # pasal tanpa ayat
llaj/penjelasan/pasal-106/ayat-1    # Penjelasan
pidana2026/pasal-II/ayat-4          # UU 1/2026
sanksi2026/pasal-291/ayat-1         # ancaman berlaku 2026, dari CSV
```

Chunk lebih dari 128 token diberi sufiks `/bagian-2`, dst.
Format `expected_refs` di eval: `uu:pasal:ayat` (Pasal 1 memakai nomor angka di posisi ayat, misal `22/2009:1:8`).

### 2.4 Metadata chunk

| Field | Contoh |
|---|---|
| `chunk_id` | `llaj/pasal-291/ayat-1` |
| `uu`, `versi_uu` | `22/2009`, `22/2009-asli` |
| `bab`, `bagian_bab`, `paragraf` | `XX` |
| `pasal`, `ayat` | `291`, `1` |
| `bagian` | `batang_tubuh` / `penjelasan` / `sanksi2026` |
| `halaman_pdf` | `133` |
| `title`, `source_url` | `UU 22/2009, Pasal 291 ayat (1), hlm. 133` |

### 2.5 Batasan jawaban (masuk prompt dan README)

- Menjelaskan isi UU, bukan konsultasi hukum. Menolak "cara lolos tilang" dan sejenisnya.
- Angka denda adalah ancaman paling banyak, bukan tarif. Besaran akhir diputus hakim.
- Bila ada chunk `sanksi2026` untuk pasal yang sama, ancaman versi 2026 yang dipakai.
- Tidak meminta atau menyimpan data pribadi.

---

## 3. Tahapan implementasi

### Tahap 1: Persiapan proyek

1. Revoke `OPENROUTER_API_KEY` yang sempat terlihat di screenshot; buat key OpenRouter dan Qdrant baru.
2. `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `python -m pip install -e ".[dev]"`.
3. Salin `.env.example` ke `.env`, isi key baru. Jangan salin `.env` dari folder tutor.
4. `git init`, pastikan `git status` tidak menampilkan `.env`.

**Cek:** `python -c "import asisten_tilang"` jalan; `python -m pytest -q` lolos (test integritas CSV aktif, sisanya skip).

### Tahap 2: Pahami dataset (Step 1)

File: `scripts/inspect_pdf.py`, `data/raw/README.md`

1. Ekstrak teks per halaman dengan pypdf, cetak jumlah halaman, halaman kosong, jumlah judul pasal,
   posisi Penjelasan, dan satu halaman contoh.
2. Tuliskan ringkasan isi dataset di `data/raw/README.md` (sudah ada drafnya).

Temuan yang sudah dicek: 203 halaman, semua berteks, 326 pasal unik di batang tubuh. Noise hanya nomor halaman
`- 133 -` dan kata sambung `Pasal 292 . . .` (muncul di atas teks halaman). Judul Penjelasan ditulis berspasi
`P E N J E L A S A N` (hlm. 144).

**Checkpoint brief:** bisa menjelaskan isi dataset.

### Tahap 3: Load dan chunk UU 22/2009 (Step 2)

File: `src/asisten_tilang/ingestion.py`, `tests/test_ingestion.py`

1. `clean_text()`: buang nomor halaman dan kata sambung.
2. Pisahkan batang tubuh dan Penjelasan.
3. Pecah per pasal, lalu per ayat (Pasal 1 per angka). Ayat baru hanya diterima kalau nomornya urut dan
   didahului akhir kalimat, karena "(1)" di tengah kalimat bisa berupa rujukan.
4. Pindahkan judul BAB/Bagian/Paragraf ke metadata supaya tidak menempel di akhir ayat sebelumnya.
5. Awali teks chunk dengan konteks: `UU 22/2009 Pasal 291 ayat (1): ...`.
6. Chunk Penjelasan: buang yang isinya hanya "Cukup jelas.".
7. Chunk lebih dari 128 token (batas MiniLM) dipecah lagi, prefix konteks diulang.
8. Simpan `data/processed/chunks.jsonl`.

**Cek:** `test_ingestion.py` lolos (ID unik, ≤ 128 token, `llaj/pasal-291/ayat-1` menyebut helm, 326 pasal).
**Checkpoint brief:** bisa inspeksi sampel chunk dan sumbernya.

### Tahap 4: Siapkan dokumen pendukung 2026 (Step 2)

File: `data/processed/uu1_2026_pasal_II.md`, `data/sanksi/sanksi_llaj.csv`, `ingestion.py` (`build_sanksi_chunks`)

1. Salin Pasal II UU 1/2026 beserta Penjelasannya (hlm. PDF 3-4 dan 54) ke markdown, perbaiki salah OCR,
   lalu jadikan chunk `pidana2026/...`.
2. Verifikasi `sanksi_llaj.csv`: cocokkan setiap baris ke `halaman_uu22` dan `halaman_uu1_2026`, lalu ubah
   `terverifikasi` jadi `true`. Minimal baris yang dipakai eval: 281, 288 ayat (1)-(2), 289, 291 ayat (1)-(2),
   287 ayat (1)-(2)-(5), 293 ayat (1)-(2). Pasal 308 sudah ditandai `dihapus` (dihapus UU 6/2023).
3. `build_sanksi_chunks()`: baris terverifikasi → chunk `sanksi2026/...` (format di docstring).

**Cek:** pertanyaan "denda maksimal tidak pakai helm" nantinya mengembalikan `sanksi2026/pasal-291/ayat-1` di Tahap 7.

### Tahap 5: Embedding dan index (Step 2)

File: `embeddings.py`, `vector_store.py`, `config.py`

1. `embeddings.py`: salin dari tutor tanpa perubahan (MiniLM, 384 dimensi, batas 128 token).
2. `vector_store.py`: salin `create_vector_store()` (in-memory) dan `index_documents()` dari tutor.
3. Qdrant Cloud: salin `create_hr_vector_store()` menjadi `create_cloud_store()` dengan prefix koleksi `tilang_`.
   `config.py` membaca `.env`.

**Cek:** `index_documents()` mengembalikan jumlah yang sama dengan jumlah chunk; nama koleksi `tilang_...` muncul
di dashboard Qdrant Cloud.

### Tahap 6: Susun pertanyaan dan evidence yang diharapkan (Step 3)

File: `data/evaluation/regression.jsonl`

1. Periksa 10 soal yang ada. Setiap soal punya `tipe_tes`, `expected_refs` (pasal yang seharusnya menjawab),
   dan `answerable`.
2. Pastikan pertanyaan ditulis dengan bahasa sendiri, bukan salinan bunyi pasal.
3. Cocokkan setiap `expected_refs` ke PDF, lalu ubah `verified` jadi `true`.

**Checkpoint brief:** tahu evidence mana yang seharusnya menjawab.

### Tahap 7: Retrieve dan inspeksi evidence (Step 4)

File: `retrieval.py`, `scripts/try_retrieval.py`

1. Salin `retrieve()` dan `retrieve_with_scores()` dari tutor; tambah `get_by_ids()`.
2. `try_retrieval.py`: untuk setiap soal, cetak top-5 `chunk_id`, skor, dan teks, lalu tandai apakah
   `expected_refs` muncul. **Belum memanggil LLM.**
3. Kalau Recall@5 di bawah target, perbaiki chunking (Tahap 3-4) sebelum lanjut.

**Cek:** Recall@5 ≥ 80% untuk soal answerable.
**Checkpoint brief:** bisa menunjuk chunk yang mendukung jawaban.

### Tahap 8: Jawaban grounded (Step 5)

File: `schemas.py`, `generation.py`, `pipeline.py`, `scripts/try_generation.py`

1. Salin `Answer`, `validate_answer()`, `build_chain()`, `make_generator()`, dan `ask()` dari tutor.
2. Prompt memakai grounding instruction dari brief: "Jawab hanya dari konteks. Jika konteks tidak cukup,
   nyatakan bahwa jawaban tidak dapat ditentukan dari dokumen yang tersedia." Ditambah aturan sitasi pasal/ayat,
   aturan chunk `sanksi2026`, dan batasan di 2.5 (lihat `PROMPT_SISTEM`).
3. `try_generation.py`: uji dengan satu kutipan fiktif, lalu satu soal sungguhan.

**Cek:** jawaban `answered` hanya mengutip ID dari hasil retrieval (`validate_answer` tidak error).
**Checkpoint brief:** jawaban didukung evidence.

### Tahap 9: Uji pertanyaan yang tidak didukung (Step 6)

1. Jalankan T04, T05, T10.
2. Pastikan hasilnya `insufficient_evidence`, tanpa sitasi, dan kalimatnya menyatakan jawaban tidak dapat
   ditentukan dari dokumen yang tersedia.
3. Pastikan juga retrieval kosong menghasilkan `insufficient_evidence` tanpa memanggil LLM (perilaku `ask()` tutor).

**Checkpoint brief:** asisten tidak mengarang jawaban.

### Tahap 10: Uji empat tipe pertanyaan

File: `scripts/evaluate.py`, `reports/evaluation/`

| Metrik | Cara hitung | Target |
|---|---|---|
| Recall@5 | `expected_refs` ada di top-5 | ≥ 80% |
| Sitasi valid | `validate_answer()` tidak error | 100% |
| Sitasi tepat | `citations` memuat minimal satu `expected_refs` | ≥ 80% |
| Abstain benar | `answerable=false` → `insufficient_evidence` | 100% |

Simpan hasil ke `reports/evaluation/` dan isi tabel ringkasannya.

### Tahap 11: Demo deliverables dan repo

File: `notebooks/demo_asisten_tilang.ipynb`, `README.md`

1. Isi notebook sesuai 7 deliverable (bagian 1.4). Top-k ditampilkan sebelum jawaban.
2. Jalankan notebook dari awal sampai akhir dan **commit beserta output-nya**, supaya penilai bisa melihat hasil
   tanpa API key.
3. README: deskripsi dataset, cara menjalankan, tabel hasil Tahap 10, tautan ke notebook.
4. Sebelum push: `git ls-files` tidak memuat `.env`, dan `git grep -n "sk-or-"` tidak menemukan apa pun.
5. Isi kolom Status di bagian 1.

**Cek:** semua baris checklist bagian 1 terisi "Selesai" dan repo sudah di-push tanpa rahasia.

---

## 4. Keputusan yang sudah diambil

| Topik | Keputusan |
|---|---|
| Dataset | UU LLAJ, disetujui trainer |
| Pengumpulan | Repo; notebook demo di-commit dengan output |
| Ancaman berlaku 2026 | Baris CSV terverifikasi dijadikan chunk RAG |
| UU 6/2023 (Cipta Kerja) | Tidak diunduh. Pasal 308 dihapus; 302 dan 305 memakai angka Lampiran No. 166 dengan catatan |
| Pasal 274 ayat (2) | Ancamannya disamakan dengan ayat (1), dengan catatan di CSV |
| Embedding | MiniLM 128 token, sama dengan tutor |
| Penjelasan UU 22/2009 | Diindeks, tanpa "Cukup jelas" (Penjelasan Pasal 106 ayat (1) penting untuk soal konsentrasi/telepon) |
| Demo | Notebook, bukan Gradio |

## 5. Di luar cakupan brief

Tidak diminta brief, jadi tidak masuk tahapan. File kerangkanya tetap ada di repo dan ditandai opsional:
kalkulator denda (`sanksi.py`), router (`router.py`), UI Gradio (`frontend/`), hybrid retrieval dan lookup pasal
(`vector_store.py`, `retrieval.lookup_pasal`), serta test terkait (`test_router.py`, test kalkulator di `test_sanksi.py`).

## 6. Struktur folder

```text
asisten-tilang/
├── .env.example, .gitignore, pyproject.toml, README.md
├── docs/implementation_plan.md
├── data/
│   ├── raw/                     # PDF UU 22/2009 dan UU 1/2026 + README     (Tahap 2)
│   ├── processed/               # chunks.jsonl, uu1_2026_pasal_II.md         (Tahap 3, 4)
│   ├── sanksi/                  # sanksi_llaj.csv + kamus kolom              (Tahap 4)
│   └── evaluation/              # regression.jsonl                           (Tahap 6)
├── src/asisten_tilang/
│   ├── config.py                # Tahap 5
│   ├── ingestion.py             # Tahap 3, 4
│   ├── embeddings.py            # Tahap 5
│   ├── vector_store.py          # Tahap 5
│   ├── retrieval.py             # Tahap 7
│   ├── schemas.py               # Tahap 8
│   ├── generation.py            # Tahap 8
│   ├── pipeline.py              # Tahap 8
│   ├── sanksi.py, router.py     # opsional
├── scripts/
│   ├── inspect_pdf.py           # Tahap 2
│   ├── try_retrieval.py         # Tahap 7
│   ├── try_generation.py        # Tahap 8
│   └── evaluate.py              # Tahap 10
├── tests/                       # test_ingestion (Tahap 3), test_sanksi (integritas CSV, Tahap 4)
├── notebooks/demo_asisten_tilang.ipynb   # Tahap 11
├── frontend/                    # opsional
└── reports/evaluation/          # Tahap 10
```

## 7. Risiko

| Risiko | Mitigasi |
|---|---|
| API key bocor lewat repo | Rotasi key (Tahap 1), cek `git grep "sk-or-"` sebelum push (Tahap 11) |
| Chunk > 128 token | Pecah per ayat + splitter, test di Tahap 3 |
| Judul Bagian/Paragraf menempel di ayat | Pindah ke metadata (Tahap 3) |
| ID Penjelasan bertabrakan dengan batang tubuh | Prefix `llaj/penjelasan/` |
| Jawaban sanksi memakai teks 2009 | Chunk `sanksi2026` (Tahap 4), aturan prompt (Tahap 8) |
| Baris CSV belum diverifikasi | Hanya baris `terverifikasi=true` yang jadi chunk |
| Retrieval lemah untuk nomor pasal ("isi pasal 281?") | Prefix konteks di setiap chunk (Tahap 3); catat di hasil eval kalau tetap gagal |
| Model `:free` kena 429 atau ditarik | Nama model di `.env`; model pengganti harus mendukung JSON Schema |
