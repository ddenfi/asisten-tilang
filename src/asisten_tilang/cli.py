"""MP4: satu entrypoint untuk container dan run lokal.

    python -m asisten_tilang.cli ui | ask "<pertanyaan>" [--k 5] | eval [--k 5] | build-index

Store: QDRANT_HOST terisi = Qdrant Cloud (alur MP3), kosong = index lokal ROOT/index (dibangun build-index).
Tanpa OPENROUTER_API_KEY: retrieval-only, LLM tidak dipanggil. Nilai key tidak pernah dicetak.
"""
import argparse
import json
import os
import sys

from .config import ROOT, load_settings

LOCAL_INDEX = ROOT / "index"
LLM_MATI = "LLM tidak aktif, isi OPENROUTER_API_KEY untuk jawaban. Berikut kutipan hasil pencarian."


def open_store(settings, tokenizer):
    """Pemanggil menutup store.client."""
    from .embeddings import get_embeddings
    from .vector_store import create_cloud_store, get_sparse_embeddings, index_documents, open_local_store

    if settings.qdrant_host:
        from .ingestion import build_corpus

        documents = build_corpus(settings, tokenizer)
        store = create_cloud_store(settings.qdrant_host, settings.qdrant_api_key, get_embeddings(), documents,
                                   prefix=settings.collection_prefix, sparse_embeddings=get_sparse_embeddings())
        try:
            index_documents(store, documents, tokenizer, reuse_complete=True)
        except Exception:
            store.client.close()
            raise
        return store
    store = open_local_store(LOCAL_INDEX, get_embeddings(), get_sparse_embeddings())
    if not store.client.count(store.collection_name).count:  # tanpa ini semua soal abstain diam-diam
        store.client.close()
        raise SystemExit("Index lokal kosong. Jalankan: python -m asisten_tilang.cli build-index")
    return store


def make_generate(settings):
    """None bila OPENROUTER_API_KEY kosong (mode retrieval-only)."""
    if not settings.openrouter_api_key:
        return None
    from .generation import build_chain, make_generator

    return make_generator(build_chain(settings.llm_model, settings.openrouter_api_key, max_tokens=2048),
                          max_calls=settings.max_llm_calls)


def build_index(settings, tokenizer):
    from .embeddings import get_embeddings
    from .ingestion import build_corpus
    from .vector_store import get_sparse_embeddings, index_documents, open_local_store

    store = open_local_store(LOCAL_INDEX, get_embeddings(), get_sparse_embeddings())
    try:
        count = index_documents(store, build_corpus(settings, tokenizer), tokenizer, reuse_complete=True)
    finally:
        store.client.close()
    print(f"Index lokal siap: {count} point di {LOCAL_INDEX}")


def ask(settings, tokenizer, question, k):
    """Top-k dicetak dulu (hasil antara), baru LLM dipanggil."""
    from .pipeline import ask as rag_ask
    from .retrieval import retrieve_with_scores

    store = open_store(settings, tokenizer)
    try:
        print(f"Pertanyaan: {question}\nTop-{k} kutipan:")
        for doc, skor in retrieve_with_scores(question, store, tokenizer, k):
            print(f"  {skor:.3f}  {doc.metadata['chunk_id']:<42} {doc.page_content[:120]}", flush=True)
        generate = make_generate(settings)
        if generate is None:
            print(LLM_MATI)
            return
        result = rag_ask(question, store, tokenizer, generate, k=k)
        print(json.dumps({key: result[key] for key in ("status", "answer", "citation_ids")},
                         ensure_ascii=False, indent=2))
    finally:
        store.client.close()


def evaluate(settings, tokenizer, k):
    """Recall@k terhadap store aktif (di container: index yang ikut di image). Tidak menulis file."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from evaluate import REGRESSION, jalankan_soal, summarize

    items = [json.loads(line) for line in REGRESSION.read_text(encoding="utf-8").splitlines() if line.strip()]
    store = open_store(settings, tokenizer)
    try:
        rows = [jalankan_soal(item, store, tokenizer, k) for item in items]
    finally:
        store.client.close()
    for r in rows:
        print(f"{r['id']:<5} {r['tipe_tes']:<15} recall={r['recall_hit']}  top={r['top_ids'][:3]}")
    recall = summarize(rows)["recall"]
    print(f"\nRecall@{k}: {recall['benar']}/{recall['total']}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="asisten_tilang.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("ui", help="Gradio di GRADIO_SERVER_NAME:7860")
    p_ask = sub.add_parser("ask", help="cetak top-k lalu jawaban JSON")
    p_ask.add_argument("question")
    p_ask.add_argument("--k", type=int, default=5)
    p_eval = sub.add_parser("eval", help="Recall@k dari data/evaluation/regression.jsonl")
    p_eval.add_argument("--k", type=int, default=5)
    sub.add_parser("build-index", help="bangun index lokal (dipakai Dockerfile)")
    args = parser.parse_args(argv)

    # Setel sebelum mengimpor SDK agar tracing dan telemetri opsional tetap nonaktif.
    os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false",
                      GRADIO_ANALYTICS_ENABLED="False", HF_HUB_DISABLE_TELEMETRY="1")
    if args.command == "ui":
        from frontend.tilang import main as ui_main

        return ui_main()
    from .embeddings import get_tokenizer

    settings, tokenizer = load_settings(require_live=False), get_tokenizer()
    if args.command == "build-index":
        build_index(settings, tokenizer)
    elif args.command == "ask":
        ask(settings, tokenizer, args.question, args.k)
    else:
        evaluate(settings, tokenizer, args.k)


if __name__ == "__main__":
    main()
