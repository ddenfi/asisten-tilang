"""Tahap 8: uji OpenRouter dengan satu kutipan fiktif, lalu satu soal sungguhan lewat Qdrant in-memory.

Pola 'Uji OpenRouter Tahap 4' dari docs/hr_implementation_guide.md tutor.
Jalankan dari folder asisten-tilang: python scripts/try_generation.py
Butuh LLM_MODEL, OPENROUTER_API_KEY, dan RUN_LIVE=true di .env (Qdrant Cloud tidak dipakai).
Harapan uji fiktif: status answered, jawaban menyebut Ruang Melati, citation_ids ['uji/1'].
"""
from langchain_core.documents import Document

from asisten_tilang.config import load_settings
from asisten_tilang.embeddings import get_embeddings, get_tokenizer
from asisten_tilang.generation import build_chain, make_generator
from asisten_tilang.ingestion import build_corpus
from asisten_tilang.pipeline import ask
from asisten_tilang.schemas import validate_answer
from asisten_tilang.vector_store import create_hybrid_store, get_sparse_embeddings, index_documents

SOAL = "Apakah penumpang sepeda motor juga wajib memakai helm?"  # T01


def main() -> None:
    settings = load_settings(require_live=False)
    kosong = [name for name, value in (("LLM_MODEL", settings.llm_model),
                                       ("OPENROUTER_API_KEY", settings.openrouter_api_key)) if not value]
    if kosong or not settings.run_live:
        raise SystemExit(f"Isi {', '.join(kosong) or 'RUN_LIVE=true'} di .env dulu.")
    generate = make_generator(build_chain(settings.llm_model, settings.openrouter_api_key, max_tokens=2048),
                              max_calls=2)

    evidence = [Document(page_content="Pelatihan karyawan berlangsung di Ruang Melati.",
                         metadata={"chunk_id": "uji/1"})]
    answer = validate_answer(generate("Di mana pelatihan karyawan berlangsung?", evidence), evidence)
    print("Uji fiktif:", answer["status"], "|", answer["answer"], "|", answer["citation_ids"])

    tokenizer = get_tokenizer()
    store = create_hybrid_store(get_embeddings(), get_sparse_embeddings())
    try:
        index_documents(store, build_corpus(settings, tokenizer), tokenizer)
        result = ask(SOAL, store, tokenizer, generate, k=5)
        print(f"\n{SOAL}\nKutipan: {[d.metadata['chunk_id'] for d in result['evidence']]}")
        print(f"{result['status']} | {result['answer']}")
        for c in result["citations"]:
            print(f"  - {c['title']}")
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
