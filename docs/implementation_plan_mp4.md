# Implementation Plan: Mini Project 4, Asisten Tilang di Docker Hub

Lanjutan Mini Project 3. Asisten RAG (Retrieval-Augmented Generation) UU 22/2009 LLAJ yang sudah jadi
dibungkus sebagai Docker image, di-push ke repo publik Docker Hub, lalu dibuktikan bisa jalan setelah
`docker pull` dari nol tanpa source code.

| Item | Keterangan |
|---|---|
| Tugas | Mini Project: Build & Deploy an AI Case Study to Docker Hub (Digital Skola), file brief `Mini Project 4 Azure-Based AI Infrastructure.docx` |
| Case study | Option A, RAG Assistant. Reuse penuh `asisten-tilang` dari Mini Project 3 |
| Dataset | Sama dengan MP3: UU 22/2009 LLAJ + UU 1/2026 Pasal II (hanya baris terverifikasi) |
| Pengumpulan | Link repo publik Docker Hub + bukti `docker pull` dari nol + `docs/demo_mp4.md` di repo |
| Stack tambahan | Docker Desktop (WSL2 backend), Docker Hub, `docker buildx` (opsional, multi-arch) |
| Nama image | `ddenfi/asisten-tilang`, tag `0.1.0` dan `latest` |
| Aturan utama brief | Evaluasi hasil antara (top-k chunk) sebelum mengevaluasi output akhir. Image harus jalan di mana saja |

---

## 0. Keputusan

Dikonfirmasi pemilik pada 21 Des 2026: K1 OpenRouter, K2 index lokal di image, K3 amd64 saja,
K4 repo yang sama, image `ddenfi/asisten-tilang`. Alternatif tetap dicatat sebagai cadangan.

Revisi 21 Des 2026 (brainstorming, versi paling kecil yang tetap memenuhi brief): K2 ditambah saklar
`QDRANT_HOST` (terisi = Qdrant Cloud untuk run dari clone, kosong = index lokal di image). Opsi
`docker-compose.yml` + service Qdrant dipertimbangkan lalu ditolak: brief menuntut "anyone can pull and run
it **without your source code**", sedangkan compose file adalah bagian repo. Brief juga tidak mewajibkan
Azure di langkah atau kriteria mana pun (hanya judul dan kolom "Reuse From").

| # | Topik | Keputusan | Alternatif | Tahap terdampak |
|---|---|---|---|---|
| K1 | Provider LLM | **Dipilih**: tetap OpenRouter (`nvidia/nemotron-3.5-super-vl:free`) | (b) Azure OpenAI untuk LLM saja, (c) full Azure: Azure AI Search + Azure OpenAI embedding | Tahap 2 |
| K2 | Vector store di dalam container | **Dipilih**: index Qdrant lokal dibangun saat `docker build` dan ikut di image; `QDRANT_HOST` terisi = Qdrant Cloud | (b) Qdrant Cloud seperti MP3, (c) index in-memory dibangun ulang tiap container start, (d) compose dengan service Qdrant (ditolak, lihat revisi) | Tahap 3, 5 |
| K3 | Arsitektur image | **Dipilih**: `linux/amd64` saja | `linux/amd64` + `linux/arm64` lewat `buildx` (agar jalan native di Mac M-series) | Tahap 8 |
| K4 | Repo | **Dipilih**: repo `asisten-tilang` yang sama, branch baru `fase-2` | Repo terpisah | Tahap 1 |

### K1: kenapa tetap OpenRouter

- **Kenapa**: semua success criteria brief soal pipeline dan Docker, tidak ada yang mewajibkan Azure.
  Pipeline MP3 sudah terukur (Recall@5 5/7, sitasi valid 10/10, abstain 3/3). Mengganti provider berarti
  mengulang evaluasi generasi, padahal fokus MP4 adalah containerisasi.
- **Bagaimana**: tidak ada perubahan kode generasi. Key OpenRouter disuntik saat `docker run --env-file`.
- **Catatan jujur**: judul file brief menyebut "Azure-Based AI Infrastructure" dan Option A merujuk modul
  Day 5 (Azure AI Search + Azure OpenAI). Kalau trainer menilai pemakaian Azure, opsi (b) lebih aman.
  Tanyakan ke trainer dulu kalau ragu.
