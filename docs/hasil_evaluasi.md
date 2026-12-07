# Hasil evaluasi

## Tahap 10: evaluasi live

`python scripts/evaluate.py --live --k 5`, 2026-12-07. Retrieval hybrid (MiniLM + BM25) di Qdrant Cloud,
LLM `nvidia/nemotron-3.5-super-vl:free`. Hasil per soal ada di
`reports/evaluation/hasil_2026-12-07_live.json`.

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
| Recall@5 | 5/7 (71%) | ≥ 6/7, belum tercapai |
| Sitasi valid (semua ID berasal dari hasil retrieval) | 10/10 | 100% |
| Sitasi tepat (mengutip salah satu `expected_refs`) | 5/7 (71%) | ≥ 80%, belum tercapai |
| Abstain benar | 3/3 | 100% |

T07 dan T09 gagal di tahap retrieval. Untuk kedua soal itu asisten menjawab "tidak dapat ditentukan" dan tidak
mengarang. Penyebab dan percobaannya ada di [recall_retrieval.md](recall_retrieval.md).

## Log putaran evaluasi

| Tanggal | Konfigurasi | Recall@5 | Sitasi valid | Sitasi tepat | Abstain benar |
|---|---|---|---|---|---|
| 2026-12-07 | dense MiniLM, tanpa data 2026, offline | 4/6 | - | - | - |
| 2026-12-07 | hybrid MiniLM + BM25, tanpa data 2026, offline | 5/6 | - | - | - |
| 2026-12-07 | hybrid + data 2026, Qdrant Cloud, live | 5/7 | 10/10 | 5/7 | 3/3 |

Pada dua putaran offline, T07 tidak dihitung karena Pasal II UU 1/2026 belum diindeks.

## Status per tahap

Checklist requirement brief ada di [implementation_plan.md](implementation_plan.md) bagian 1.

| Tahap | Step brief | Status |
|---|---|---|
| 1 Persiapan proyek | - | Selesai |
| 2 Pahami dataset | Step 1 | Selesai (`scripts/inspect_pdf.py`, [dataset.md](dataset.md)) |
| 3 Load dan chunk UU 22/2009 | Step 2 | Selesai (925 chunk) |
| 4 Dokumen pendukung 2026 | Step 2 | Selesai (19 chunk Pasal II, 11 chunk sanksi; diverifikasi pemilik) |
| 5 Embedding dan index | Step 2 | Selesai (Qdrant Cloud hybrid, 955 point = 955 chunk) |
| 6 Pertanyaan + evidence yang diharapkan | Step 3 | Selesai (diverifikasi pemilik) |
| 7 Retrieve dan inspeksi evidence | Step 4 | Recall@5 5/7, di bawah target 6/7 (T07, T09) |
| 8 Jawaban grounded | Step 5 | Selesai (sitasi valid 10/10) |
| 9 Uji pertanyaan tidak didukung | Step 6 | Selesai (abstain 3/3) |
| 10 Uji empat tipe pertanyaan | Bagian 4 brief | Selesai; sitasi tepat 5/7, di bawah target |
| 11 Demo deliverables dan repo | Bagian 6 brief | Selesai (notebook berisi output) |
