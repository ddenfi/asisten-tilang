"""Tahap 4: chunk ancaman 2026 (CSV) dan Pasal II UU 1/2026 hanya masuk korpus setelah diverifikasi pemilik."""
import csv

import pytest

from asisten_tilang.config import ROOT
from asisten_tilang.embeddings import get_tokenizer
from asisten_tilang.ingestion import PASAL_II_MD, build_pidana2026_chunks, build_sanksi_chunks

with (ROOT / "data/sanksi/sanksi_llaj.csv").open(encoding="utf-8-sig", newline="") as f:
    ROWS = list(csv.DictReader(f))
ROW = next(r for r in ROWS if r["id"] == "S032")


@pytest.fixture(scope="module")
def tokenizer():
    return get_tokenizer()


def test_sanksi_verified_row_becomes_chunk():
    [c] = build_sanksi_chunks([{**ROW, "terverifikasi": "true"}])
    assert c.metadata["chunk_id"] == "sanksi2026/pasal-291/ayat-1"
    assert (c.metadata["uu"], c.metadata["pasal"], c.metadata["ayat"], c.metadata["bagian"]) == (
        "22/2009", "291", "1", "sanksi2026")
    assert c.metadata["halaman_pdf"] == 117 and c.metadata["dasar"] == "UU 1/2026 Lampiran No. 67"
    assert c.page_content.startswith("Ancaman pidana yang berlaku sejak 2 Januari 2026 untuk UU 22/2009 Pasal 291 ayat (1)")
    assert "denda paling banyak Rp250.000" in c.page_content and "kurungan 1 bulan" in c.page_content


def test_sanksi_pasal_tanpa_ayat():
    row = next(r for r in ROWS if r["id"] == "S014")
    [c] = build_sanksi_chunks([{**row, "terverifikasi": "true"}])
    assert c.metadata["chunk_id"] == "sanksi2026/pasal-281" and c.metadata["ayat"] is None


def test_sanksi_unverified_and_dihapus_skipped():
    assert build_sanksi_chunks([{**ROW, "terverifikasi": "false"},
                                {**ROW, "terverifikasi": "true", "bentuk_ancaman": "dihapus"}]) == []


def test_sanksi_semua_baris_muat_token_dan_penjara_disebut():
    chunks = build_sanksi_chunks([{**r, "terverifikasi": "true"} for r in ROWS])
    assert len(chunks) == sum(r["bentuk_ancaman"] != "dihapus" for r in ROWS)
    s001 = next(c for c in chunks if c.metadata["chunk_id"] == "sanksi2026/pasal-273/ayat-1")
    assert "penjara 6 bulan atau denda paling banyak kategori II (Rp10.000.000)" in s001.page_content


def test_pidana2026_gate(tmp_path, tokenizer):
    md = "## Pasal II\n### Ayat (1)\n<!-- hlm. 3 -->\nTeks ayat satu.\n"
    (tmp_path / "a.md").write_text("terverifikasi: false\n" + md, encoding="utf-8")
    (tmp_path / "b.md").write_text("terverifikasi: true\n" + md, encoding="utf-8")
    assert build_pidana2026_chunks(tmp_path / "a.md", tokenizer) == []
    [c] = build_pidana2026_chunks(tmp_path / "b.md", tokenizer)
    assert c.metadata["chunk_id"] == "pidana2026/pasal-II/ayat-1" and c.metadata["halaman_pdf"] == 3
    assert c.page_content == "UU 1/2026 Pasal II ayat (1): Teks ayat satu."
    assert (c.metadata["uu"], c.metadata["pasal"], c.metadata["bagian"]) == ("1/2026", "II", "batang_tubuh")


def test_pidana2026_penjelasan(tmp_path, tokenizer):
    md = ("terverifikasi: true\n## Penjelasan Pasal II\n### Ayat (1)\n<!-- hlm. 54 -->\nCukup jelas.\n"
          "### Ayat (4)\n<!-- hlm. 54 -->\nKetentuan ini dimaksudkan untuk mengecualikan.\n")
    (tmp_path / "c.md").write_text(md, encoding="utf-8")
    [c] = build_pidana2026_chunks(tmp_path / "c.md", tokenizer)
    assert c.metadata["chunk_id"] == "pidana2026/penjelasan/pasal-II/ayat-4"
    assert c.page_content.startswith("Penjelasan UU 1/2026 Pasal II ayat (4): ")


def test_pasal_ii_md_terkunci_sampai_diverifikasi(tokenizer):
    assert PASAL_II_MD.is_file()
    if PASAL_II_MD.read_text(encoding="utf-8").startswith("terverifikasi: false"):
        assert build_pidana2026_chunks(PASAL_II_MD, tokenizer) == []
    else:
        ids = {c.metadata["chunk_id"] for c in build_pidana2026_chunks(PASAL_II_MD, tokenizer)}
        assert {"pidana2026/pasal-II/ayat-3", "pidana2026/pasal-II/ayat-4"} <= ids
