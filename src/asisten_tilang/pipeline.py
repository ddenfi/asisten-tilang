"""Tahap 8: ask() disalin dari example-asisten-hr/src/asisten_hr/pipeline.py.

Alur: retrieve → (kalau kosong: insufficient_evidence tanpa panggil LLM) → generate → validate_answer.
Satu-satunya perubahan: kalimat abstain memakai bunyi brief.
"""
from .retrieval import retrieve
from .schemas import Answer, validate_answer

TIDAK_DAPAT_DITENTUKAN = "Jawaban tidak dapat ditentukan dari dokumen yang tersedia."


def ask(question, store, tokenizer, generate=None, k=3):
    """Cari bukti terlebih dahulu, lalu buat dan validasi jawaban jika generasi aktif."""
    documents = retrieve(question, store, tokenizer, k)
    if generate is None:
        return {"mode": "retrieval_only", "status": "not_generated", "evidence": documents}
    if not documents:
        # Tanpa hasil pencarian, aplikasi bisa menyatakan bukti kurang tanpa panggilan model.
        output = Answer(status="insufficient_evidence", answer=TIDAK_DAPAT_DITENTUKAN, citation_ids=[])
    else:
        output = generate(question.strip(), documents)
    return {"mode": "live", **validate_answer(output, documents), "evidence": documents}
