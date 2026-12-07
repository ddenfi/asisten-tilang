"""Tahap 7: retrieval, get_by_ids, dan pemetaan metadata ke expected_refs."""
import pytest
from langchain_core.documents import Document

from asisten_tilang.embeddings import get_embeddings, get_tokenizer
from asisten_tilang.retrieval import QuestionInputError, get_by_ids, retrieve
from asisten_tilang.vector_store import create_vector_store, index_documents
from scripts.evaluate import recall_hit, ref_dari_metadata


@pytest.fixture(scope="module")
def tokenizer():
    return get_tokenizer()


@pytest.fixture(scope="module")
def store(tokenizer):
    docs = [Document(page_content=f"UU 22/2009 Pasal {i}: teks pasal {i}", metadata={"chunk_id": f"llaj/pasal-{i}"})
            for i in (1, 2, 3)]
    s = create_vector_store(get_embeddings())
    index_documents(s, docs, tokenizer)
    yield s
    s.client.close()


def test_ref_dari_metadata():
    assert ref_dari_metadata({"uu": "22/2009", "pasal": "1", "ayat": None, "angka": "8",
                              "bagian": "batang_tubuh"}) == "22/2009:1:8"
    assert ref_dari_metadata({"uu": "22/2009", "pasal": "57", "ayat": None, "angka": None,
                              "bagian": "batang_tubuh"}) == "22/2009:57"
    assert ref_dari_metadata({"uu": "22/2009", "pasal": "291", "ayat": "1", "bagian": "sanksi2026"}) == "22/2009:291:1"
    assert ref_dari_metadata({"uu": "22/2009", "pasal": "106", "ayat": "1", "bagian": "penjelasan"}) is None


def test_recall_hit_any():
    assert recall_hit(["22/2009:57:2", None], ["22/2009:57:2", "22/2009:106:8"])
    assert not recall_hit([None], ["22/2009:85:2"])


def test_retrieve_rejects_long_question(store, tokenizer):
    with pytest.raises(QuestionInputError):
        retrieve("helm " * 200, store, tokenizer)
    with pytest.raises(QuestionInputError):
        retrieve("   ", store, tokenizer)


def test_retrieve_returns_documents(store, tokenizer):
    assert [d.metadata["chunk_id"] for d in retrieve("teks pasal 2", store, tokenizer, k=1)] == ["llaj/pasal-2"]


def test_get_by_ids_keeps_order(store):
    assert [d.metadata["chunk_id"] for d in get_by_ids(store, ["llaj/pasal-3", "llaj/pasal-1"])] == [
        "llaj/pasal-3", "llaj/pasal-1"]


def test_get_by_ids_reports_missing(store):
    with pytest.raises(KeyError, match="llaj/pasal-9999"):
        get_by_ids(store, ["llaj/pasal-9999"])
