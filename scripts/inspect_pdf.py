"""Tahap 2: cek kualitas teks PDF sebelum menulis chunking.

Jalankan dari folder asisten-tilang:
    python scripts/inspect_pdf.py "data/raw/UU No. 22 Tahun 2009 - LLAJ.pdf"

Yang perlu dicetak:
1. jumlah halaman dan jumlah halaman tanpa teks (indikasi hasil scan)
2. 3 halaman acak, mentah sebelum clean_text(), supaya pola noise terlihat
3. halaman yang memuat 'Pasal 291'
4. jumlah judul pasal unik di batang tubuh (target UU 22/2009: 326) dan posisi baris 'PENJELASAN'
"""
import sys


def main(path: str) -> None:
    raise NotImplementedError("Tahap 2")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit('Pakai: python scripts/inspect_pdf.py "data/raw/<nama file>.pdf"')
    main(sys.argv[1])
