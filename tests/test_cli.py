"""MP4 Tahap 3: `ask` mencetak top-k sebelum jawaban; tanpa OPENROUTER_API_KEY tidak ada panggilan LLM."""
import pytest
from langchain_core.documents import Document

from asisten_tilang import cli
from asisten_tilang.embeddings import get_embeddings, get_tokenizer
from asisten_tilang.schemas import Answer
from asisten_tilang.vector_store import create_hybrid_store, get_sparse_embeddings, index_documents

HELM = "llaj/pasal-106/ayat-8"


@pytest.fixture
def store(monkeypatch):
    docs = [Document(page_content=t, metadata={"chunk_id": cid, "title": cid}) for cid, t in [
        (HELM, "UU 22/2009 Pasal 106 ayat (8): pengemudi dan penumpang sepeda motor wajib memakai helm."),
        ("llaj/pasal-77/ayat-1", "UU 22/2009 Pasal 77 ayat (1): pengemudi wajib memiliki Surat Izin Mengemudi.")]]
    s = create_hybrid_store(get_embeddings(), get_sparse_embeddings())
    index_documents(s, docs, get_tokenizer())
    monkeypatch.setattr(cli, "open_store", lambda settings, tokenizer: s)
    monkeypatch.setenv("OPENROUTER_API_KEY", "")
    monkeypatch.setenv("QDRANT_HOST", "")
    yield s
    s.client.close()


def test_ask_tanpa_key_hanya_top_k(store, capsys):
    cli.main(["ask", "Apakah penumpang motor wajib helm?", "--k", "1"])
    out = capsys.readouterr().out
    assert HELM in out and "LLM tidak aktif" in out
    assert '"status"' not in out


def test_ask_cetak_top_k_sebelum_jawaban(store, capsys, monkeypatch):
    monkeypatch.setattr(cli, "make_generate", lambda settings: lambda q, docs: Answer(
        status="answered", answer="Wajib.", citation_ids=[HELM]))
    cli.main(["ask", "Apakah penumpang motor wajib helm?", "--k", "1"])
    out = capsys.readouterr().out
    assert out.index(HELM) < out.index('"status"')
    assert '"answered"' in out
