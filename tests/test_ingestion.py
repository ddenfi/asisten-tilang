"""Tahap 3. Hapus pytest.skip di tiap test begitu fungsinya diimplementasikan."""
import re

import pytest

from asisten_tilang.embeddings import MAX_TOKENS, get_tokenizer, token_count
from asisten_tilang.ingestion import (UU22_PDF, build_chunks, clean_text, extract_pages, make_chunk_id, page_lines, save_chunks,
                                      parse_batang_tubuh, parse_penjelasan, split_batang_tubuh_penjelasan)


@pytest.fixture(scope="module")
def lines():
    return page_lines(extract_pages(UU22_PDF))


def test_clean_text_removes_page_number_and_continuation():
    raw = "- 133 -\nPasal 292 . . .\n(1) Setiap orang yang"
    assert clean_text(raw).strip() == "(1) Setiap orang yang"


def test_page_lines_strips_and_keeps_page(lines):
    assert (lines[0][0], lines[-1][0]) == (1, 203)
    assert all(text == text.strip() and text for _, text in lines)
    assert any(text == "Pasal 291" for _, text in lines)


def test_split_batang_tubuh_penjelasan_on_real_pdf(lines):
    body, penj = split_batang_tubuh_penjelasan(lines)
    assert body[-1][0] <= 144 and penj[0][0] >= 144
    assert len(body) + len(penj) == len(lines) - 1


def test_extract_pages_rejects_pdf_without_text(tmp_path):
    from pypdf import PdfWriter
    w = PdfWriter(); w.add_blank_page(width=200, height=200)
    path = tmp_path / "kosong.pdf"
    with path.open("wb") as f:
        w.write(f)
    with pytest.raises(ValueError):
        extract_pages(path)


def test_make_chunk_id_formats():
    assert make_chunk_id("llaj", "291", "1") == "llaj/pasal-291/ayat-1"
    assert make_chunk_id("llaj", "1", angka="23") == "llaj/pasal-1/angka-23"
    assert make_chunk_id("llaj", "57") == "llaj/pasal-57"
    assert make_chunk_id("llaj", "106", bagian="penjelasan") == "llaj/penjelasan/pasal-106"




@pytest.fixture(scope="module")
def units(lines):
    return parse_batang_tubuh(split_batang_tubuh_penjelasan(lines)[0])


@pytest.fixture(scope="module")
def penj(lines):
    return parse_penjelasan(split_batang_tubuh_penjelasan(lines)[1])


def test_batang_tubuh_has_326_pasal(units):
    assert len({u["pasal"] for u in units}) == 326


def test_pasal_291_ayat_1_mentions_helm(units):
    u = next(u for u in units if u["pasal"] == "291" and u["ayat"] == "1")
    assert "helm" in u["text"].lower() and u["bab"] == "XX" and u["halaman_pdf"] == 133


def test_pasal_1_angka_8_kendaraan_bermotor(units):
    u = next(u for u in units if u["pasal"] == "1" and u["angka"] == "8")
    assert u["text"].startswith("Kendaraan Bermotor") and u["ayat"] is None


def test_structure_titles_not_in_text(units):
    assert not any(re.search(r"\b(BAB [IVXLC]+|Bagian Ke\w+|Paragraf \d+)\s*$", u["text"]) for u in units)
    # judul dua kata ("Bagian Kedua Belas") diikuti judulnya juga tidak boleh menempel ke ayat sebelumnya
    assert not [u["pasal"] for u in units if re.search(r"\bBagian Ke\w+ Belas\b", u["text"])]


def test_bagian_belas_metadata(units):
    u = next(u for u in units if u["pasal"] == "197")
    assert u["bagian_bab"].startswith("Bagian Kedua Belas")


def test_structure_metadata(units):
    u = next(u for u in units if u["pasal"] == "105")
    assert u["paragraf"] == "Paragraf 1 Ketertiban dan Keselamatan" and u["bagian_bab"] and u["bab"]
    assert next(u for u in units if u["pasal"] == "291")["bab_judul"] == "KETENTUAN PIDANA"


def test_closing_text_not_in_last_pasal(units):
    assert units[-1]["pasal"] == "326" and "Disahkan" not in units[-1]["text"]


