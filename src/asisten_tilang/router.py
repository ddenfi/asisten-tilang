"""Opsional (di luar cakupan brief): tentukan jalur jawaban, 'sanksi' (CSV lokal) atau 'rag' (Qdrant + OpenRouter)."""
import re
from typing import Literal

from .sanksi import Sanksi, match_pelanggaran

PEMICU_SANKSI = re.compile(
    r"\b(?:denda\w*|sanksi|tilang|ditilang|hukuman|dihukum|kurungan|dipenjara|bayar berapa)\b", re.I)


def route(question: str, rows: list[Sanksi]) -> tuple[Literal["sanksi", "rag"], list[Sanksi]]:
    """'sanksi' hanya jika ada kata pemicu DAN minimal satu pelanggaran cocok di CSV.

    Selain itu 'rag', termasuk pertanyaan bersanksi yang pelanggarannya belum ada di CSV.
    TODO opsional.
    """
    raise NotImplementedError("opsional")
