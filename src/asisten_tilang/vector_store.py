"""Tahap 5: koleksi Qdrant in-memory (latihan) dan Qdrant Cloud (live).

Salin dari example-asisten-hr/src/asisten_hr/vector_store.py:
- create_vector_store()      → tanpa perubahan
- index_documents()          → tanpa perubahan
- create_hr_vector_store()   → ganti nama jadi create_cloud_store() dan
                               ganti prefix "hr_policy_" dengan parameter prefix (default "tilang_")
- create_hybrid_store(), retrieval_views(), get_sparse_embeddings() → opsional, di luar cakupan brief
"""

COLLECTION = "tilang_latihan"

# TODO Tahap 5.