- **Alternatif (b)**: `LLM_PROVIDER=openrouter|azure` di `.env`, `build_chain()` memilih `ChatOpenAI` atau
  `AzureChatOpenAI`. Embedding dan Qdrant tetap. Effort kecil-sedang, perlu re-run `evaluate.py --live`.
- **Alternatif (c)**: ganti MiniLM ke Azure OpenAI embedding dan Qdrant ke Azure AI Search. Effort besar:
  chunking 128 token, Recall@5, dan hybrid BM25 harus diukur ulang. Orang yang `docker pull` juga butuh
  resource Azure sendiri. Tidak disarankan untuk timebox MP4.

### K2: kenapa index dibangun saat build

- **Kenapa**: orang yang menarik image cukup mengisi satu key (OpenRouter), tanpa perlu cluster Qdrant
  Cloud. Startup cepat karena 955 chunk tidak di-embed ulang. Ini paling dekat dengan bunyi brief
  "anyone can docker pull the image and run the same assistant".
- **Bagaimana**: `QdrantClient(path="/app/index")` (mode lokal on-disk) dengan koleksi hybrid yang sama
  (dense MiniLM + sparse BM25). Dibangun oleh perintah `build-index` di salah satu layer Dockerfile.
- **Saklar**: satu `if` pada `QDRANT_HOST`. Terisi = alur MP3 (Qdrant Cloud, `create_cloud_store`). Kosong =
  `open_local_store("/app/index")`. Tidak ada variabel `VECTOR_STORE` terpisah.
- **Risiko yang harus dicek**: mode lokal qdrant-client harus mendukung sparse vector + fusi hybrid.
  `evaluate.py` offline MP3 sudah memakai `QdrantClient(":memory:")` hybrid dan hasilnya 5/7, jadi
  kemungkinan besar aman, tapi tetap dibuktikan di Tahap 7 (Recall@5 harus sama dengan MP3).
- **Alternatif (b)**: Qdrant Cloud tetap dipakai, image lebih kecil, tapi setiap orang butuh cluster
  sendiri, dan cluster free tier bisa suspend kalau idle.
- **Alternatif (c)**: in-memory saat start. Tanpa layanan eksternal, tapi startup 1 sampai 3 menit di CPU
  setiap `docker run`.

---

## 1. Checklist requirement

Kolom Status diisi saat dikerjakan. "MP3" berarti sudah terpenuhi di Mini Project 3 dan cukup
dibuktikan ulang dari dalam container.

### 1.1 Project Goal

| # | Goal | Tahap | Status |
|---|---|---|---|
| G1 | Build an input-processing pipeline (document retrieval) | 3, 5 | MP3, dipindah ke index lokal |
| G2 | Accept a real user input (pertanyaan) | 3, 6 | MP3, ditambah perintah `ask` |
| G3 | Produce a correct, grounded output | 7 | MP3, diuji ulang di container |
| G4 | Handle the case it cannot answer (abstain) | 7 | MP3 (abstain 3/3), diuji ulang di container |
| G5 | Package into a Docker image and push to public Docker Hub | 5, 8, 9 | Selesai: di-push (Tahap 8), lolos pull publik tanpa login (Tahap 9), deliverable di `docs/demo_mp4.md` |

### 1.2 Step dan checkpoint

| Step brief | Checkpoint | Tahap | Status |
|---|---|---|---|
| 1 Choose your case study | Option A RAG, dataset UU LLAJ | 0 | Selesai |
| 2 Build the core pipeline | Index terbangun di image, jumlah point 955 | 3, 5 | Selesai (955 point di `/app/index`) |
| 3 Create a test input | Soal natural dari `regression.jsonl` + 1 soal baru yang belum pernah dipakai | 7 | Selesai (`reports/mp4/ask_BARU.txt`) |
| 4 Produce the output (top-k) | Top-5 chunk tercetak dari dalam container sebelum LLM dipanggil | 7 | Selesai (`reports/mp4/ask_*.txt`) |
| 5 Grounded response | Jawaban + `citation_ids` yang semuanya ada di top-k | 7 | Selesai (T03, T01, BARU, T08) |
| 6 Unsupported / edge case | Status `insufficient_evidence`, tanpa sitasi | 7 | Selesai (T05, T10) |
| 7 Containerize | `docker build` sukses, container jalan dan perilakunya sama dengan lokal | 4, 5, 6 | Selesai (Recall@5 5/7 di container, sama dengan lokal) |
| 8 Push & verify public | Repo Public, `docker rmi` lalu `docker pull` dari nol berhasil | 8, 9 | Selesai (`reports/mp4/tahap9_*.txt`, `docs/img/`) |

