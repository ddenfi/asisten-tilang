"""Tahap 7: latihan retrieval dengan Qdrant in-memory, tanpa akun cloud dan tanpa .env.

Jalankan dari folder asisten-tilang: python scripts/try_retrieval.py
Pola mengikuti 'Latihan Pencarian THR Lokal' di docs/hr_implementation_guide.md tutor.
"""

PERTANYAAN = [
    "Apakah penumpang motor wajib pakai helm?",
    "Apa yang dimaksud dengan kendaraan bermotor?",
    "Kapan lampu utama sepeda motor wajib dinyalakan?",
    "Apa sanksi menerobos lampu merah?",
    "Isi pasal 281 apa?",  # sengaja: dense embedding biasanya lemah di angka, catat di hasil eval kalau gagal
]


def main() -> None:
    """TODO Tahap 7: build_chunks → create_vector_store → index_documents → retrieve_with_scores.
    Cetak chunk_id, skor, dan 120 karakter pertama tiap hasil. Tutup store.client di finally."""
    raise NotImplementedError("Tahap 7")


if __name__ == "__main__":
    main()
