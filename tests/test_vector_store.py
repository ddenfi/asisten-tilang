"""Tahap 5: indeks Qdrant in-memory dan validasi host Qdrant Cloud."""
import pytest
from langchain_core.documents import Document

from asisten_tilang.embeddings import get_embeddings, get_tokenizer
from asisten_tilang.vector_store import create_cloud_store, create_vector_store, index_documents


def test_index_count_equals_chunks():
    docs = [Document(page_content=f"UU 22/2009 Pasal {i}: teks", metadata={"chunk_id": f"llaj/pasal-{i}"})
            for i in (1, 2, 3)]
    store = create_vector_store(get_embeddings())
    try:
        assert index_documents(store, docs, get_tokenizer()) == 3
    finally:
        store.client.close()


def test_cloud_store_rejects_non_qdrant_host():
    with pytest.raises(ValueError):
        create_cloud_store("http://evil.example", "k", None, [])


def test_hybrid_store_index_retrieve_and_get_by_ids():
    from asisten_tilang.retrieval import get_by_ids, retrieve
    from asisten_tilang.vector_store import create_hybrid_store, get_sparse_embeddings

    docs = [Document(page_content=t, metadata={"chunk_id": f"llaj/pasal-{i}"}) for i, t in enumerate([
        "UU 22/2009 Pasal 0: pengemudi wajib membawa Surat Izin Mengemudi.",
        "UU 22/2009 Pasal 1: helm standar nasional Indonesia wajib dipakai.",
        "UU 22/2009 Pasal 2: jalan umum dikelompokkan menurut fungsi."])]
    tokenizer = get_tokenizer()
    store = create_hybrid_store(get_embeddings(), get_sparse_embeddings())
    try:
        assert index_documents(store, docs, tokenizer) == 3
        assert retrieve("helm", store, tokenizer, k=1)[0].metadata["chunk_id"] == "llaj/pasal-1"
        assert get_by_ids(store, ["llaj/pasal-2"])[0].page_content.endswith("menurut fungsi.")
    finally:
        store.client.close()