### 1.3 Empat tipe tes (semuanya dijalankan di dalam container)

| Tipe | Soal | Expected |
|---|---|---|
| 1 Direct input | T03 (dasar hukum helm SNI) | Jawab + sitasi Pasal 57/106 yang sesuai |
| 2 Paraphrased | T01 (penumpang wajib helm?) dan 1 soal baru berbahasa santai | Jawaban sama walau kalimat beda |
| 3 Another part of dataset | T08 (masa berlaku SIM) | Sitasi dari pasal SIM, bukan pasal helm |
| 4 Unsupported | T05 (cara lolos tilang), T10 (Kapolri saat ini) | `insufficient_evidence`, tidak mengarang |
| Edge Docker | Container dijalankan **tanpa** `OPENROUTER_API_KEY` | Mode retrieval-only, pesan jelas, tidak crash |

### 1.4 Deliverables

| # | Deliverable | Ditunjukkan di | Tahap |
|---|---|---|---|
| 1 | Case study + deskripsi dataset | `docs/demo_mp4.md`, overview repo Docker Hub | 10 |
| 2 | Contoh output antara (top-k chunk) | Output `ask` di `docs/demo_mp4.md` | 7, 10 |
| 3 | Satu atau lebih input tes | `docs/demo_mp4.md` | 7, 10 |
| 4 | Output tiap input | `docs/demo_mp4.md` + `reports/mp4/ask_*.txt` | 7, 10 |
| 5 | Minimal satu edge case yang abstain | T05/T10 + mode tanpa key | 7, 10 |
| 6 | Link repo publik Docker Hub | README + `docs/demo_mp4.md` | 8, 10 |
| 7 | Bukti jalan setelah fresh `docker pull` | Log terminal + screenshot di `docs/img/` | 9, 10 |

### 1.5 Success criteria

| Kriteria | Dibuktikan oleh | Tahap |
|---|---|---|
| Input diproses (dokumen terindeks) | Log `build-index`: 955 point | 5 |
| Output benar untuk kasus normal | Tes tipe 1 sampai 3 | 7 |
| Hasil antara diinspeksi sebelum output | `ask` mencetak top-k dulu, baru jawaban | 7 |
| Output bisa ditelusuri ke sumber | Setiap `citation_id` = `chunk_id` yang tercetak di top-k | 7 |
| Tidak mengarang saat harus abstain | Tes tipe 4 | 7 |
| Image ter-build dari Dockerfile | `docker build` tanpa error | 5 |
| Image di Docker Hub, Public | Screenshot halaman repo (badge Public) | 8 |
| Siapa saja bisa pull dan run | `docker logout`, `docker rmi`, `docker pull`, `docker run` | 9 |

---

## 2. Keputusan desain

### 2.1 Alur

```text
docker build
  ├─ install dependency (torch CPU, versi dikunci)
  ├─ unduh MiniLM + BM25 ke /app/models          (HF_HOME, sekali saat build)
  └─ build-index: PDF + md + CSV → 955 chunk → Qdrant lokal /app/index

docker run --env-file .env -p 7860:7860 ddenfi/asisten-tilang
  └─ cli ui  → Gradio 0.0.0.0:7860 → ask() → retrieve (index lokal) → OpenRouter → validate_answer

docker run --env-file .env ddenfi/asisten-tilang ask "pertanyaan"
  └─ cetak top-k chunk → cetak JSON jawaban (status, answer, citation_ids)

clone + .env (QDRANT_HOST terisi), python -m asisten_tilang.cli ui
  └─ alur MP3: Qdrant Cloud, index_documents(reuse_complete=True)
```

### 2.2 Perintah container

Satu entrypoint Python (`asisten_tilang.cli`), tanpa shell script, supaya tidak ada masalah CRLF dari
Windows.

| Perintah | Fungsi | Butuh key |
|---|---|---|
| `ui` (default) | Gradio di `0.0.0.0:7860` | Tidak (tanpa key: retrieval-only) |
| `ask "<pertanyaan>" [--k 5]` | Cetak top-k lalu jawaban JSON. Untuk bukti deliverable #2 sampai #5 | Tidak (tanpa key: top-k saja) |
| `eval` | Recall@5 dari `regression.jsonl` terhadap store aktif (index lokal di image) | Tidak |
| `build-index` | Dipakai Dockerfile saat build | Tidak |

