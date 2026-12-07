"""Opsional (di luar cakupan brief). Tanpa Qdrant Cloud dan OpenRouter: rag dan store diganti unittest.mock.Mock."""
import pytest


@pytest.mark.parametrize("question", [
    "Berapa denda kalau ga pakai helm?",
    "Ditilang karena gak pake helm bayar berapa?",
])
def test_sanksi_questions_stay_local(question):
    pytest.skip("opsional: route() == 'sanksi' dan rag tidak dipanggil")


def test_sanksi_keyword_without_csv_match_falls_back_to_rag():
    pytest.skip("opsional: 'Apa sanksi kendaraan tidak uji berkala?' → 'rag' kalau belum ada di CSV")


def test_non_sanksi_question_uses_rag():
    pytest.skip("opsional: 'Apakah penumpang wajib pakai helm?' → 'rag'")
