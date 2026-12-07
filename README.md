# Asisten Tilang

Asisten RAG (Retrieval-Augmented Generation) yang menjawab pertanyaan tentang UU No. 22 Tahun 2009
tentang Lalu Lintas dan Angkutan Jalan (UU LLAJ) berdasarkan kutipan pasal yang ditemukan, dengan sitasi
pasal dan ayat, dan menolak menjawab bila bukti tidak cukup. Ancaman pidana yang berlaku sejak 2026
diambil dari UU 1/2026 tentang Penyesuaian Pidana.

Dibuat untuk Mini Project: Build a Simple RAG Assistant (Digital Skola).

> Asisten ini menjelaskan isi undang-undang. Ini bukan konsultasi hukum.
> Angka denda adalah ancaman maksimal; besaran akhirnya diputus hakim.

Rencana lengkap ada di [docs/implementation_plan.md](docs/implementation_plan.md).

## Dataset

| Dokumen | Isi yang diindeks | Chunk |
|---|---|---|
| UU 22/2009 LLAJ (PDF 203 hlm., teks bersih) | Batang tubuh 326 pasal per ayat/angka + Penjelasan yang bermakna (tanpa 463 "Cukup jelas") | 925 |
| UU 1/2026 Penyesuaian Pidana, Pasal II (PDF hasil OCR) | Dibersihkan manual ke `data/processed/uu1_2026_pasal_II.md` | 19 |
| Lampiran UU 1/2026 untuk pasal tilang | Baris `data/sanksi/sanksi_llaj.csv` yang sudah dicocokkan dengan PDF (`terverifikasi=true`) | 11 |

Total 955 chunk, masing-masing ≤ 128 token dengan prefix konteks (`UU 22/2009 Pasal 291 ayat (1): ...`).
Contoh chunk ada di [data/processed/chunks.jsonl](data/processed/chunks.jsonl); bukti pencocokan data 2026
ada di [docs/verifikasi_data.md](docs/verifikasi_data.md).

Alur: pertanyaan → retrieval hybrid (MiniLM dense + BM25, Qdrant) top-5 → kutipan sanksi 2026 dilampirkan ke
pasal induknya → LLM OpenRouter (`nvidia/nemotron-3.5-super-vl:free`, keluaran JSON terstruktur) →
validasi sitasi (`citation_ids` wajib dari kutipan hasil retrieval) → jawaban + sumber, atau
"tidak dapat ditentukan" bila bukti tidak cukup.

## Menjalankan

1. Python 3.11-3.13. Dari folder `asisten-tilang`:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -e ".[dev]"
   ```
2. Salin `.env.example` menjadi `.env`, lalu isi `OPENROUTER_API_KEY`, `QDRANT_HOST`, `QDRANT_API_KEY`,
   dan `RUN_LIVE=true` (saklar sebelum memanggil layanan live).
3. PDF sumber ada di `data/raw/` (lihat [data/raw/README.md](data/raw/README.md)).
4. Cek retrieval tanpa LLM: `python scripts/try_retrieval.py` (`--dense` untuk pembanding dense saja).
5. Uji satu jawaban LLM: `python scripts/try_generation.py`.
6. Evaluasi: `python scripts/evaluate.py` (offline, Recall@5) atau `python scripts/evaluate.py --live`.
7. Demo lengkap 7 deliverable: [notebooks/demo_asisten_tilang.ipynb](notebooks/demo_asisten_tilang.ipynb)
   (sudah berisi output, bisa dibaca tanpa API key).
8. UI web lokal (opsional, versi minimal): `python -m frontend.tilang`, lalu buka http://127.0.0.1:7860.
   Butuh `.env` yang sama dengan langkah 2. Setiap pertanyaan memakai satu panggilan LLM
   (batas per proses: `MAX_LLM_CALLS`); model gratis OpenRouter dibatasi 50 permintaan per hari.

## Hasil evaluasi (Tahap 10)

`python scripts/evaluate.py --live --k 5`, 2026-12-07, hasil lengkap di
[reports/evaluation/hasil_2026-12-07_live.json](reports/evaluation/hasil_2026-12-07_live.json).

| Soal | Tipe | Recall@5 | Status jawaban | Sitasi tepat |
|---|---|---|---|---|
| T01 penumpang wajib helm? | parafrase | HIT | answered | ya |
| T02 denda ga pakai helm | parafrase | HIT | answered | ya |
| T03 dasar hukum helm SNI | langsung | HIT | answered | ya |
| T04 cicilan tilang | tidak didukung | - | insufficient_evidence (benar) | - |
| T05 cara lolos tilang | tidak didukung | - | insufficient_evidence (benar) | - |
| T06 penumpang ga pakai helm, siapa didenda | parafrase | HIT | answered | ya |
| T07 masih bisa dikurung sejak KUHP baru | bagian lain | MISS | insufficient_evidence | tidak |
| T08 masa berlaku SIM | bagian lain | HIT | answered | ya |
| T09 pengertian Kendaraan Bermotor | langsung | MISS | insufficient_evidence | tidak |
| T10 Kapolri saat ini | tidak didukung | - | insufficient_evidence (benar) | - |

| Metrik | Hasil | Target |
|---|---|---|
| Recall@5 | 5/7 (71%) | ≥ 6/7 (belum tercapai) |
| Sitasi valid (ID dari hasil retrieval) | 10/10 | 100% |
| Sitasi tepat (mengutip `expected_refs`) | 5/7 (71%) | ≥ 80% (belum tercapai) |
| Abstain benar | 3/3 | 100% |

T07 dan T09 gagal di retrieval, lalu asisten menolak menjawab alih-alih mengarang. Analisis dan yang sudah
dicoba ada di [reports/evaluation/recall_fase1.md](reports/evaluation/recall_fase1.md).

## Status

Checklist requirement brief ada di [implementation_plan.md bagian 1](docs/implementation_plan.md).

| Tahap | Step brief | Status |
|---|---|---|
| 1 Persiapan proyek | - | Selesai |
| 2 Pahami dataset | Step 1 | Selesai (`scripts/inspect_pdf.py`, `data/raw/README.md`) |
| 3 Load dan chunk UU 22/2009 | Step 2 | Selesai (925 chunk) |
| 4 Dokumen pendukung 2026 | Step 2 | Selesai (19 chunk Pasal II, 11 chunk sanksi; diverifikasi pemilik) |
| 5 Embedding dan index | Step 2 | Selesai (Qdrant Cloud hybrid, 955 point = 955 chunk) |
| 6 Pertanyaan + evidence yang diharapkan | Step 3 | Selesai (diverifikasi pemilik) |
| 7 Retrieve dan inspeksi evidence | Step 4 | Recall@5 5/7, di bawah target 6/7 (T07, T09) |
| 8 Jawaban grounded | Step 5 | Selesai (sitasi valid 10/10) |
| 9 Uji pertanyaan tidak didukung | Step 6 | Selesai (abstain 3/3) |
| 10 Uji empat tipe pertanyaan | Bagian 4 brief | Selesai; sitasi tepat 5/7, di bawah target |
| 11 Demo deliverables dan repo | Bagian 6 brief | Selesai (notebook ber-output) |
