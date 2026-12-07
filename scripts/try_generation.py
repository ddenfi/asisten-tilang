"""Tahap 8: uji OpenRouter dengan satu soal sungguhan (T01) lewat Qdrant in-memory hybrid.

Pola 'Uji OpenRouter Tahap 4' dari docs/hr_implementation_guide.md tutor. Kutipan fiktif tutor
(pelatihan karyawan) tidak dipakai: prompt tilang benar menolaknya karena di luar UU lalu lintas.
Jalankan dari folder asisten-tilang: python scripts/try_generation.py
Butuh LLM_MODEL, OPENROUTER_API_KEY, dan RUN_LIVE=true di .env (Qdrant Cloud tidak dipakai).
Harapan: status answered, sitasi Pasal 106 ayat (8) UU 22/2009. Satu panggilan LLM.
"""
from asisten_tilang.config import load_settings
from asisten_tilang.embeddings import get_embeddings, get_tokenizer
from asisten_tilang.generation import build_chain, make_generator
from asisten_tilang.ingestion import build_corpus
from asisten_tilang.pipeline import ask
from asisten_tilang.vector_store import create_hybrid_store, get_sparse_embeddings, index_documents

SOAL = "Apakah penumpang sepeda motor juga wajib memakai helm?"  # T01


def main() -> None:
    settings = load_settings(require_live=False)
    kosong = [name for name, value in (("LLM_MODEL", settings.llm_model),
                                       ("OPENROUTER_API_KEY", settings.openrouter_api_key)) if not value]
    if kosong or not settings.run_live:
        raise SystemExit(f"Isi {', '.join(kosong) or 'RUN_LIVE=true'} di .env dulu.")
    generate = make_generator(build_chain(settings.llm_model, settings.openrouter_api_key, max_tokens=2048),
                              max_calls=1)

    tokenizer = get_tokenizer()
    store = create_hybrid_store(get_embeddings(), get_sparse_embeddings())
    try:
        index_documents(store, build_corpus(settings, tokenizer), tokenizer)
        result = ask(SOAL, store, tokenizer, generate, k=5)
        print(f"{SOAL}\nKutipan: {[d.metadata['chunk_id'] for d in result['evidence']]}")
        print(f"{result['status']} | {result['answer']}")
        for c in result["citations"]:
            print(f"  - {c['title']}")
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
