"""Tahap 7: latihan retrieval dengan Qdrant in-memory, tanpa akun cloud dan tanpa LLM.

Jalankan dari folder asisten-tilang: python scripts/try_retrieval.py [--k 5] [--dense]
Membangun korpus, menyimpan data/processed/chunks.jsonl, lalu mencetak top-k tiap soal regression.jsonl
beserta tanda apakah expected_refs ditemukan, dan ringkasan Recall@k.
Bawaan: hybrid (dense + BM25). --dense untuk pembanding dense saja.
"""
import argparse
import json

from asisten_tilang.config import ROOT, load_settings
from asisten_tilang.embeddings import get_embeddings, get_tokenizer
from asisten_tilang.ingestion import build_corpus, save_chunks
from asisten_tilang.retrieval import retrieve_with_scores
from asisten_tilang.vector_store import create_hybrid_store, create_vector_store, get_sparse_embeddings, index_documents
from evaluate import recall_hit, ref_dari_metadata  # folder scripts/ ada di sys.path saat dijalankan

REGRESSION = ROOT / "data/evaluation/regression.jsonl"
PERTANYAAN = [
    "Apakah penumpang motor wajib pakai helm?",
    "Apa yang dimaksud dengan kendaraan bermotor?",
    "Kapan lampu utama sepeda motor wajib dinyalakan?",
    "Apa sanksi menerobos lampu merah?",
    "Isi pasal 281 apa?",  # sengaja: dense embedding biasanya lemah di angka, catat di hasil eval kalau gagal
]


def cetak_hasil(hasil) -> list[str | None]:
    refs = []
    for doc, skor in hasil:
        refs.append(ref_dari_metadata(doc.metadata))
        print(f"  {skor:.3f}  {doc.metadata['chunk_id']:<42} {doc.page_content[:120]}")
    return refs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--dense", action="store_true", help="dense saja (pembanding), tanpa BM25")
    args = parser.parse_args()
    k = args.k
    mode = "dense" if args.dense else "hybrid"

    tokenizer = get_tokenizer()
    documents = build_corpus(load_settings(require_live=False), tokenizer)
    save_chunks(documents, ROOT / "data/processed/chunks.jsonl")
    print(f"Korpus: {len(documents)} kutipan → data/processed/chunks.jsonl")

    store = (create_vector_store(get_embeddings()) if args.dense
             else create_hybrid_store(get_embeddings(), get_sparse_embeddings()))
    try:
        print(f"Mode: {mode} | terindeks: {index_documents(store, documents, tokenizer)} point\n")
        hits = []
        for line in REGRESSION.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            print(f"[{item['id']}] ({item['tipe_tes']}) {item['question']}")
            refs = cetak_hasil(retrieve_with_scores(item["question"], store, tokenizer, k=k))
            if item["answerable"]:
                hit = recall_hit(refs, item["expected_refs"])
                hits.append((item["id"], hit))
                print(f"  → expected {item['expected_refs']}: {'HIT' if hit else 'MISS'}")
            print()
        print(f"Recall@{k} ({mode}): {sum(h for _, h in hits)}/{len(hits)} "
              f"(miss: {[i for i, h in hits if not h] or '-'})\n")

        print("Pertanyaan latihan:")
        for question in PERTANYAAN:
            print(f"- {question}")
            cetak_hasil(retrieve_with_scores(question, store, tokenizer, k=k))
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
