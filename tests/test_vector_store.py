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
