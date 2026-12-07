"""Tahap 3. Hapus pytest.skip di tiap test begitu fungsinya diimplementasikan."""
import pytest

from asisten_tilang.ingestion import make_chunk_id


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
