"""Tahap 10: metrik per soal dan ringkasan evaluasi."""
from langchain_core.documents import Document

from scripts.evaluate import evaluate_row, jalankan_soal, summarize

T02 = {"id": "T02", "question": "Berapa denda maksimal kalau ga pakai helm?", "tipe_tes": "parafrase", "answerable": True, "expected_refs": ["22/2009:291:1"]}
T10 = {"id": "T10", "tipe_tes": "tidak_didukung", "answerable": False, "expected_refs": []}
META_291_1 = {"chunk_id": "llaj/pasal-291/ayat-1", "uu": "22/2009", "pasal": "291", "ayat": "1",
              "angka": None, "bagian": "batang_tubuh"}
DOC = Document(page_content="UU 22/2009 Pasal 291 ayat (1): ...", metadata=META_291_1)


def test_live_row_records_error():
    r = evaluate_row(T02, [], RuntimeError("429"))
    assert r["error"] == "429" and r["sitasi_valid"] is False


def test_abstain_benar():
    r = evaluate_row(T10, [], {"status": "insufficient_evidence", "citation_ids": [], "citations": []})
    assert r["abstain_benar"] is True and r["recall_hit"] is None


def test_offline_row_only_recall():
    r = evaluate_row(T02, [DOC], None)
    assert r["recall_hit"] is True and r["top_ids"] == ["llaj/pasal-291/ayat-1"] and "status" not in r


def test_sitasi_tepat():
    ok = evaluate_row(T02, [DOC], {"status": "answered", "citation_ids": ["llaj/pasal-291/ayat-1"],
                                   "citations": [META_291_1]})
    assert ok["sitasi_valid"] is True and ok["sitasi_tepat"] is True
    abstain = evaluate_row(T02, [DOC], {"status": "insufficient_evidence", "citation_ids": [], "citations": []})
    assert abstain["sitasi_tepat"] is False


def test_summarize_counts_invalid_citation_but_skips_network_error():
    rows = [evaluate_row(T02, [DOC], {"status": "answered", "citation_ids": ["llaj/pasal-291/ayat-1"],
                                      "citations": [META_291_1]}),
            evaluate_row(T02, [], ValueError("Invalid answer or citation IDs.")),
            evaluate_row(T02, [], RuntimeError("429")),
            evaluate_row(T10, [], {"status": "insufficient_evidence", "citation_ids": [], "citations": []})]
    s = summarize(rows)
    assert s["recall"] == {"benar": 1, "total": 3}
    assert s["sitasi_valid"] == {"benar": 2, "total": 3}
    assert s["sitasi_tepat"] == {"benar": 1, "total": 1}
    assert s["abstain_benar"] == {"benar": 1, "total": 1}
    assert s["error"] == 1


def test_live_qdrant_timeout_recorded_not_raised(monkeypatch):
    import asisten_tilang.retrieval as retrieval

    def timeout(*a, **k):
        raise TimeoutError("qdrant timeout")

    monkeypatch.setattr(retrieval, "retrieve", timeout)
    r = jalankan_soal(T02, None, None, 5, generate=lambda q, d: None)
    assert r["error"] == "qdrant timeout" and r["gagal_validasi"] is False
    assert r["recall_hit"] is None  # pencarian gagal: bukan MISS
