"""Tahap 3-4: PDF UU → kutipan per pasal/ayat dengan metadata untuk sitasi.

Beda utama dengan tutor: tutor memotong per halaman dengan splitter token.
Di sini satuan kutipan adalah pasal/ayat, karena satu pasal sering terpotong di dua halaman.
"""
import re
from pathlib import Path

from .config import ROOT

UU22_PDF = ROOT / "data/raw/UU Nomor 22 Tahun 2009.pdf"

# Judul pasal harus berdiri sendiri di satu baris, setelah noise dibersihkan.
PASAL_RE = re.compile(r"^Pasal\s+(\d+[A-Z]?)\s*$", re.M)
# Ayat ditandai "(1)", "(2)" di awal baris.
AYAT_RE = re.compile(r"^\((\d+)\)\s", re.M)
# Angka definisi di Pasal 1: "1.", "2." di awal baris.
ANGKA_RE = re.compile(r"^(\d+)\.\s", re.M)
BAB_RE = re.compile(r"^BAB\s+([IVXLC]+)\s*$", re.M)
# Di PDF UU 22/2009 judulnya berspasi: "P E N J E L A S A N" (hlm. PDF 144).
PENJELASAN_RE = re.compile(r"^\s*P\s*E\s*N\s*J\s*E\s*L\s*A\s*S\s*A\s*N\s*$", re.M)
# Noise UU 22/2009 hasil pypdf: nomor halaman "- 133 -" dan kata sambung "Pasal 292 . . ." / "(4) Penyelenggara . . ."
# (kata sambung muncul di ATAS teks halaman pada hasil ekstraksi, bukan di bawah).
NOMOR_HALAMAN_RE = re.compile(r"^\s*-\s*\d+\s*-\s*$", re.M)
KATA_SAMBUNG_RE = re.compile(r"^.*\.\s*\.\s*\.\s*$", re.M)


def extract_pages(path: Path) -> list[tuple[int, str]]:
    """Kembalikan [(nomor_halaman, teks)] dengan pypdf. Tolak PDF yang tidak punya teks (hasil scan)."""
    from pypdf import PdfReader

    pages = [(n, page.extract_text() or "") for n, page in enumerate(PdfReader(path).pages, 1)]
    if not any(text.strip() for _, text in pages):
        raise ValueError(f"PDF tidak memiliki teks yang dapat diekstrak: {Path(path).name}")
    return pages


def clean_text(text: str) -> str:
    """Buang nomor halaman (NOMOR_HALAMAN_RE) dan kata sambung (KATA_SAMBUNG_RE)."""
    return KATA_SAMBUNG_RE.sub("", NOMOR_HALAMAN_RE.sub("", text))


def page_lines(pages: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Baris non-kosong yang sudah dibersihkan dan di-strip, masing-masing dengan nomor halamannya.

    Judul pasal hasil pypdf diawali spasi ('   Pasal 291 '), jadi strip wajib sebelum PASAL_RE.
    """
    return [(n, line.strip()) for n, text in pages for line in clean_text(text).splitlines() if line.strip()]


def split_batang_tubuh_penjelasan(lines: list[tuple[int, str]]) -> tuple[list, list]:
    """Pisahkan baris sebelum dan sesudah judul 'P E N J E L A S A N' (judulnya sendiri dibuang).

    Tanpa ini, 'Pasal 291' di Penjelasan membuat ID kutipan duplikat.
    """
    for i, (_, text) in enumerate(lines):
        if PENJELASAN_RE.match(text):
            return lines[:i], lines[i + 1:]
    raise ValueError("Judul PENJELASAN tidak ditemukan.")


def split_pasal(text: str) -> list[dict]:
    """Pecah teks menjadi [{'pasal': '291', 'bab': 'XX', 'text': ..., 'halaman_pdf': ...}].

    TODO Tahap 3. Simpan peta offset → halaman supaya halaman tiap pasal tetap diketahui.
    """
    raise NotImplementedError("Tahap 3")


def split_ayat(pasal: dict) -> list[dict]:
    """Pecah satu pasal menjadi ayat (atau angka untuk Pasal 1). Pasal tanpa ayat dikembalikan utuh.

    TODO Tahap 3.
    """
    raise NotImplementedError("Tahap 3")


def make_chunk_id(prefix: str, pasal: str, ayat: str | None = None, *,
                  angka: str | None = None, bagian: str = "batang_tubuh") -> str:
    """Bentuk ID stabil, contoh: llaj/pasal-291/ayat-1, llaj/pasal-1/angka-23, llaj/penjelasan/pasal-106."""
    parts = [prefix]
    if bagian == "penjelasan":
        parts.append("penjelasan")
    parts.append(f"pasal-{pasal}")
    if angka:
        parts.append(f"angka-{angka}")
    elif ayat:
        parts.append(f"ayat-{ayat}")
    return "/".join(parts)


def build_sanksi_chunks(rows: list) -> list:
    """Tahap 4: ubah baris sanksi_llaj.csv menjadi chunk RAG
    yang memuat ancaman yang berlaku sejak 2 Januari 2026.

    Contoh page_content:
      'Ancaman pidana yang berlaku sejak 2 Januari 2026 untuk UU 22/2009 Pasal 291 ayat (1)
       (Pengemudi sepeda motor tidak mengenakan helm SNI): denda paling banyak Rp250.000.
       Dasar: UU 1/2026 Lampiran No. 67. Rumusan asli 2009: kurungan 1 bulan atau denda Rp250.000.'
    chunk_id: sanksi2026/pasal-291/ayat-1, metadata uu='22/2009', pasal/ayat milik UU 22/2009,
    bagian='sanksi2026', dasar='UU 1/2026 Lampiran No. 67', halaman_pdf = halaman_uu1_2026.
    Dengan uu='22/2009', rujukan eval tetap '22/2009:291:1' seperti chunk teks pasalnya.

    TODO Tahap 4:
    - hanya baris terverifikasi=true (supaya angka yang belum dicek tidak ikut ke jawaban)
    - lewati baris bentuk_ancaman=dihapus (Pasal 308)
    - sertakan kolom catatan untuk 302 dan 305
    - cek panjang token seperti chunk lain (<= 128)
    """
    raise NotImplementedError("Tahap 4")


def build_chunks(paths: list[Path], tokenizer) -> list:
    """Gabungkan semua langkah menjadi LangChain Document siap indeks.

    TODO Tahap 3:
    - awali page_content dengan konteks, contoh 'UU 22/2009 Pasal 291 ayat (1): ...'
    - isi metadata: chunk_id, uu, versi_uu, bab, pasal, ayat, bagian, halaman_pdf, title, source_url
    - kalau > 128 token (embeddings.MAX_TOKENS), pecah lagi dengan splitter dan ulangi prefix konteks
    - buang kutipan Penjelasan yang isinya hanya 'Cukup jelas.' (ada 463 di UU 22/2009)
    - UU 1/2026 jangan diparse dengan fungsi ini (OCR kotor, pasal bernomor Romawi):
      pakai data/processed/uu1_2026_pasal_II.md yang dibersihkan manual
    - pastikan semua chunk_id unik
    """
    raise NotImplementedError("Tahap 3")
