"""Opsional (di luar cakupan brief): jalankan dengan `python -m frontend.tilang` dari folder asisten-tilang.

Pola sama dengan example-asisten-hr/frontend/hr_policy.py:
answer_question() memilih jalur, format_error() menerjemahkan error ke pesan pengguna, main() merangkai semuanya.
"""

CONTOH_PERTANYAAN = [
    "Apakah penumpang motor juga wajib pakai helm?",
    "Berapa denda maksimal kalau ga pakai helm dan ga bawa SIM?",
    "Sejak KUHP baru, pelanggar lalu lintas masih bisa dikurung?",
]


def answer_question(question, *, rag, store, sanksi_rows):
    """route() → 'sanksi': hitung dari CSV, ambil teks pasal via get_by_ids(), kembalikan
    {'mode': 'sanksi_lookup', 'status': 'answered', 'answer': ..., 'citations': [...], 'evidence': [...]}.
    route() → 'rag': kembalikan rag(question).

    TODO opsional.
    """
    raise NotImplementedError("opsional")


def format_error(error) -> str:
    """Salin format_hr_error() dari tutor, ganti pesan yang menyebut HR."""
    raise NotImplementedError("opsional")


def main():
    """TODO opsional:
    1. settings = config.load_settings()
    2. matikan telemetri seperti tutor (LANGSMITH_TRACING, GRADIO_ANALYTICS_ENABLED, HF_HUB_DISABLE_TELEMETRY)
    3. chunks = build_chunks(settings.pdfs, tokenizer)
    4. store = create_cloud_store(...); index_documents(..., reuse_complete=True); print nama koleksi
    5. sanksi_rows = load_sanksi(settings.sanksi_csv, strict=settings.sanksi_strict)
    6. build_app(...) lalu launch(server_name="127.0.0.1", share=False)
    7. finally: store.client.close()
    """
    raise NotImplementedError("opsional")


if __name__ == "__main__":
    main()
