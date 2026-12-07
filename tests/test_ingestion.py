"""Tahap 3. Hapus pytest.skip di tiap test begitu fungsinya diimplementasikan."""
import pytest

from asisten_tilang.ingestion import (UU22_PDF, clean_text, extract_pages, make_chunk_id, page_lines,
                                      split_batang_tubuh_penjelasan)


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


def test_pasal_291_ayat_1_mentions_helm():
    pytest.skip("Tahap 3: kutipan llaj/pasal-291/ayat-1 ada dan menyebut helm")


def test_batang_tubuh_has_326_pasal():
    pytest.skip("Tahap 3: jumlah pasal unik di batang tubuh UU 22/2009 = 326")