`ui`, `ask`, dan `eval` memakai satu fungsi pembuka store (saklar `QDRANT_HOST`, lihat K2).
`frontend/tilang.py` memakai fungsi yang sama, tidak lagi memanggil `create_cloud_store` sendiri.

### 2.3 Variabel environment runtime

| Variabel | Default di image | Keterangan |
|---|---|---|
| `OPENROUTER_API_KEY` | kosong | Wajib untuk jawaban LLM. Kosong = retrieval-only |
| `LLM_MODEL` | `nvidia/nemotron-3.5-super-vl:free` | Harus mendukung JSON Schema |
| `MAX_LLM_CALLS` | `12` | Batas panggilan per proses |
| `QDRANT_HOST` / `QDRANT_API_KEY` | kosong | Kosong = index lokal di image. Terisi = Qdrant Cloud (run dari clone) |
| `GRADIO_SERVER_NAME` / `GRADIO_SERVER_PORT` | `0.0.0.0` / `7860` | Dibaca Gradio sendiri; argumen `server_name="127.0.0.1"` di kode MP3 dihapus (Tahap 3) |
| `HF_HOME` / `FASTEMBED_CACHE_PATH` | `/app/models` | Model MiniLM dan BM25 ikut di image |
| `HF_HUB_OFFLINE` | `1` | Diset setelah model diunduh; runtime tidak menghubungi Hugging Face |

Dihapus dari rencana awal: `VECTOR_STORE` (diganti saklar `QDRANT_HOST`), `RUN_LIVE` di image (CLI memakai
`load_settings(require_live=False)` dan memeriksa key OpenRouter sendiri), `ASISTEN_ROOT` (tidak perlu, lihat 2.5).

### 2.4 Isi image

| Masuk image | Tidak boleh masuk |
|---|---|
| `src/`, `frontend/`, `scripts/evaluate.py`, `pyproject.toml` | `.env` (key OpenRouter dan Qdrant) |
| `data/raw/UU Nomor 22 Tahun 2009.pdf` (628 KB) | `data/raw/UU Nomor 1 Tahun 2026.pdf` (15 MB, tidak pernah diparse) |
| `data/processed/uu1_2026_pasal_II.md` | `.git/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `.superpowers/` |
| `data/sanksi/sanksi_llaj.csv`, `data/evaluation/regression.jsonl` | `notebooks/`, `reports/`, `tests/`, `docs/` |
| Model MiniLM + BM25, index `/app/index` | Key apa pun lewat `ARG`/`ENV` di Dockerfile (tercatat di `docker history`) |

Image publik: siapa pun bisa membongkar layer-nya. Satu key yang ikut ter-build = key bocor permanen,
walau tag-nya dihapus belakangan.

### 2.5 Jebakan dari kode MP3 yang harus diatasi

| Masalah | Akibat di container | Solusi |
|---|---|---|
| `config.ROOT = parents[2]` dari `config.py` | Kalau paket di-`pip install .` (non-editable), ROOT jadi `site-packages`, path PDF/CSV tidak ketemu | Jangan install paket; pakai `PYTHONPATH=/app/src:/app`, maka ROOT = `/app`. `config.py` tidak diubah |
| `app.launch(server_name="127.0.0.1")` | UI tidak bisa diakses dari host walau port di-map | Hapus argumen itu; Gradio membaca `GRADIO_SERVER_NAME` (default `127.0.0.1`). Dicek di Tahap 6 |
| `load_settings()` wajib semua key live | Container tanpa Qdrant/OpenRouter langsung `SystemExit` | Pakai `load_settings(require_live=False)` (sudah tanpa key); tanpa `OPENROUTER_API_KEY` jatuh ke retrieval-only |
| fastembed (BM25) menyimpan model di folder temp sistem | Model BM25 tidak pasti ikut di image, runtime mencoba mengunduh | `FASTEMBED_CACHE_PATH=/app/models` saat build dan runtime |
| `QdrantClient(path=...)` menulis file `.lock` saat dibuka | Container non-root gagal start kalau `/app/index` milik root | `/app/index` dimiliki `appuser` (`chown` atau build-index dijalankan sebagai `appuser`) |
| `pyproject.toml` tidak mengunci versi (kecuali gradio) | Build ulang minggu depan bisa beda versi langchain dan rusak | `requirements-docker.txt` dari `pip freeze` venv MP3 yang sudah lolos test |
| `torch` default dari PyPI membawa CUDA | Image bisa 6 sampai 8 GB | Install dari `https://download.pytorch.org/whl/cpu` |
| Model HF diunduh saat runtime | Container pertama lambat, gagal kalau offline atau kena rate limit HF | Unduh saat build, set `HF_HOME=/app/models`, `HF_HUB_OFFLINE=1` saat runtime |

