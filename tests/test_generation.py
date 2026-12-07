"""Tahap 8-9: kontrak jawaban, prompt grounding, batas panggilan LLM, dan abstain tanpa LLM."""
import pytest
from langchain_core.documents import Document

from asisten_tilang import pipeline
from asisten_tilang.generation import (PROMPT_SISTEM, GenerationBudgetExceeded, build_context, build_prompt,
                                       make_generator)
from asisten_tilang.pipeline import ask
from asisten_tilang.schemas import validate_answer

DOC = Document(page_content="UU 22/2009 Pasal 291 ayat (1): ... helm ...",
               metadata={"chunk_id": "llaj/pasal-291/ayat-1", "source_url": "UU Nomor 22 Tahun 2009.pdf#page=133"})


def test_validate_answer_rejects_foreign_id():
    with pytest.raises(ValueError):
        validate_answer({"status": "answered", "answer": "x", "citation_ids": ["llaj/pasal-9"]}, [DOC])


def test_validate_answer_returns_citation_metadata():
    r = validate_answer({"status": "answered", "answer": "Rp250.000", "citation_ids": ["llaj/pasal-291/ayat-1"]}, [DOC])
    assert r["citations"] == [DOC.metadata]


def test_validate_answer_rejects_abstain_with_citation():
    with pytest.raises(ValueError):
        validate_answer({"status": "insufficient_evidence", "answer": "x",
                         "citation_ids": ["llaj/pasal-291/ayat-1"]}, [DOC])


def test_ask_empty_retrieval_skips_llm(monkeypatch):
    monkeypatch.setattr(pipeline, "retrieve", lambda *a, **k: [])
    called = []
    r = ask("Siapa Kapolri?", None, None, generate=lambda q, d: called.append(1), k=5)
    assert r["status"] == "insufficient_evidence" and r["citation_ids"] == [] and not called


def test_prompt_has_grounding_sentence():
    assert "Jika konteks tidak cukup, nyatakan bahwa jawaban tidak dapat ditentukan dari dokumen yang tersedia." \
        in PROMPT_SISTEM
    assert "ancaman paling banyak, bukan tarif" in PROMPT_SISTEM
    messages = build_prompt().format_messages(question="q", context="[]")
    assert messages[0].content == PROMPT_SISTEM and "Pertanyaan: q" in messages[1].content


def test_build_context_has_ids():
    assert '"chunk_id": "llaj/pasal-291/ayat-1"' in build_context([DOC])


def test_generator_budget():
    gen = make_generator(type("C", (), {"invoke": lambda s, x: x})(), max_calls=1)
    gen("q", [DOC])
    with pytest.raises(GenerationBudgetExceeded):
        gen("q", [DOC])