def test_cross_reference_not_new_ayat():
    lines = [(1, "Pasal 9"), (1, "(1) Diatur sebagaimana dimaksud pada ayat"), (1, "(2) huruf a."),
             (1, "(2) Ayat dua.")]
    us = parse_batang_tubuh(lines)
    assert [u["ayat"] for u in us] == ["1", "2"] and "ayat (2) huruf a." in us[0]["text"]


def test_penjelasan_drops_cukup_jelas(penj):
    assert penj and not any(u["text"].strip() == "Cukup jelas." for u in penj)
    u = next(u for u in penj if u["pasal"] == "106" and u["ayat"] == "1")
    assert "penuh konsentrasi" in u["text"]
    assert "TAMBAHAN LEMBARAN" not in penj[-1]["text"]


def test_penjelasan_strips_cukup_jelas_fragments(penj):
    u = next(u for u in penj if u["pasal"] == "106" and u["ayat"] == "5")
    assert "Cukup jelas" not in u["text"] and "tanda bukti lain yang sah" in u["text"]


@pytest.fixture(scope="module")
def tokenizer():
    return get_tokenizer()


@pytest.fixture(scope="module")
def chunks(tokenizer):
    return build_chunks(UU22_PDF, tokenizer)


def test_chunk_ids_unique(chunks):
    ids = [c.metadata["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids))
    assert any(i.startswith("llaj/penjelasan/") for i in ids) and "llaj/pasal-1/angka-8" in ids


def test_no_chunk_over_token_budget(chunks, tokenizer):
    assert max(token_count(c.page_content, tokenizer) for c in chunks) <= MAX_TOKENS


def test_prefix_and_291_ayat_1(chunks):
    c = next(c for c in chunks if c.metadata["chunk_id"] == "llaj/pasal-291/ayat-1")
    assert c.page_content.startswith("UU 22/2009 Pasal 291 ayat (1): ") and "helm" in c.page_content.lower()
    assert c.metadata["title"] == "UU 22/2009, Pasal 291 ayat (1), hlm. 133"
    assert c.metadata["source_url"] == "UU Nomor 22 Tahun 2009.pdf#page=133"
    assert (c.metadata["uu"], c.metadata["versi_uu"], c.metadata["bagian"]) == ("22/2009", "22/2009-asli", "batang_tubuh")


def test_prefix_pasal_1_and_penjelasan(chunks):
    by_id = {c.metadata["chunk_id"]: c for c in chunks}
    assert by_id["llaj/pasal-1/angka-8"].page_content.startswith("UU 22/2009 Pasal 1 angka 8: Kendaraan Bermotor")
    penj = next(c for i, c in by_id.items() if i.startswith("llaj/penjelasan/pasal-106/ayat-1"))
    assert penj.page_content.startswith("Penjelasan UU 22/2009 Pasal 106 ayat (1): ")
    assert penj.metadata["bagian"] == "penjelasan"


def test_split_parts_repeat_prefix(chunks):
    parts = [c for c in chunks if "/bagian-" in c.metadata["chunk_id"]]
    assert parts
    assert all(c.page_content.startswith(("UU 22/2009 Pasal", "Penjelasan UU 22/2009 Pasal")) for c in parts)
    ids = {c.metadata["chunk_id"] for c in parts}
    assert all(i[:-1] + "2" in ids for i in ids if i.endswith("/bagian-1"))  # tidak ada pecahan tunggal


def test_no_tiny_split_pieces(chunks, tokenizer):
    """Pecahan ekor yang hanya berisi kata kunci ('dan h. komponen pendukung Kendaraan Bermotor.')
    mendominasi pencarian; pemecahan harus seimbang."""
    bodies = [c.page_content.split(": ", 1)[1] for c in chunks if "/bagian-" in c.metadata["chunk_id"]]
    assert min(token_count(b, tokenizer) for b in bodies) >= 20


def test_no_noise_in_chunks(chunks):
    assert not any(re.search(r"\.\s*\.\s*\.|^-\s*\d+\s*-$", c.page_content, re.M) for c in chunks)


def test_save_chunks_jsonl(chunks, tmp_path):
    import json
    path = tmp_path / "chunks.jsonl"
    save_chunks(chunks[:2], path)
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert [r["chunk_id"] for r in rows] == [c.metadata["chunk_id"] for c in chunks[:2]]
    assert rows[0]["text"] == chunks[0].page_content and rows[0]["metadata"]["uu"] == "22/2009"
