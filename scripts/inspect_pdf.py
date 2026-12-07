"""Tahap 2: cek kualitas teks PDF sebelum menulis chunking.

Jalankan dari folder asisten-tilang:
    python scripts/inspect_pdf.py ["data/raw/UU Nomor 22 Tahun 2009.pdf"]

Yang dicetak:
1. jumlah halaman dan jumlah halaman tanpa teks (indikasi hasil scan)
2. 3 halaman acak (seed tetap), mentah sebelum clean_text(), supaya pola noise terlihat
3. halaman yang memuat judul 'Pasal 291'
4. jumlah judul pasal unik di batang tubuh (target UU 22/2009: 326) dan posisi baris 'PENJELASAN'
"""
import random
import sys
from pathlib import Path

from asisten_tilang.ingestion import (PASAL_RE, UU22_PDF, extract_pages, page_lines,
                                      split_batang_tubuh_penjelasan)


def main(path: Path) -> None:
    pages = extract_pages(path)
    print(f"File: {path.name}")
    print(f"Jumlah halaman: {len(pages)}; halaman tanpa teks: {sum(not t.strip() for _, t in pages)}")

    for n, text in sorted(random.Random(22).sample(pages, 3)):
        print(f"\n===== Halaman {n} (mentah, 600 karakter pertama) =====\n{text[:600]}")

    lines = page_lines(pages)
    body, penjelasan = split_batang_tubuh_penjelasan(lines)
    print("\nJudul 'Pasal 291' di halaman:", sorted({n for n, t in lines if t == "Pasal 291"}))
    pasal = [PASAL_RE.match(t).group(1) for _, t in body if PASAL_RE.match(t)]
    print(f"Judul pasal di batang tubuh: {len(pasal)}, unik: {len(set(pasal))}")
    print(f"Batang tubuh: hlm. {body[0][0]}-{body[-1][0]}; Penjelasan mulai hlm. {penjelasan[0][0]}")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit('Pakai: python scripts/inspect_pdf.py ["data/raw/<nama file>.pdf"]')
    main(Path(sys.argv[1]) if len(sys.argv) == 2 else UU22_PDF)
