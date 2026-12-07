"""UI Gradio minimal (opsional): tampilan jawaban, pesan error, dan perakitan app tanpa layanan live."""
from langchain_core.documents import Document

from asisten_tilang.generation import GenerationBudgetExceeded
from asisten_tilang.retrieval import QuestionInputError
from frontend.app import build_app, render_result
from frontend.tilang import format_error

META = {"chunk_id": "llaj/pasal-291/ayat-1", "title": "UU 22/2009, Pasal 291 ayat (1), hlm. 133"}
HASIL = {"mode": "live", "status": "answered", "answer": "Denda *paling banyak* Rp250.000.",
         "citation_ids": ["llaj/pasal-291/ayat-1"], "citations": [META],
         "evidence": [Document(page_content="UU 22/2009 Pasal 291 ayat (1): ... helm ...", metadata=META)]}


def test_render_result_escapes_answer_and_shows_sources():
    out = render_result(HASIL)
    assert "\\*paling banyak\\*" in out  # teks model tampil apa adanya, bukan markdown
    assert "Sumber jawaban" in out and "Pasal 291 ayat \\(1\\), hlm\\. 133" in out
    assert "<details>" in out and "llaj/pasal\\-291/ayat\\-1" in out


def test_format_error_messages():
    assert "lebih singkat" in format_error(QuestionInputError("x"))
    assert "Jatah" in format_error(GenerationBudgetExceeded("x"))
    assert "Jawaban belum bisa ditampilkan" in format_error(RuntimeError("detail rahasia"))
    assert "detail rahasia" not in format_error(RuntimeError("detail rahasia"))


def test_build_app_tanpa_layanan_live():
    insufficient = {**HASIL, "status": "insufficient_evidence", "citation_ids": [], "citations": []}
    app = build_app(lambda q: insufficient, title="Asisten Tilang", examples=["Apakah helm wajib?"],
                    insufficient_message="Tidak dapat ditentukan.", format_error=format_error)
    assert app.title == "Asisten Tilang"
