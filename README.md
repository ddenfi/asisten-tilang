# Asisten Tilang

Asisten RAG (Retrieval-Augmented Generation) yang menjawab pertanyaan tentang UU No. 22 Tahun 2009
tentang Lalu Lintas dan Angkutan Jalan (UU LLAJ) berdasarkan kutipan pasal yang ditemukan, dengan sitasi
pasal dan ayat, dan menolak menjawab bila bukti tidak cukup. Ancaman pidana yang berlaku sejak 2026
diambil dari UU 1/2026 tentang Penyesuaian Pidana.

Dibuat untuk Mini Project: Build a Simple RAG Assistant (Digital Skola).

> Asisten ini menjelaskan isi undang-undang. Ini bukan konsultasi hukum.
> Angka denda adalah ancaman maksimal; besaran akhirnya diputus hakim.

Rencana lengkap ada di [docs/implementation_plan.md](docs/implementation_plan.md).

## Menjalankan

1. Python 3.11 atau 3.12. Dari folder `asisten-tilang`:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -e ".[dev]"
   ```
2. Salin `.env.example` menjadi `.env`, lalu isi `OPENROUTER_API_KEY`, `QDRANT_HOST`,
   dan `QDRANT_API_KEY`.
3. PDF sumber ada di `data/raw/` (lihat [data/raw/README.md](data/raw/README.md)).
4. Cek retrieval tanpa LLM: `python scripts/try_retrieval.py`
5. Evaluasi: `python scripts/evaluate.py` (tambah `--live` untuk menguji jawaban LLM).
6. Demo lengkap 7 deliverable: buka [notebooks/demo_asisten_tilang.ipynb](notebooks/demo_asisten_tilang.ipynb).

## Status

Checklist requirement brief ada di [implementation_plan.md bagian 1](docs/implementation_plan.md).
Demo 7 deliverable: [notebooks/demo_asisten_tilang.ipynb](notebooks/demo_asisten_tilang.ipynb).

| Tahap | Step brief | Status |
|---|---|---|
| 1 Persiapan proyek | - | Selesai (key baru OpenRouter/Qdrant: menunggu pemilik) |
| 2 Pahami dataset | Step 1 | Selesai (`scripts/inspect_pdf.py`, `data/raw/README.md`) |
| 3 Load dan chunk UU 22/2009 | Step 2 | Selesai (925 chunk) |
| 4 Dokumen pendukung 2026 | Step 2 | Kode selesai; menunggu verifikasi (`docs/verifikasi_data.md`) |
| 5 Embedding dan index | Step 2 | Selesai in-memory; Qdrant Cloud menunggu key |
| 6 Pertanyaan + evidence yang diharapkan | Step 3 | menunggu verifikasi |
| 7 Retrieve dan inspeksi evidence | Step 4 | Recall@5 5/6 dengan hybrid dense + BM25 (`reports/evaluation/recall_fase1.md`) |
| 8 Jawaban grounded | Step 5 | kode selesai, menunggu Fase 2 |
| 9 Uji pertanyaan tidak didukung | Step 6 | kode selesai, menunggu Fase 2 |
| 10 Uji empat tipe pertanyaan | Bagian 4 brief | Offline jalan; live menunggu Fase 2 |
| 11 Demo deliverables dan repo | Bagian 6 brief | Notebook terisi tanpa output; menunggu Fase 2 |
