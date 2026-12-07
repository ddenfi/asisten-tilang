"""Tahap 3. Hapus pytest.skip di tiap test begitu fungsinya diimplementasikan."""
import re

import pytest

from asisten_tilang.ingestion import (UU22_PDF, clean_text, extract_pages, make_chunk_id, page_lines,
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


def test_chunk_ids_unique():
    pytest.skip("Tahap 3: build_chunks() menghasilkan chunk_id unik termasuk bagian Penjelasan")


def test_no_chunk_over_token_budget():
    pytest.skip("Tahap 3: semua kutipan <= embeddings.MAX_TOKENS")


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


def test_structure_metadata(units):
    u = next(u for u in units if u["pasal"] == "105")
    assert u["paragraf"] == "Paragraf 1 Ketertiban dan Keselamatan" and u["bagian_bab"] and u["bab"]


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
