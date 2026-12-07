"""Tahap 7: retrieve() dan retrieve_with_scores() disalin dari tutor, ditambah get_by_ids()."""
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
    return store.similarity_search_with_score(question, k=k)


def retrieve(question, store, tokenizer, k=3):
    """Berikan kutipan ke alur tanya jawab. Skor tersedia lewat retrieve_with_scores."""
    return [document for document, _ in retrieve_with_scores(question, store, tokenizer, k)]


def get_by_ids(store, chunk_ids: list[str]) -> list:
    """Ambil kutipan tertentu dari Qdrant berdasarkan chunk_id, tanpa pencarian semantik.

    Dipakai notebook demo untuk menampilkan chunk tertentu (misal pasal yang diharapkan).
    Urutan hasil mengikuti chunk_ids; ID yang tidak ada dilaporkan lewat KeyError.
    """
    from langchain_core.documents import Document

    point_ids = {str(uuid5(NAMESPACE_URL, chunk_id)): chunk_id for chunk_id in chunk_ids}
    points = store.client.retrieve(store.collection_name, ids=list(point_ids), with_payload=True)
    found = {point_ids[str(p.id)]: p.payload for p in points}
    missing = [chunk_id for chunk_id in chunk_ids if chunk_id not in found]
    if missing:
        raise KeyError("chunk_id tidak ada di indeks: " + ", ".join(missing))
    return [Document(page_content=found[i][store.content_payload_key],
                     metadata=found[i][store.metadata_payload_key]) for i in chunk_ids]


def lookup_pasal(store, pasal: str, uu: str = "22/2009") -> list:
    """Opsional (di luar cakupan brief): ambil semua ayat dari satu pasal dengan filter payload Qdrant."""
    raise NotImplementedError("opsional")
