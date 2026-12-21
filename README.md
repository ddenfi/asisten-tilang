# Asisten Tilang

Asisten tanya jawab tentang UU No. 22 Tahun 2009 tentang Lalu Lintas dan Angkutan Jalan (UU LLAJ). Jawabannya
disusun dari kutipan pasal yang ditemukan (RAG) dan menyebut pasal serta ayatnya. Kalau kutipannya tidak cukup,
asisten menjawab bahwa jawaban tidak dapat ditentukan dari dokumen yang tersedia. Ancaman pidana yang berlaku
sejak 2 Januari 2026 diambil dari UU 1/2026 tentang Penyesuaian Pidana.

Dibuat untuk Mini Project Digital Skola: Build a Simple RAG Assistant.

> Asisten ini menjelaskan isi undang-undang dan tidak memberi konsultasi hukum. Angka denda adalah ancaman
> maksimal; besaran akhirnya diputus hakim.

Pertanyaan dicari dengan retrieval hybrid (MiniLM dan BM25 di Qdrant), lalu lima kutipan teratas dikirim ke LLM
lewat OpenRouter (`nvidia/nemotron-3.5-super-vl:free`) bersama ancaman 2026 untuk pasal yang sama. LLM menjawab
dalam JSON terstruktur, dan setiap ID sitasinya harus berasal dari kutipan hasil pencarian.

## Jalankan dari Docker Hub

Tanpa clone repo, cukup Docker (`linux/amd64`; di Mac M-series tambahkan `--platform linux/amd64`). Index Qdrant
sudah ada di dalam image: [ddenfi/asisten-tilang](https://hub.docker.com/r/ddenfi/asisten-tilang).

```bash
docker run --rm -p 7860:7860 -e OPENROUTER_API_KEY=sk-or-... ddenfi/asisten-tilang   # UI di http://localhost:7860
docker run --rm -e OPENROUTER_API_KEY=sk-or-... ddenfi/asisten-tilang ask "Apakah penumpang motor wajib helm?"
docker run --rm ddenfi/asisten-tilang eval                                           # Recall@5, tanpa key
```

Tanpa `OPENROUTER_API_KEY`, container tetap jalan dan hanya menampilkan kutipan pasal. Kalau memakai
`--env-file .env` dari repo ini, tambahkan `-e QDRANT_HOST=` agar memakai index di dalam image. Demo dan bukti
`docker pull` ada di [docs/demo_mp4.md](docs/demo_mp4.md).

## Menjalankan dari source

1. Python 3.11-3.13. Dari folder `asisten-tilang`:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -e ".[dev]"
   ```
2. Salin `.env.example` menjadi `.env`, lalu isi `OPENROUTER_API_KEY`, `QDRANT_HOST`, `QDRANT_API_KEY`, dan
   `RUN_LIVE=true`. Tanpa `RUN_LIVE=true`, skrip tidak memanggil layanan live.
3. Cek retrieval tanpa LLM: `python scripts/try_retrieval.py` (`--dense` untuk pembanding dense saja).
4. Uji satu jawaban LLM: `python scripts/try_generation.py`.
5. Evaluasi: `python scripts/evaluate.py` untuk Recall@5 offline, atau `python scripts/evaluate.py --live`.
6. Demo 7 deliverable: [notebooks/demo_asisten_tilang.ipynb](notebooks/demo_asisten_tilang.ipynb). Notebook ini
   sudah berisi output, jadi bisa dibaca tanpa API key.
7. UI web lokal (opsional): `python -m frontend.tilang`, lalu buka http://127.0.0.1:7860. Setiap pertanyaan
   memakai satu panggilan LLM, dengan batas `MAX_LLM_CALLS` per proses. Model gratis OpenRouter dibatasi
   50 permintaan per hari.

## Hasil

Recall@5 5/7, sitasi valid 10/10, sitasi tepat 5/7, abstain benar 3/3. T07 dan T09 gagal di retrieval, dan untuk
keduanya asisten menyatakan jawaban tidak dapat ditentukan. Rinciannya ada di
[docs/hasil_evaluasi.md](docs/hasil_evaluasi.md).

## Dokumentasi

| File | Isi |
|---|---|
| [docs/dataset.md](docs/dataset.md) | Isi dataset, file PDF sumber, hasil inspeksi, catatan ingestion |
| [docs/data_sanksi.md](docs/data_sanksi.md) | Kolom `data/sanksi/sanksi_llaj.csv` dan baris yang punya catatan khusus |
| [docs/verifikasi_data.md](docs/verifikasi_data.md) | Pencocokan data 2026 dan `expected_refs` dengan halaman PDF |
| [docs/hasil_evaluasi.md](docs/hasil_evaluasi.md) | Hasil evaluasi per soal, log putaran evaluasi, status tiap tahap |
| [docs/recall_retrieval.md](docs/recall_retrieval.md) | Recall@5 per soal, yang sudah dicoba, analisis soal yang meleset |
| [docs/implementation_plan.md](docs/implementation_plan.md) | Checklist brief, keputusan desain, tahapan implementasi |
| [docs/demo_mp4.md](docs/demo_mp4.md) | MP4: 7 deliverable Docker Hub, output dari dalam container |
| [docs/implementation_plan_mp4.md](docs/implementation_plan_mp4.md) | MP4: keputusan dan tahapan containerisasi |
