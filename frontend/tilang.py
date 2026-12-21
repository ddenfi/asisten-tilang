"""UI Gradio minimal (opsional, di luar cakupan brief). Jalankan dari folder asisten-tilang:

    python -m frontend.tilang        (atau: python -m asisten_tilang.cli ui)

lalu buka http://127.0.0.1:7860. Pola dari example-asisten-hr/frontend/hr_policy.py: format_error()
menerjemahkan error ke pesan pengguna. main() memakai store dari asisten_tilang.cli (Qdrant Cloud bila
QDRANT_HOST terisi, index lokal bila kosong) dan OpenRouter bila OPENROUTER_API_KEY terisi.
Versi minimal: semua pertanyaan lewat RAG (router dan kalkulator denda tidak dipakai).
"""
import os
from functools import partial

from .app import build_app

CONTOH_PERTANYAAN = [
    "Apakah penumpang motor juga wajib pakai helm?",
    "Berapa denda maksimal kalau ga pakai helm?",
    "SIM itu berlaku berapa lama?",
]


def format_error(error) -> str:
    """Disalin dari format_hr_error() tutor; pesan HR diganti. Pesan error mentah tidak ditampilkan."""
    from logging import getLogger

    from openai import APIConnectionError, APIStatusError, LengthFinishReasonError
    from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

    from asisten_tilang.generation import GenerationBudgetExceeded
    from asisten_tilang.retrieval import QuestionInputError

    if isinstance(error, QuestionInputError):
        return "Masukkan pertanyaan yang lebih singkat, misalnya satu kalimat."
    if isinstance(error, GenerationBudgetExceeded):
        return "Jatah panggilan model untuk sesi ini habis (MAX_LLM_CALLS). Jalankan ulang aplikasi untuk bertanya lagi."
    if isinstance(error, LengthFinishReasonError):
        return "Model berhenti sebelum jawabannya lengkap. Coba ajukan satu pertanyaan yang lebih spesifik."
    if isinstance(error, APIStatusError):
        if error.status_code == 429:
            return "OpenRouter sedang membatasi permintaan (atau kuota harian model gratis habis). Coba lagi nanti."
        if error.status_code in {401, 403}:
            return "OpenRouter menolak akses. Periksa OPENROUTER_API_KEY di .env."
        if error.status_code in {400, 404, 422}:
            return "OpenRouter menolak permintaan. Periksa LLM_MODEL di .env dan pastikan model mendukung JSON Schema."
        return "OpenRouter sedang gagal memproses jawaban. Coba lagi sebentar."
    if isinstance(error, (APIConnectionError, TimeoutError)):
        return "Koneksi ke OpenRouter terputus atau kehabisan waktu. Periksa koneksi lalu coba lagi."
    if isinstance(error, (ResponseHandlingException, UnexpectedResponse)):
        if isinstance(error, UnexpectedResponse) and error.status_code in {401, 403}:
            return "Qdrant Cloud menolak akses. Periksa QDRANT_HOST dan QDRANT_API_KEY di .env."
        return "Pencarian dokumen di Qdrant Cloud gagal. Periksa koneksi dan status cluster lalu coba lagi."
    # Catat hanya jenis error karena pesan lengkap bisa memuat isi permintaan.
    getLogger(__name__).warning("Jawaban tilang gagal (%s)", type(error).__name__)
    return "Jawaban belum bisa ditampilkan. Coba pertanyaan yang lebih spesifik. Jika berulang, lihat jenis error di terminal."


def main():
    """Store dan generator dari asisten_tilang.cli: QDRANT_HOST kosong = index lokal; tanpa key = retrieval-only."""
    from asisten_tilang.cli import LLM_MATI, make_generate, open_store
    from asisten_tilang.config import load_settings

    try:
        settings = load_settings(require_live=False)  # nilai key tidak dicetak
    except ValueError as error:
        raise SystemExit(str(error)) from error
    # Setel sebelum mengimpor SDK agar tracing dan telemetri opsional tetap nonaktif.
    os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false",
                      GRADIO_ANALYTICS_ENABLED="False", HF_HUB_DISABLE_TELEMETRY="1")
    from asisten_tilang.embeddings import get_tokenizer
    from asisten_tilang.pipeline import ask

    tokenizer = get_tokenizer()
    generate = make_generate(settings)
    store = open_store(settings, tokenizer)
    try:
        rag = partial(ask, store=store, tokenizer=tokenizer, generate=generate, k=5)
        if generate is None:  # render_result butuh answer dan citations; tampilkan top-k saja
            retrieval_only = rag
            rag = lambda question: {**retrieval_only(question), "answer": LLM_MATI, "citations": []}  # noqa: E731
        print(f"Store siap: {store.client.count(store.collection_name).count} kutipan, "
              f"LLM {'aktif' if generate else 'tidak aktif (retrieval-only)'}")
        app = build_app(rag, title="Asisten Tilang",
                        description="Tanya isi UU 22/2009 (LLAJ) dan ancaman pidana yang berlaku sejak 2026. "
                        "Jawaban hanya dari kutipan pasal. Ini bukan konsultasi hukum; angka denda adalah "
                        "ancaman maksimal, besaran akhirnya diputus hakim.",
                        examples=CONTOH_PERTANYAAN, format_error=format_error,
                        insufficient_message="Jawaban tidak dapat ditentukan dari dokumen yang tersedia. "
                        "Asisten ini hanya menjawab isi UU lalu lintas berdasarkan kutipan pasal.")
        app.launch(share=False, show_error=False)  # host dari GRADIO_SERVER_NAME (default 127.0.0.1)
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
