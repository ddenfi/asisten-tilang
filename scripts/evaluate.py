"""Tahap 10: evaluasi offline (Recall@k). Tambah --live untuk sitasi valid, sitasi tepat, dan abstain.

Jalankan: python scripts/evaluate.py [--live] [--k 5]
Tulis hasil ke reports/evaluation/hasil_<tanggal>[_live].json.
"""
import argparse
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGRESSION = ROOT / "data/evaluation/regression.jsonl"


def ref_dari_metadata(metadata: dict) -> str | None:
    """Ubah metadata kutipan menjadi format expected_refs: '22/2009:291:1', '22/2009:1:8', atau '22/2009:57'.

    Kutipan Penjelasan → None: yang dihitung adalah pasal yang menjawab, bukan penjelasannya.
    """
    if metadata.get("bagian") == "penjelasan":
        return None
    ref = f"{metadata['uu']}:{metadata['pasal']}"
    slot = metadata.get("ayat") or metadata.get("angka")
    return f"{ref}:{slot}" if slot else ref


def recall_hit(refs: list[str | None], expected: list[str]) -> bool:
    """Hit bila minimal satu expected_refs muncul di rujukan top-k."""
    return bool(set(refs) & set(expected))


def evaluate_row(item: dict, retrieved: list, result) -> dict:
    """Metrik satu soal. result: None (offline), dict hasil ask(), atau Exception dari panggilan live.

    ValueError = jawaban gagal validate_answer (sitasi tidak valid, tetap dihitung);
    exception lain (429, budget, jaringan) = error, tidak dihitung di metrik jawaban.
    """
    row = {"id": item["id"], "tipe_tes": item["tipe_tes"], "answerable": item["answerable"],
           "top_ids": [d.metadata["chunk_id"] for d in retrieved],
           "recall_hit": recall_hit([ref_dari_metadata(d.metadata) for d in retrieved], item["expected_refs"])
           if item["answerable"] else None}
    if result is None:
        return row
    if isinstance(result, Exception):
        return {**row, "status": None, "sitasi_valid": False, "sitasi_tepat": None, "abstain_benar": None,
                "error": str(result), "gagal_validasi": isinstance(result, ValueError)}
    cited = [ref_dari_metadata(c) for c in result["citations"]]
    return {**row, "status": result["status"], "answer": result.get("answer"),
            "citation_ids": result["citation_ids"], "sitasi_valid": True,
            "sitasi_tepat": recall_hit(cited, item["expected_refs"]) if item["answerable"] else None,
            "abstain_benar": result["status"] == "insufficient_evidence" if not item["answerable"] else None,
            "error": None, "gagal_validasi": False}


def summarize(rows: list[dict]) -> dict:
    """Hitung benar/total per metrik; baris error jaringan/budget tidak masuk pembagi metrik jawaban."""
    def hitung(key, rows_):
        nilai = [r[key] for r in rows_ if r.get(key) is not None]
        return {"benar": sum(nilai), "total": len(nilai)}

    live = [r for r in rows if "status" in r]
    tanpa_error = [r for r in live if not r["error"]]
    return {"recall": hitung("recall_hit", rows),
            "sitasi_valid": hitung("sitasi_valid", [r for r in live if not r["error"] or r["gagal_validasi"]]),
            "sitasi_tepat": hitung("sitasi_tepat", tanpa_error),
            "abstain_benar": hitung("abstain_benar", tanpa_error),
            "error": sum(bool(r["error"]) and not r["gagal_validasi"] for r in live)}


def jalankan_soal(item: dict, store, tokenizer, k: int, generate=None) -> dict:
    """Satu soal. Live: error Qdrant/OpenRouter dicatat di baris soal itu, soal lain tetap jalan."""
    from asisten_tilang.pipeline import ask
    from asisten_tilang.retrieval import retrieve

    retrieved, result = None, None
    try:
        retrieved = retrieve(item["question"], store, tokenizer, k)
        if generate:
            result = ask(item["question"], store, tokenizer, generate, k=k)
    except Exception as error:
        if generate is None:  # offline (in-memory): error = bug, jangan disembunyikan
            raise
        result = error
    row = evaluate_row(item, retrieved or [], result)
    return row if retrieved is not None else {**row, "recall_hit": None}  # pencarian gagal: bukan MISS


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="panggil OpenRouter untuk metrik abstain & sitasi")
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()

    from asisten_tilang.config import load_settings
    from asisten_tilang.embeddings import get_embeddings, get_tokenizer
    from asisten_tilang.generation import build_chain, make_generator
    from asisten_tilang.ingestion import build_corpus
    from asisten_tilang.vector_store import (create_cloud_store, create_hybrid_store, get_sparse_embeddings,
                                             index_documents)

    settings = load_settings(require_live=args.live)
    tokenizer = get_tokenizer()
    documents = build_corpus(settings, tokenizer)
    items = [json.loads(line) for line in REGRESSION.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.live:
        store = create_cloud_store(settings.qdrant_host, settings.qdrant_api_key, get_embeddings(), documents,
                                   prefix=settings.collection_prefix,
                                   sparse_embeddings=get_sparse_embeddings())
        generate = make_generator(build_chain(settings.llm_model, settings.openrouter_api_key, max_tokens=2048),
                                  max_calls=settings.max_llm_calls)
    else:
        store, generate = create_hybrid_store(get_embeddings(), get_sparse_embeddings()), None
    try:
        index_documents(store, documents, tokenizer, reuse_complete=args.live)
        rows = [jalankan_soal(item, store, tokenizer, args.k, generate) for item in items]
    finally:
        store.client.close()

    summary = summarize(rows)
    out = ROOT / f"reports/evaluation/hasil_{date.today()}{'_live' if args.live else ''}.json"
    out.write_text(json.dumps({"k": args.k, "mode": "hybrid", "live": args.live, "korpus": len(documents), "summary": summary,
                               "rows": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'Soal':<5} {'Tipe':<15} {'Recall':<7} {'Status':<22} {'Sitasi tepat':<13} Abstain")
    for r in rows:
        print(f"{r['id']:<5} {r['tipe_tes']:<15} {str(r['recall_hit']):<7} {str(r.get('status') or r.get('error')):<22} "
              f"{str(r.get('sitasi_tepat')):<13} {r.get('abstain_benar')}")
    print("\nRingkasan:", json.dumps(summary, ensure_ascii=False))
    print(f"Tersimpan: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
