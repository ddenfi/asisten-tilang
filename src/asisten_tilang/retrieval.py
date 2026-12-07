"""Tahap 7: retrieve() dan retrieve_with_scores() disalin dari tutor, ditambah get_by_ids().

Perubahan dari tutor: chunk sanksi2026 tidak ikut bersaing di pencarian (tanpa ini chunk itu merebut
slot top-k dari pasal yang dirujuknya, T06 jatuh ke peringkat 6). Chunk itu dilampirkan tepat setelah
pasal UU 22/2009 yang terambil, sehingga LLM selalu melihat ancaman 2026 bersama rumusan pasalnya.
"""
from uuid import NAMESPACE_URL, uuid5

from .embeddings import check_tokens


class QuestionInputError(ValueError):
    """The question is missing or exceeds the retrieval input budget."""


def retrieve_with_scores(question, store, tokenizer, k=3):
    """Ambil hingga k kutipan terdekat untuk pertanyaan yang lolos batas masukan."""
    question = question.strip()
    if not question or len(question) > 1000:
        raise QuestionInputError("Enter a nonempty question of at most 1,000 characters.")
    if type(k) is not int or not 1 <= k <= 12:
        raise ValueError("k must be an integer between 1 and 12.")
    try:
        check_tokens(question, tokenizer)
    except ValueError as error:
        raise QuestionInputError(str(error)) from error
    from qdrant_client import models

    tanpa_sanksi = models.Filter(must_not=[models.FieldCondition(
        key=f"{store.metadata_payload_key}.bagian", match=models.MatchValue(value=SANKSI))])
    return _lampirkan_sanksi2026(store, store.similarity_search_with_score(question, k=k, filter=tanpa_sanksi))


SANKSI = "sanksi2026"


def _lampirkan_sanksi2026(store, hasil):
    """Sisipkan chunk sanksi2026 milik pasal/ayat UU 22/2009 yang terambil, dengan skor pasal induknya."""
    from .ingestion import make_chunk_id

    induk = {}
    for doc, skor in hasil:
        m = doc.metadata
        if m.get("uu") == "22/2009" and m.get("bagian") == "batang_tubuh" and m.get("pasal") and not m.get("angka"):
            induk.setdefault(make_chunk_id(SANKSI, m["pasal"], m.get("ayat")), doc.metadata["chunk_id"])
    ada = _ambil(store, list(induk)) if induk else {}
    keluaran, sudah = [], set()
    for doc, skor in hasil:
        keluaran.append((doc, skor))
        for sid, parent in induk.items():
            if parent == doc.metadata["chunk_id"] and sid in ada and sid not in sudah:
                keluaran.append((ada[sid], skor))
                sudah.add(sid)
    return keluaran


def _ambil(store, chunk_ids):
    """chunk_id → Document untuk ID yang ada di indeks; ID yang tidak ada dilewati."""
    from langchain_core.documents import Document

    point_ids = {str(uuid5(NAMESPACE_URL, chunk_id)): chunk_id for chunk_id in chunk_ids}
    points = store.client.retrieve(store.collection_name, ids=list(point_ids), with_payload=True)
    return {point_ids[str(p.id)]: Document(page_content=p.payload[store.content_payload_key],
                                           metadata=p.payload[store.metadata_payload_key]) for p in points}


def retrieve(question, store, tokenizer, k=3):
    """Berikan kutipan ke alur tanya jawab. Skor tersedia lewat retrieve_with_scores."""
    return [document for document, _ in retrieve_with_scores(question, store, tokenizer, k)]


def get_by_ids(store, chunk_ids: list[str]) -> list:
    """Ambil kutipan tertentu dari Qdrant berdasarkan chunk_id, tanpa pencarian semantik.

    Dipakai notebook demo untuk menampilkan chunk tertentu (misal pasal yang diharapkan).
    Urutan hasil mengikuti chunk_ids; ID yang tidak ada dilaporkan lewat KeyError.
    """
    found = _ambil(store, chunk_ids)
    missing = [chunk_id for chunk_id in chunk_ids if chunk_id not in found]
    if missing:
        raise KeyError("chunk_id tidak ada di indeks: " + ", ".join(missing))
    return [found[i] for i in chunk_ids]


def lookup_pasal(store, pasal: str, uu: str = "22/2009") -> list:
    """Opsional (di luar cakupan brief): ambil semua ayat dari satu pasal dengan filter payload Qdrant."""
    raise NotImplementedError("opsional")
