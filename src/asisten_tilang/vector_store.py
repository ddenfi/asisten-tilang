"""Tahap 5: koleksi Qdrant in-memory (latihan) dan Qdrant Cloud (live).

Disalin dari example-asisten-hr/src/asisten_hr/vector_store.py:
- create_vector_store() dan index_documents() tanpa perubahan
- create_hr_vector_store() menjadi create_cloud_store() dengan parameter prefix (default "tilang_")
- create_hybrid_store() dan get_sparse_embeddings() (BM25 Qdrant, fusi di Qdrant): dense saja melewatkan
  T06 (Recall@5 4/6 → 5/6 dengan hybrid, lihat docs/recall_retrieval.md). create_cloud_store()
  membuat koleksi hybrid bila sparse_embeddings diberikan.
"""
from hashlib import sha256
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, uuid5

from .embeddings import DIMENSIONS, MODEL_NAME, check_tokens

COLLECTION = "tilang_latihan"
HYBRID_COLLECTION = "tilang_latihan_hybrid"
SPARSE_MODEL = "Qdrant/bm25"


def create_vector_store(embeddings):
    """Buat koleksi latihan di memori yang hilang saat proses Python berhenti."""
    from langchain_qdrant import QdrantVectorStore
    from qdrant_client import QdrantClient, models

    client = QdrantClient(":memory:")
    client.create_collection(collection_name=COLLECTION, vectors_config=models.VectorParams(
        size=DIMENSIONS, distance=models.Distance.COSINE))
    return QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)


def get_sparse_embeddings():
    """BM25 tanpa stemmer: fastembed tidak punya stemmer Indonesia, stemmer Inggris merusak kata Indonesia."""
    from langchain_qdrant import FastEmbedSparse

    return FastEmbedSparse(model_name=SPARSE_MODEL, disable_stemmer=True)


def _hybrid_store(client, collection, embeddings, sparse_embeddings, *, create=True):
    """Satu point per kutipan, dua vektor bernama (dense, sparse); Qdrant yang menggabungkan peringkat."""
    from langchain_qdrant import QdrantVectorStore, RetrievalMode
    from qdrant_client import models

    if create:
        client.create_collection(
            collection_name=collection,
            vectors_config={"dense": models.VectorParams(size=DIMENSIONS, distance=models.Distance.COSINE)},
            sparse_vectors_config={"sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)})
    return QdrantVectorStore(client=client, collection_name=collection, embedding=embeddings,
                             sparse_embedding=sparse_embeddings, retrieval_mode=RetrievalMode.HYBRID,
                             vector_name="dense", sparse_vector_name="sparse")


def create_hybrid_store(embeddings, sparse_embeddings):
    """Koleksi hybrid (dense + BM25) di memori. Pemanggil menutup client."""
    from qdrant_client import QdrantClient

    client = QdrantClient(":memory:")
    try:
        return _hybrid_store(client, HYBRID_COLLECTION, embeddings, sparse_embeddings)
    except Exception:
        client.close()
        raise


def open_local_store(path, embeddings, sparse_embeddings):
    """MP4: koleksi hybrid on-disk (dibangun saat docker build, ikut di image). Pemanggil menutup client.

    shortcut: nama koleksi tidak terikat hash korpus; korpus berubah dengan jumlah chunk sama tidak
    terdeteksi oleh reuse_complete. Hapus folder index lalu build-index ulang kalau korpus diubah.
    """
    from qdrant_client import QdrantClient

    client = QdrantClient(path=str(path))
    try:
        return _hybrid_store(client, HYBRID_COLLECTION, embeddings, sparse_embeddings,
                             create=not client.collection_exists(HYBRID_COLLECTION))
    except Exception:
        client.close()
        raise


def create_cloud_store(host, api_key, embeddings, documents, *, prefix="tilang_", sparse_embeddings=None):
    """Siapkan koleksi Qdrant Cloud untuk korpus UU. Pemanggil menutup client."""
    from langchain_qdrant import QdrantVectorStore
    from qdrant_client import QdrantClient, models
    from qdrant_client.http.exceptions import UnexpectedResponse

    host = host.strip().rstrip("/")
    if host and "://" not in host:
        host = "https://" + host
    parsed = urlsplit(host)
    # Pastikan API key hanya dikirim ke endpoint HTTPS Qdrant Cloud.
    if (parsed.scheme != "https" or not parsed.hostname
            or not parsed.hostname.endswith(".cloud.qdrant.io")
            or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment):
        raise ValueError("QDRANT_HOST harus berupa endpoint HTTPS Qdrant Cloud.")

    # Nama model embedding dan isi kutipan menentukan koleksi yang digunakan.
    digest = sha256(MODEL_NAME.encode())
    if sparse_embeddings is not None:  # koleksi hybrid punya skema lain, jadi namanya juga lain
        digest.update(SPARSE_MODEL.encode())
    for document in documents:
        digest.update(document.model_dump_json().encode())
    collection = prefix + digest.hexdigest()
    client = QdrantClient(url=host, api_key=api_key, timeout=15)
    try:
        if not client.collection_exists(collection):
            try:
                if sparse_embeddings is not None:
                    _hybrid_store(client, collection, embeddings, sparse_embeddings)
                else:
                    client.create_collection(collection, models.VectorParams(
                        size=DIMENSIONS, distance=models.Distance.COSINE))
            except UnexpectedResponse:
                if not client.collection_exists(collection):
                    raise
        # Qdrant Cloud menolak filter pada field tanpa index; retrieval memfilter metadata.bagian. Idempoten.
        client.create_payload_index(collection, field_name="metadata.bagian",
                                    field_schema=models.PayloadSchemaType.KEYWORD, wait=True)
        if sparse_embeddings is not None:
            return _hybrid_store(client, collection, embeddings, sparse_embeddings, create=False)
        return QdrantVectorStore(client=client, collection_name=collection, embedding=embeddings)
    except Exception:
        client.close()
        raise


def index_documents(store, documents, tokenizer, *, reuse_complete=False):
    """Indeks kutipan dengan ID stabil. Pakai ulang hanya koleksi yang namanya terikat ke isi korpus."""
    if not documents:
        raise ValueError("No documents to index.")
    ids = [d.metadata["chunk_id"] for d in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate passage IDs.")
    for document in documents:
        check_tokens(document.page_content, tokenizer)
    collection = getattr(store, "collection_name", COLLECTION)
    if reuse_complete and store.client.count(collection_name=collection, exact=True).count == len(documents):
        return len(documents)
    # Ubah ID kutipan menjadi UUID yang sama setiap kali agar pengindeksan ulang tidak menduplikasi data.
    point_ids = [str(uuid5(NAMESPACE_URL, passage_id)) for passage_id in ids]
    store.add_documents(documents, ids=point_ids)
    count = store.client.count(collection_name=collection, exact=True).count
    if count != len(documents):
        raise ValueError("Unexpected index size; create a fresh collection for a changed corpus.")
    return count
