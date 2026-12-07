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
AYAT_RE = re.compile(r"^\((\d+)\)\s+(.*)$")
# Angka definisi di Pasal 1: "1.", "2." di awal baris.
ANGKA_RE = re.compile(r"^(\d+)\.\s+(.*)$")
BAB_RE = re.compile(r"^BAB\s+([IVXLC]+)\s*$", re.M)
# Judul struktur: semua baris sesudahnya sampai judul berikut atau "Pasal N" adalah nama judul.
STRUKTUR_RE = re.compile(r"^(BAB\s+[IVXLC]+|Bagian\s+Ke\w+|Paragraf\s+\d+)$")
AYAT_PENJELASAN_RE = re.compile(r"^Ayat\s*\((\d+)\)$")
CUKUP_JELAS_RE = re.compile(r"(?:(?:Huruf|Angka)\s+\w+\s+)*Cukup jelas\.\s*")
AKHIR_BATANG_TUBUH = "Agar setiap orang mengetahuinya"
AKHIR_PENJELASAN = "TAMBAHAN LEMBARAN NEGARA"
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


def _gabung(parts: list[str]) -> str:
    """Gabung baris; kata terpotong tanda hubung di akhir baris ('Undang-' + 'Undang') tidak diberi spasi."""
    text = ""
    for part in parts:
        text += part if text.endswith("-") or not text else " " + part
    return re.sub(r"\s+", " ", text).strip()


def _unit(pasal, n, struktur, *, ayat=None, angka=None, teks=None) -> dict:
    return {"pasal": pasal, "ayat": ayat, "angka": angka, **struktur, "halaman_pdf": n,
            "parts": [teks] if teks else []}


def parse_batang_tubuh(lines: list[tuple[int, str]]) -> list[dict]:
    """Pecah baris batang tubuh menjadi unit per ayat (Pasal 1: per angka; pasal tanpa ayat: utuh).

    Judul BAB/Bagian/Paragraf masuk metadata. Ayat baru hanya diterima bila nomornya urut dan
    (ayat 1) pasal belum punya teks atau (ayat > 1) teks sebelumnya berakhir '.', ':', ';',
    karena '(2)' di awal baris bisa lanjutan rujukan 'ayat (2)'.
    """
    units, struktur = [], {"bab": None, "bagian_bab": None, "paragraf": None}
    pasal = cur = judul = None
    last = 0
    for n, text in lines:
        if text.startswith(AKHIR_BATANG_TUBUH):
            break
        if m := PASAL_RE.match(text):
            pasal, cur, judul, last = m.group(1), None, None, 0
            continue
        if STRUKTUR_RE.match(text):
            label = " ".join(text.split())
            if label.startswith("BAB"):
                judul = "bab_judul"
                struktur.update(bab=label.split()[1], bagian_bab=None, paragraf=None)
            elif label.startswith("Bagian"):
                judul = "bagian_bab"
                struktur.update(bagian_bab=label, paragraf=None)
            else:
                judul = "paragraf"
                struktur["paragraf"] = label
            cur = None
            continue
        if judul:
            if judul != "bab_judul":  # judul BAB tidak disimpan; nomor BAB cukup untuk sitasi
                struktur[judul] += " " + text
            continue
        if pasal is None:
            continue  # pembukaan (konsiderans) sebelum Pasal 1
        if pasal == "1":
            m = ANGKA_RE.match(text)
            if m and int(m.group(1)) == last + 1:
                last += 1
                cur = _unit(pasal, n, struktur, angka=str(last), teks=m.group(2))
                units.append(cur)
            elif cur:
                cur["parts"].append(text)
            continue  # teks pengantar sebelum angka 1 dibuang
        m = AYAT_RE.match(text)
        if m and int(m.group(1)) == last + 1 and (
                (last == 0 and cur is None) or (last > 0 and cur and _gabung(cur["parts"]).endswith((".", ":", ";")))):
            last += 1
            cur = _unit(pasal, n, struktur, ayat=str(last), teks=m.group(2))
            units.append(cur)
            continue
        if cur is None:
            cur = _unit(pasal, n, struktur)
            units.append(cur)
        cur["parts"].append(text)
    for u in units:
        u["text"] = _gabung(u.pop("parts"))
    return units


def parse_penjelasan(lines: list[tuple[int, str]]) -> list[dict]:
    """Pecah Penjelasan 'PASAL DEMI PASAL' per pasal/ayat. Penjelasan Umum dilewati.

    Potongan 'Cukup jelas.' (termasuk 'Huruf a Cukup jelas.') dibuang; unit yang lalu kosong dibuang.
    """
    units, kosong = [], {"bab": None, "bagian_bab": None, "paragraf": None}
    mulai, pasal, cur = False, None, None
    for n, text in lines:
        if not mulai:
            mulai = "PASAL DEMI PASAL" in text
            continue
        if text.startswith(AKHIR_PENJELASAN):
            break
        if m := PASAL_RE.match(text):
            pasal, cur = m.group(1), None
            continue
        if m := AYAT_PENJELASAN_RE.match(text):
            cur = _unit(pasal, n, kosong, ayat=m.group(1))
            units.append(cur)
            continue
        if pasal is None:
            continue
        if cur is None:
            cur = _unit(pasal, n, kosong)
            units.append(cur)
        cur["parts"].append(text)
    hasil = []
    for u in units:
        u["text"] = CUKUP_JELAS_RE.sub("", _gabung(u.pop("parts"))).strip()
        if u["text"]:
            hasil.append(u)
    return hasil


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
