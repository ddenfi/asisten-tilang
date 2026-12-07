"""Tahap 5: config.load_settings() membaca .env tanpa mencetak nilai key."""
import pytest

from asisten_tilang.config import load_settings


def test_load_settings_offline(monkeypatch):
    monkeypatch.setenv("UU22_PDF", "data/raw/UU Nomor 22 Tahun 2009.pdf")
    s = load_settings(require_live=False)
    assert s.uu22_pdf.is_file() and s.uu22_pdf.is_absolute()


def test_load_settings_live_names_missing_vars(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "")
    with pytest.raises(ValueError, match="OPENROUTER_API_KEY"):
        load_settings(require_live=True)


def test_load_settings_missing_pdf(monkeypatch):
    monkeypatch.setenv("UU22_PDF", "data/raw/tidak-ada.pdf")
    with pytest.raises(ValueError, match="UU22_PDF"):
        load_settings(require_live=False)
