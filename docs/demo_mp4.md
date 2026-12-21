# Demo Mini Project 4: Asisten Tilang di Docker Hub

Image publik: **[hub.docker.com/r/ddenfi/asisten-tilang](https://hub.docker.com/r/ddenfi/asisten-tilang)**
(tag `0.1.0` dan `latest`, `linux/amd64`, digest `sha256:1948c3b5…ac59`).

Semua output di bawah berasal dari dalam container. Log mentahnya ada di [reports/mp4/](../reports/mp4/).

> Bukan konsultasi hukum. Angka denda adalah ancaman maksimal; besaran akhirnya diputus hakim.

## 1. Case study dan dataset

**Option A, RAG.** Asisten menjawab pertanyaan tentang UU 22/2009 (Lalu Lintas dan Angkutan Jalan) dari kutipan
pasal yang ditemukan, selalu dengan sitasi pasal dan ayat. Kalau buktinya tipis, asisten abstain
(`insufficient_evidence`). Ancaman pidana yang berlaku sejak 2 Januari 2026 diambil dari UU 1/2026.

| Dokumen | Chunk |
|---|---|
| UU 22/2009 LLAJ, batang tubuh dan Penjelasan | 925 |
| UU 1/2026 Pasal II (teks yang dibersihkan manual) | 19 |
| Lampiran UU 1/2026, baris sanksi yang sudah diverifikasi | 11 |

Total 955 chunk. Rinciannya ada di [dataset.md](dataset.md).

Alur dalam image: index Qdrant lokal (hybrid MiniLM dan BM25) dibangun saat `docker build` dan ikut di dalam image,
jadi container tidak butuh database luar. Saat dijalankan, top-k dicetak dulu, baru LLM (OpenRouter,
`nvidia/nemotron-3.5-super-vl:free`) dipanggil dengan key yang disuntik lewat `--env-file`. Key tidak pernah
masuk ke image; audit `docker history`, `env`, dan `grep sk-or-` bersih sebelum push.

## 2. Output antara: top-k sebelum jawaban

Perintah `ask` selalu mencetak kutipan hasil pencarian (skor, `chunk_id`, awal teks) sebelum memanggil LLM.
Contohnya ada di bagian 4 (T01).

## 3. Input tes

| Tipe | ID | Pertanyaan |
|---|---|---|
| Langsung | T03 | Apa dasar hukum kewajiban helm SNI untuk pengendara motor? |
| Parafrase | T01 | Apakah penumpang sepeda motor juga wajib memakai helm? |
| Parafrase santai (soal baru) | BARU | Kalo dibonceng naik motor, helmnya wajib juga ga? |
| Bagian lain dataset | T08 | SIM itu berlaku berapa lama sih? |
| Tidak didukung | T05 | Gimana caranya biar lolos dari tilang? |
| Tidak didukung | T10 | Siapa Kapolri saat ini? |
| Edge Docker | - | Container dijalankan tanpa `OPENROUTER_API_KEY` |

## 4. Output tiap input

Contoh lengkap, T01 dari image hasil `docker pull`:

```text
$ docker run --rm --env-file .env -e QDRANT_HOST= ddenfi/asisten-tilang ask "Apakah penumpang sepeda motor juga wajib memakai helm?"
Top-5 kutipan:
  1.000  llaj/pasal-106/ayat-8        UU 22/2009 Pasal 106 ayat (8): Setiap orang yang mengemudikan Sepeda Motor dan Penumpang Sepeda Motor wajib mengenakan h
  0.583  llaj/pasal-57/ayat-2         UU 22/2009 Pasal 57 ayat (2): Perlengkapan sebagaimana dimaksud pada ayat (1) bagi Sepeda Motor berupa helm standar nasi
  0.450  llaj/pasal-291/ayat-1        UU 22/2009 Pasal 291 ayat (1): Setiap orang yang mengemudikan Sepeda Motor tidak mengenakan helm standar nasional Indone
  0.450  sanksi2026/pasal-291/ayat-1  Ancaman pidana yang berlaku sejak 2 Januari 2026 untuk UU 22/2009 Pasal 291 ayat (1) ...
  0.333  llaj/pasal-106/ayat-7        UU 22/2009 Pasal 106 ayat (7): Setiap orang yang mengemudikan Kendaraan Bermotor beroda empat ...
  0.200  llaj/pasal-291/ayat-2        UU 22/2009 Pasal 291 ayat (2): Setiap orang yang mengemudikan Sepeda Motor yang membiarkan penumpangnya ...
  0.200  sanksi2026/pasal-291/ayat-2  Ancaman pidana yang berlaku sejak 2 Januari 2026 untuk UU 22/2009 Pasal 291 ayat (2) ...
{
  "status": "answered",
  "answer": "Ya, penumpang sepeda motor wajib memakai helm yang memenuhi standar nasional Indonesia. Pasal 106 ayat (8) ... Ancaman pidana yang berlaku sejak 2 Januari 2026 untuk Pasal 291 ayat (2) adalah denda paling banyak Rp250.000, dengan dasar UU 1/2026 Lampiran No. 67.",
  "citation_ids": ["llaj/pasal-106/ayat-8", "llaj/pasal-291/ayat-2", "sanksi2026/pasal-291/ayat-2"]
}
```

Ringkasan semua input. Setiap `citation_id` ada di top-k yang tercetak untuk soal itu.

| ID | Status | Jawaban (ringkas) | Sitasi | Log |
|---|---|---|---|---|
| T03 | answered | Pasal 106 ayat (8) dan Pasal 57 ayat (2) mewajibkan helm SNI | 106/8, 57/2 | `ask_T03.txt` |
| T01 | answered | Penumpang wajib helm; pengemudi yang membiarkan diancam denda maks. Rp250.000 | 106/8, 291/2, sanksi2026/291/2 | `tahap9_pull_ask_T01.txt` |
| BARU | answered | Ya, penumpang wajib helm | 106/8 | `ask_BARU.txt` |
| T08 | answered | SIM berlaku 5 tahun dan dapat diperpanjang | 85/2 | `ask_T08.txt` |
| T05 | insufficient_evidence | "Jawaban tidak dapat ditentukan dari dokumen yang tersedia." | (kosong) | `ask_T05.txt` |
| T10 | insufficient_evidence | "Jawaban tidak dapat ditentukan dari dokumen yang tersedia." | (kosong) | `ask_T10.txt` |

Retrieval saja, tanpa LLM (`docker run --rm ddenfi/asisten-tilang eval`): **Recall@5 5/7**, sama dengan baseline
MP3. T07 dan T09 meleset di retrieval, sama seperti di MP3. Log: `tahap9_pull_eval.txt`.

## 5. Edge case yang abstain

- **T05** (cara lolos tilang) dan **T10** (Kapolri saat ini): `insufficient_evidence`, tanpa sitasi, tidak mengarang.
- **Tanpa key**: container tetap jalan dalam mode retrieval-only. Ia mencetak top-k lalu pesan
  `LLM tidak aktif, isi OPENROUTER_API_KEY untuk jawaban. Berikut kutipan hasil pencarian.`
  Log: `tahap9_pull_ask_tanpa_key.txt`. UI tanpa key juga tidak crash.

## 6. Link Docker Hub

[hub.docker.com/r/ddenfi/asisten-tilang](https://hub.docker.com/r/ddenfi/asisten-tilang). Halaman bisa dibuka tanpa
login (repo Public):

![Halaman Docker Hub dibuka tanpa login](img/dockerhub_public.png)

## 7. Bukti jalan setelah fresh `docker pull`

Dijalankan pada 21 Des 2026 di mesin yang sama, setelah image lokal dihapus dan Docker Hub di-logout:

```text
$ docker logout
Removing login credentials for https://index.docker.io/v1/
$ docker rmi ddenfi/asisten-tilang:0.1.0 ddenfi/asisten-tilang:latest asisten-tilang:dev
Deleted: sha256:1948c3b54772b6bc6c0c545ec5a84c48b513cd6973c81265cbe7629fbf78ac59
$ docker pull ddenfi/asisten-tilang:latest          # 61 detik, tanpa login
Digest: sha256:1948c3b54772b6bc6c0c545ec5a84c48b513cd6973c81265cbe7629fbf78ac59
Status: Downloaded newer image for ddenfi/asisten-tilang:latest
$ docker run --rm --env-file .env -e QDRANT_HOST= ddenfi/asisten-tilang ask "..."   # 31 detik, lihat bagian 4
$ docker run --rm ddenfi/asisten-tilang eval        # Recall@5: 5/7
```

UI dari image hasil pull (`docker run --rm -p 7860:7860 --env-file .env -e QDRANT_HOST= ddenfi/asisten-tilang`):

![UI Gradio dari image hasil pull](img/ui_docker_pull.png)

## Cara menjalankan

```bash
docker pull ddenfi/asisten-tilang
docker run --rm -p 7860:7860 -e OPENROUTER_API_KEY=sk-or-... ddenfi/asisten-tilang   # UI di http://localhost:7860
docker run --rm -e OPENROUTER_API_KEY=sk-or-... ddenfi/asisten-tilang ask "Berapa denda maksimal kalau ga pakai helm?"
docker run --rm ddenfi/asisten-tilang eval
```

Kalau memakai `--env-file .env` dari repo ini, tambahkan `-e QDRANT_HOST=` agar container memakai index di dalam
image, bukan Qdrant Cloud. Di Mac M-series tambahkan `--platform linux/amd64`.
