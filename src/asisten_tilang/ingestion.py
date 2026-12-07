"""Tahap 3-4: PDF UU → kutipan per pasal/ayat dengan metadata untuk sitasi.

Beda utama dengan tutor: tutor memotong per halaman dengan splitter token.
Di sini satuan kutipan adalah pasal/ayat, karena satu pasal sering terpotong di dua halaman.
"""
import json
import re
from pathlib import Path

from .config import ROOT

UU22_PDF = ROOT / "data/raw/UU Nomor 22 Tahun 2009.pdf"
PASAL_II_MD = ROOT / "data/processed/uu1_2026_pasal_II.md"

# Judul pasal harus berdiri sendiri di satu baris, setelah noise dibersihkan.
PASAL_RE = re.compile(r"^Pasal\s+(\d+[A-Z]?)\s*$", re.M)
# Ayat ditandai "(1)", "(2)" di awal baris.
AYAT_RE = re.compile(r"^\((\d+)\)\s+(.*)$")
# Angka definisi di Pasal 1: "1.", "2." di awal baris.
ANGKA_RE = re.compile(r"^(\d+)\.\s+(.*)$")
BAB_RE = re.compile(r"^BAB\s+([IVXLC]+)\s*$", re.M)
# Judul struktur: semua baris sesudahnya sampai judul berikut atau "Pasal N" adalah nama judul.
STRUKTUR_RE = re.compile(r"^(BAB\s+[IVXLC]+|Bagian\s+Ke\w+(?:\s+Belas)?|Paragraf\s+\d+)$")
AYAT_PENJELASAN_RE = re.compile(r"^Ayat\s*\((\d+)\)$")
CUKUP_JELAS_RE = re.compile(r"(?:\b(?:Huruf|Angka)\s+\w+\s+)*Cukup jelas\.\s*")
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
    units, struktur = [], {"bab": None, "bab_judul": None, "bagian_bab": None, "paragraf": None}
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
                struktur.update(bab=label.split()[1], bab_judul="", bagian_bab=None, paragraf=None)
            elif label.startswith("Bagian"):
                judul = "bagian_bab"
                struktur.update(bagian_bab=label, paragraf=None)
            else:
                judul = "paragraf"
                struktur["paragraf"] = label
            cur = None
            continue
        if judul:
            struktur[judul] = (struktur[judul] + " " + text).strip()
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

    Hanya baris terverifikasi=true (angka yang belum dicek tidak boleh sampai ke jawaban); baris
    bentuk_ancaman=dihapus (Pasal 308) dilewati; Pasal 302 dan 305 (diubah UU 6/2023) diberi catatan ringkas,
    karena kolom catatan CSV adalah catatan verifikasi, bukan isi hukum.
    """
    from langchain_core.documents import Document

    from .embeddings import MAX_TOKENS, get_tokenizer, token_count

    rows = [r for r in rows if r["terverifikasi"].strip().lower() == "true" and r["bentuk_ancaman"] != "dihapus"]
    if not rows:
        return []
    tokenizer = get_tokenizer()
    documents = []
    for r in rows:
        ayat = r["ayat"] or None
        label = _label({"pasal": r["pasal"], "ayat": ayat})
        denda = f"denda paling banyak {r['denda_berlaku_teks']}"
        if r["denda_berlaku_teks"].startswith("kategori"):
            denda += f" (Rp{int(r['denda_maks_rupiah']):,})".replace(",", ".")
        ancaman = f"{r['pidana_berlaku']} {r['bentuk_ancaman']} {denda}" if r["pidana_berlaku"] else denda
        text = (f"Ancaman pidana yang berlaku sejak 2 Januari 2026 untuk UU {r['uu']} {label} "
                f"({r['pelanggaran']}): {ancaman}. Dasar: {r['dasar_berlaku']}. "
                f"Rumusan asli 2009: {r['ancaman_asli_2009']}.")
        if r["pasal"] in {"302", "305"}:
            # Ringkasan kolom catatan; teks lengkapnya berisi instruksi verifikasi dan melebihi 128 token.
            text += " Catatan: pasal ini diubah UU 6/2023 (Cipta Kerja); rumusan perbuatan masih versi 2009."
        chunk_id = make_chunk_id("sanksi2026", r["pasal"], ayat)
        if token_count(text, tokenizer) > MAX_TOKENS:
            raise ValueError(f"Kutipan {chunk_id} melebihi {MAX_TOKENS} token.")
        halaman = int(r["halaman_uu1_2026"])
        documents.append(Document(page_content=text, metadata={
            "chunk_id": chunk_id, "uu": r["uu"], "versi_uu": r["versi_data"], "pasal": r["pasal"], "ayat": ayat,
            "angka": None, "bagian": "sanksi2026", "dasar": r["dasar_berlaku"], "halaman_pdf": halaman,
            "title": f"Ancaman 2026 untuk UU {r['uu']}, {label} ({r['dasar_berlaku']}, hlm. {halaman})",
            "source_url": f"UU Nomor 1 Tahun 2026.pdf#page={halaman}"}))
    return documents


def build_pidana2026_chunks(path: Path, tokenizer) -> list:
    """Pasal II UU 1/2026 (+ Penjelasannya) dari markdown yang dibersihkan manual.

    Baris pertama wajib 'terverifikasi: true'; selain itu dikembalikan [] supaya teks yang belum
    dicocokkan pemilik ke PDF tidak sampai ke jawaban. Format: '## Pasal II' / '## Penjelasan Pasal II',
    '### Ayat (n)', lalu '<!-- hlm. N -->' untuk halaman PDF, lalu teks ayat.
    """
    lines = [line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines()]
    if not lines or lines[0] != "terverifikasi: true":
        return []
    units, bagian, cur = [], "batang_tubuh", None
    for line in lines[1:]:
        if line.startswith("## "):
            bagian, cur = ("penjelasan" if "Penjelasan" in line else "batang_tubuh"), None
        elif m := re.match(r"^### Ayat \((\d+)\)$", line):
            cur = {"pasal": "II", "ayat": m.group(1), "bagian": bagian, "halaman_pdf": None, "parts": []}
            units.append(cur)
        elif m := re.match(r"^<!-- hlm\. (\d+) -->$", line):
            cur["halaman_pdf"] = int(m.group(1))
        elif line and cur is not None:
            cur["parts"].append(line)
    hasil = []
    for u in units:
        u["text"] = _gabung(u.pop("parts"))
        if u["bagian"] == "penjelasan":
            u["text"] = CUKUP_JELAS_RE.sub("", u["text"]).strip()
        if u["text"]:
            hasil.append(u)
    return unit_documents(hasil, tokenizer, id_prefix="pidana2026", uu="1/2026", versi_uu="1/2026",
                          pdf_name="UU Nomor 1 Tahun 2026.pdf")


def _label(unit: dict) -> str:
    """'Pasal 291 ayat (1)', 'Pasal 1 angka 8', atau 'Pasal 57'."""
    if unit.get("angka"):
        return f"Pasal {unit['pasal']} angka {unit['angka']}"
    if unit.get("ayat"):
        return f"Pasal {unit['pasal']} ayat ({unit['ayat']})"
    return f"Pasal {unit['pasal']}"


def unit_documents(units: list[dict], tokenizer, *, id_prefix: str, uu: str, versi_uu: str,
                   pdf_name: str) -> list:
    """Ubah unit pasal/ayat menjadi Document ber-prefix konteks; unit > 128 token dipecah menjadi /bagian-N."""
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    from .embeddings import MAX_TOKENS, token_count

    documents = []
    for u in units:
        penjelasan = u.get("bagian") == "penjelasan"
        awalan = "Penjelasan " if penjelasan else ""
        prefix = f"{awalan}UU {uu} {_label(u)}: "
        base_id = make_chunk_id(id_prefix, u["pasal"], u.get("ayat"), angka=u.get("angka"),
                                bagian=u.get("bagian", "batang_tubuh"))
        metadata = {"uu": uu, "versi_uu": versi_uu, "bab": u.get("bab"), "bab_judul": u.get("bab_judul"),
                    "bagian_bab": u.get("bagian_bab"),
                    "paragraf": u.get("paragraf"), "pasal": u["pasal"], "ayat": u.get("ayat"),
                    "angka": u.get("angka"), "bagian": u.get("bagian", "batang_tubuh"),
                    "halaman_pdf": u["halaman_pdf"],
                    "title": f"{awalan}UU {uu}, {_label(u)}, hlm. {u['halaman_pdf']}",
                    "source_url": f"{pdf_name}#page={u['halaman_pdf']}"}
        pieces = [u["text"]]
        if token_count(prefix + u["text"], tokenizer) > MAX_TOKENS:
            # Splitter menghitung tanpa token khusus; -2 sebagai cadangan sambungan prefix.
            budget = MAX_TOKENS - token_count(prefix, tokenizer) - 2
            total = token_count(u["text"], tokenizer)
            # Pecah seimbang: pecahan ekor yang sangat pendek hanya berisi kata kunci dan mendominasi pencarian.
            size = min(budget, -(-total // -(-total // budget)) + 8)
            splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
                tokenizer, chunk_size=size, chunk_overlap=0)
            pieces = splitter.split_text(u["text"])
        for i, piece in enumerate(pieces, 1):
            chunk_id = f"{base_id}/bagian-{i}" if len(pieces) > 1 else base_id
            text = prefix + piece
            if token_count(text, tokenizer) > MAX_TOKENS:
                raise ValueError(f"Kutipan {chunk_id} melebihi {MAX_TOKENS} token.")
            documents.append(Document(page_content=text, metadata={"chunk_id": chunk_id, **metadata}))
    ids = [d.metadata["chunk_id"] for d in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("chunk_id duplikat.")
    return documents


def build_chunks(pdf: Path, tokenizer) -> list:
    """PDF UU 22/2009 → Document per pasal/ayat (batang tubuh) dan per ayat Penjelasan yang bermakna.

    UU 1/2026 jangan diparse dengan fungsi ini (OCR kotor, pasal bernomor Romawi):
    pakai data/processed/uu1_2026_pasal_II.md yang dibersihkan manual.
    """
    body, penjelasan = split_batang_tubuh_penjelasan(page_lines(extract_pages(pdf)))
    units = [{**u, "bagian": "batang_tubuh"} for u in parse_batang_tubuh(body)]
    units += [{**u, "bagian": "penjelasan"} for u in parse_penjelasan(penjelasan)]
    return unit_documents(units, tokenizer, id_prefix="llaj", uu="22/2009", versi_uu="22/2009-asli",
                          pdf_name=Path(pdf).name)


def save_chunks(documents, path: Path) -> None:
    """Tulis kutipan ke JSONL {chunk_id, text, metadata} untuk inspeksi (deliverable contoh chunk)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for d in documents:
            f.write(json.dumps({"chunk_id": d.metadata["chunk_id"], "text": d.page_content,
                                "metadata": d.metadata}, ensure_ascii=False) + "\n")


def build_corpus(settings, tokenizer) -> list:
    """Seluruh korpus RAG: UU 22/2009 + Pasal II UU 1/2026 + ancaman 2026, dua terakhir hanya yang terverifikasi."""
    import csv

    with settings.sanksi_csv.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    documents = (build_chunks(settings.uu22_pdf, tokenizer) + build_pidana2026_chunks(PASAL_II_MD, tokenizer)
                 + build_sanksi_chunks(rows))
    ids = [d.metadata["chunk_id"] for d in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("chunk_id duplikat di korpus.")
    return documents
