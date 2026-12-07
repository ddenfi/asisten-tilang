"""Tahap 7: salin retrieve() dan retrieve_with_scores() dari tutor, lalu tambah get_by_ids()."""


def get_by_ids(store, chunk_ids: list[str]) -> list:
    """Ambil kutipan tertentu dari Qdrant berdasarkan chunk_id, tanpa pencarian semantik.

    Dipakai notebook demo untuk menampilkan chunk tertentu (misal pasal yang diharapkan).
    TODO Tahap 7: ubah chunk_id → uuid5(NAMESPACE_URL, chunk_id) seperti index_documents(),
    lalu store.client.retrieve(collection_name, ids, with_payload=True).
    Kembalikan sebagai LangChain Document. Laporkan ID yang tidak ditemukan, jangan diam.
    """
    raise NotImplementedError("Tahap 7")


def lookup_pasal(store, pasal: str, uu: str = "22/2009") -> list:
    """Opsional (di luar cakupan brief): ambil semua ayat dari satu pasal dengan filter payload Qdrant."""
    raise NotImplementedError("opsional")