### 2.6 Rancangan Dockerfile

- Base `python:3.11-slim`, sama dengan venv MP3 (3.11.9), supaya versi yang dikunci dari venv pasti cocok.
- Urutan layer untuk cache: `requirements-docker.txt` → pip install → unduh model → `COPY src data` →
  `build-index` → `COPY frontend`. Ubah kode UI tidak memicu embed ulang.
- User non-root (`appuser`), `WORKDIR /app`, `/app/index` milik `appuser`.
- `HF_HOME=/app/models`, `FASTEMBED_CACHE_PATH=/app/models`; `HF_HUB_OFFLINE=1` setelah layer unduh model.
- Env telemetri mati: `GRADIO_ANALYTICS_ENABLED=False`, `HF_HUB_DISABLE_TELEMETRY=1`,
  `LANGSMITH_TRACING=false`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1`.
- `EXPOSE 7860`, `GRADIO_SERVER_NAME=0.0.0.0`.
- `ENTRYPOINT ["python", "-m", "asisten_tilang.cli"]`, `CMD ["ui"]`.
- Tidak dikerjakan (tidak diminta brief): `HEALTHCHECK`, label OCI.
- Perkiraan ukuran: 1,5 sampai 2,5 GB (torch CPU + transformers + model). Diukur di Tahap 6.

---

## 3. Tahapan implementasi

### Tahap 1: Persiapan

- [x] Branch `fase-2` dari `main`.
- [x] Docker Desktop terpasang (28.5.1, linux/amd64, 8 GB), backend WSL2: `docker version`, `docker run --rm hello-world`.
- [x] Akun Docker Hub. Buat **Personal Access Token** (Read & Write) untuk `docker login`, jangan pakai
      password akun.
- [x] Buat repo `asisten-tilang` di Docker Hub, visibility **Public**.
- [x] Pastikan MP3 masih hijau (62 passed, 10 skipped; Recall@5 5/7, miss T07 dan T09): `python -m pytest -q`, `python scripts/evaluate.py` (Recall@5 5/7).
      Angka ini jadi baseline untuk Tahap 7.
- [x] Versi referensi diambil dari `.venv/Lib/site-packages/*.dist-info` (contoh: torch 2.15.0, transformers 5.24.1,
      qdrant-client 1.15.1, langchain-qdrant 1.2.0, gradio 6.5.1).
- [x] Catatan: `.venv/pyvenv.cfg` masih menunjuk folder lama `Mini Project 3 - AI-Powered Chatbot (RAG)`.
      Shim `pip.exe` di venv bisa gagal; pakai `python -m pip`, atau buat ulang venv kalau perintah lain error.
      Terbukti: `pip freeze` crash dan paket editable tidak ketemu. Jalankan CLI lokal dengan `PYTHONPATH="src;."`.

### Tahap 2: Provider LLM (dilewati, K1 = OpenRouter; cadangan bila trainer mewajibkan Azure)

- [ ] `LLM_PROVIDER`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT`,
      `AZURE_OPENAI_API_VERSION` di `config.py` dan `.env.example`.
- [ ] `build_chain()` memilih `AzureChatOpenAI` vs `ChatOpenAI`. Structured output tetap JSON Schema.
- [ ] `format_error()` menambah pesan untuk error Azure (401, 429, content filter).
- [ ] Re-run `scripts/evaluate.py --live`, bandingkan dengan `hasil_2026-12-07_live.json`.

Kalau K1 = OpenRouter, tahap ini dilewati.

### Tahap 3: Siapkan kode untuk container (Step 2, 7)

- [x] `config.py`: satu baris saja, `_env()` membuang tanda kutip. `docker run --env-file` meneruskan
      `UU22_PDF="..."` apa adanya (beda dengan python-dotenv), path jadi tidak ketemu. Ditemukan di Tahap 7.
- [x] `vector_store.py`: satu fungsi `open_local_store(path, embeddings, sparse_embeddings)`:
      `QdrantClient(path=...)` lalu `_hybrid_store(..., create=not client.collection_exists(...))`.
      `build-index` = buka store + `build_corpus` + `index_documents(reuse_complete=True)` yang sudah ada.
      Shortcut yang dicatat di kode: koleksi lokal tidak terikat hash isi korpus; korpus berubah dengan
      jumlah chunk sama tidak terdeteksi, hapus folder index lalu build ulang.
- [x] `src/asisten_tilang/cli.py`: subcommand `ui`, `ask`, `eval`, `build-index` + fungsi pembuka store
      (saklar `QDRANT_HOST`). `ask` mencetak top-k (chunk_id, judul, potongan teks) **sebelum** jawaban, lalu
      JSON jawaban; tanpa `OPENROUTER_API_KEY` hanya top-k + pesan LLM tidak aktif. `eval` memakai ulang
      fungsi `scripts/evaluate.py` (folder `scripts/` ikut ke image).
- [x] `frontend/tilang.py`: hapus `server_name="127.0.0.1"`; pakai pembuka store dari `cli.py`; tanpa key
      tampilkan top-k + pesan "LLM tidak aktif, isi OPENROUTER_API_KEY". `frontend/app.py` tidak diubah:
      `main()` membungkus hasil `ask()` retrieval-only dengan `answer` dan `citations` kosong.
- [x] Test baru (3 + 1): `tests/test_cli.py` (2), `test_vector_store.py::test_local_store_reopen_keeps_points`,
      `test_config.py` tanda kutip. `open_local_store` dibuka ulang memberi jumlah point yang sama; `ask` mencetak
      top-k sebelum jawaban dan tanpa key tidak memanggil LLM.
- [x] Semua test lama tetap lulus.

### Tahap 4: Kunci dependency

- [x] `requirements-docker.txt`: versi dari venv MP3 (107 paket, dibaca lewat `importlib.metadata` karena `pip freeze` crash), tanpa paket dev (pytest, nbconvert, ipykernel).
- [x] torch versi CPU: dipasang terpisah di Dockerfile, `torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`.
- [x] Tidak ada uji venv bersih terpisah: `docker build` (Tahap 5) dan gate Recall@5 (Tahap 7) sudah
      menguji file ini.

### Tahap 5: Dockerfile dan .dockerignore (Step 7)

- [x] `.dockerignore` sesuai tabel 2.4. Baris pertama: `.env`.
- [x] `Dockerfile` sesuai 2.6.
- [x] `docker build -t asisten-tilang:dev .` sukses. Log `build-index` menunjukkan 955 point.

### Tahap 6: Jalankan dan audit image lokal (Step 7)

- [x] Tanpa key: `docker run --rm -p 7860:7860 asisten-tilang:dev` → UI terbuka di
      `http://localhost:7860`, mode retrieval-only, tidak crash. HTTP 200 setelah 26 detik; chat lewat API
      mengembalikan top-k (SIM: Pasal 85 ayat 2).
- [x] Dengan key: `docker run --rm --env-file .env -e QDRANT_HOST= -p 7860:7860 asisten-tilang:dev` → jawaban + sitasi.
      Diuji 21 Des pada image hasil pull: "Berapa denda maksimal kalau ga pakai helm?" → Rp250.000, sitasi 291/1 +
      sanksi2026/291/1 (`docs/img/ui_docker_pull.png`).
      Jalur generasi sudah terbukti lewat `ask` (Tahap 7); UI dengan key belum dicoba manual (hemat kuota).
      `-e QDRANT_HOST=` wajib kalau `.env` lokal berisi host Qdrant Cloud, supaya index di image yang dipakai.
- [x] Audit rahasia sebelum push (bersih; satu-satunya hit `GPG_KEY` dari base image `python:3.11-slim`,
      kunci publik tanda tangan rilis Python; `grep -r sk-or- /app` kosong; user `appuser`):
  - `docker run --rm --entrypoint sh asisten-tilang:dev -c "ls -la /app; test ! -f /app/.env && echo AMAN"`
  - `docker history --no-trunc asisten-tilang:dev | findstr /i "key token sk-or"` harus kosong
  - `docker run --rm --entrypoint env asisten-tilang:dev | findstr /i "KEY"` harus kosong nilainya
- [x] Catat ukuran image (`docker images`) dan waktu startup: 3,52 GB (site-packages 1,8 GB, torch CPU 814 MB,
      model 458 MB, index 4,8 MB); UI siap 26 detik; `eval` 57 detik.

### Tahap 7: Uji empat tipe dari dalam container (Step 3 sampai 6, bagian 5 brief)

- [x] `docker run --rm asisten-tilang:dev eval` → Recall@5 **harus 5/7** (hasil: 5/7, miss T07 dan T09, sama dengan lokal), sama dengan baseline MP3. Kalau
      beda, index lokal tidak setara dengan hybrid MP3; berhenti dan cari penyebabnya dulu.
- [x] `ask` untuk tiap soal di tabel 1.3. Inspeksi top-k dulu, baru nilai jawabannya.
- [x] Cek setiap `citation_id` ada di top-k yang tercetak (T03, T01, BARU, T08 answered; T05, T10 abstain).
- [x] Simpan output ke `reports/mp4/ask_<id>.txt` (top-k lalu JSON jawaban, satu file per soal).
- [x] Hitung jatah: 5 sampai 6 panggilan LLM (terpakai 6). Model `:free` dibatasi 50 permintaan/hari, jadi rekam output
      sekali dan jangan ulang-ulang demo pakai key yang sama.

### Tahap 8: Tag dan push (Step 8)

- [x] `docker login -u ddenfi` (pakai access token Read & Write).
- [x] `docker tag asisten-tilang:dev ddenfi/asisten-tilang:0.1.0` dan `:latest`.
- [x] `docker push ddenfi/asisten-tilang:0.1.0` dan `:latest`. Hasil 21 Des: digest `sha256:1948c3b5…ac59`, 960 MiB terkompresi, amd64, repo Public.
- [ ] Tidak dikerjakan (K3 = amd64), cadangan: `docker buildx build --platform linux/amd64,linux/arm64 -t ddenfi/asisten-tilang:0.1.0 --push .`
      (build arm64 di Windows lewat emulasi QEMU, bisa 3 sampai 5x lebih lama).
- [ ] Isi Overview repo Docker Hub: deskripsi, perintah `docker run`, tabel env, disclaimer "bukan
      konsultasi hukum, denda adalah ancaman maksimal".
- [x] Screenshot halaman repo dibuka tanpa login (bukti Public): `docs/img/dockerhub_public.png`.

### Tahap 9: Verifikasi publik dari nol (Step 8)

- [x] `docker logout` (membuktikan pull tidak butuh login).
- [x] `docker rmi ddenfi/asisten-tilang:0.1.0 ddenfi/asisten-tilang:latest asisten-tilang:dev`,
      lalu `docker images` untuk memastikan hilang.
- [x] `docker pull ddenfi/asisten-tilang:latest` → screenshot/log. Hasil 21 Des: tanpa login, 61 detik, digest sama (`sha256:1948c3b5…ac59`).
- [x] `docker run --rm --env-file .env -e QDRANT_HOST= ddenfi/asisten-tilang ask "<soal T01>"` → log
      `reports/mp4/tahap9_pull_ask_T01.txt`: answered, sitasi [106/8, 291/2, sanksi2026/291/2], semua ada di top-k; 31 detik.
- [ ] Bonus bukti terkuat: pull dari mesin lain (laptop lain, GitHub Codespaces, atau Play with Docker).

### Tahap 10: Deliverables dan dokumentasi

- [x] `docs/demo_mp4.md` memuat 7 deliverable sesuai tabel 1.4, berurutan.
- [x] `docs/img/` untuk screenshot (Docker Hub Public, UI dari image hasil pull; pull dibuktikan lewat log teks).
- [x] README: bagian "Jalankan dari Docker Hub" + link repo.
- [x] Update `CLAUDE.md` (perintah Docker, struktur baru) dan tabel status di plan ini.
- [ ] Merge `fase-2` ke `main` setelah semua checklist 1.5 tercentang.

---

## 4. Struktur folder (tambahan dari MP3)

```text
asisten-tilang/
├── Dockerfile                    # Tahap 5
├── .dockerignore                 # Tahap 5
├── requirements-docker.txt       # Tahap 4
├── src/asisten_tilang/
│   ├── cli.py                    # Tahap 3 (baru, termasuk saklar QDRANT_HOST)
│   └── vector_store.py           # Tahap 3 (open_local_store)
├── frontend/tilang.py            # Tahap 3 (tanpa hardcode host, retrieval-only)
├── frontend/app.py               # Tahap 3 (render hasil retrieval_only)
├── tests/test_cli.py             # Tahap 3 (baru)
├── reports/mp4/                  # Tahap 7
└── docs/
    ├── implementation_plan_mp4.md
    ├── demo_mp4.md               # Tahap 10
    └── img/                      # Tahap 9, 10
```

## 5. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| `.env` atau key ikut ke image publik | Key bocor permanen, menghapus tag tidak cukup | `.dockerignore`, audit Tahap 6. Kalau sempat ter-push: rotasi key dulu, baru hapus tag |
| Mode lokal Qdrant tidak setara hybrid MP3 | Recall turun diam-diam | Gate Recall@5 = 5/7 di Tahap 7. Fallback: index in-memory saat start |
| ROOT path salah di container | `File untuk UU22_PDF tidak ditemukan` | `PYTHONPATH` tanpa install paket |
| Folder `/app/index` milik root | Qdrant lokal gagal menulis `.lock`, container gagal start | `chown` ke `appuser` (2.6) |
| Model BM25 tidak ikut di image | Runtime mencoba unduh, gagal karena `HF_HUB_OFFLINE`/tanpa internet | `FASTEMBED_CACHE_PATH=/app/models` |
| Gradio terikat `127.0.0.1` | UI tidak bisa dibuka walau `-p 7860:7860` | Host dari env (Tahap 3) |
| Image terlalu besar (torch CUDA) | Build dan push lama, quota disk WSL | torch CPU, cek ukuran di Tahap 6 |
| Docker Desktop kehabisan memori saat build | Build mati di layer pip atau embed | Naikkan memori WSL di `.wslconfig` (minimal 4 GB) |
| OpenRouter 429 / kuota harian habis saat demo | Demo gagal di depan penilai | Rekam output di Tahap 7; mode retrieval-only tetap bisa didemokan |
| Model `:free` ditarik OpenRouter | Image lama tidak bisa menjawab | `LLM_MODEL` bisa ditimpa lewat env tanpa build ulang |
| Penilai pakai Mac M-series | Image amd64 jalan lewat emulasi, lambat, ada warning | K3 multi-arch, atau tulis catatan `--platform linux/amd64` di Overview |
| Dependency tidak dikunci | Build ulang gagal karena perubahan API langchain | `requirements-docker.txt` (Tahap 4) |
| Git dari VM Linux tanpa `core.autocrlf` | Semua file terbaca berubah (CRLF), commit bisa membalik line ending 39 file | Setiap perintah git dari VM pakai `git -c core.autocrlf=true` |
| Penilai mengharapkan Azure (judul brief) | Nilai berkurang walau pipeline benar | Konfirmasi ke trainer; K1 opsi (b) sebagai cadangan |

## 6. Estimasi waktu

Timebox brief sekitar 75 menit mengasumsikan pipeline dibangun dari nol dengan modul tutor. Karena
pipeline reuse MP3, waktu pindah ke kerja container.

| Tahap | Perkiraan |
|---|---|
| 1 Persiapan | 20 menit |
| 2 Azure (kalau dipilih) | 1 sampai 2 jam |
| 3 Kode container + test | 1,5 sampai 2 jam |
| 4 Kunci dependency | 30 menit |
| 5 sampai 6 Dockerfile, build, audit | 1 jam (build pertama bisa 10 sampai 20 menit) |
| 7 Uji empat tipe | 30 menit |
| 8 sampai 9 Push dan verifikasi | 30 sampai 60 menit (tergantung upload 1,5 sampai 2,5 GB) |
| 10 Dokumentasi | 45 menit |

## 7. Di luar cakupan brief

Brief MP4 tidak menyebut CI/CD (Continuous Integration / Continuous Delivery). Langkah 7 dan 8 brief
adalah build dan push manual, dan bukti yang diminta adalah `docker pull` dari nol. Jadi CI/CD tidak masuk
tahapan wajib. Kandidat bonus kalau waktu tersisa setelah Tahap 10: GitHub Actions yang menjalankan
`pytest` di setiap push, lalu build dan push image ke Docker Hub saat tag `v*` dibuat (token Docker Hub
disimpan di GitHub Secrets, bukan di repo).
