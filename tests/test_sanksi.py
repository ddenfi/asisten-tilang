"""Test integritas data (Tahap 4) membaca data/sanksi/sanksi_llaj.csv dan sudah aktif.
Test kalkulator (yang di-skip) opsional, di luar cakupan brief."""
import csv
import re
from pathlib import Path

import pytest

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "sanksi" / "sanksi_llaj.csv"


def _rows():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_csv_ids_and_pasal_ayat_unique():
    rows = _rows()
    assert len({r["id"] for r in rows}) == len(rows)
    assert len({(r["pasal"], r["ayat"]) for r in rows}) == len(rows)


def test_csv_denda_matches_teks():
    kategori = {"I": 1_000_000, "II": 10_000_000, "III": 50_000_000, "IV": 200_000_000,
                "V": 500_000_000, "VI": 2_000_000_000, "VII": 5_000_000_000}
    for r in _rows():
        if r["bentuk_ancaman"] == "dihapus":
            assert int(r["denda_maks_rupiah"]) == 0 and not r["kata_kunci"], r["id"]
            continue
        teks = r["denda_berlaku_teks"]
        if teks.startswith("kategori"):
            assert int(r["denda_maks_rupiah"]) == kategori[teks.split()[1]], r["id"]
        else:
            assert int(teks.replace("Rp", "").replace(".", "")) == int(r["denda_maks_rupiah"]), r["id"]


def test_csv_keywords_overlap_only_where_expected():
    """Satu-satunya tumpang tindih yang disengaja: helm pengemudi (291:1) vs helm penumpang (291:2)."""
    pairs = [(f"{r['pasal']}:{r['ayat']}", k) for r in _rows() for k in r["kata_kunci"].split("|") if k]
    overlap = {(p, q) for p, k in pairs for q, l in pairs
               if p != q and k != l and re.search(rf"\b{re.escape(k)}\b", l)}
    assert overlap <= {("291:1", "291:2")}, overlap


def test_helm_returns_pasal_291_ayat_1_and_250k():
    pytest.skip("opsional: 'ga pakai helm' → Pasal 291 ayat (1), Rp250.000")


def test_penumpang_helm_matches_only_ayat_2():
    pytest.skip("opsional: 'penumpang ga pakai helm' → hanya 291 ayat (2), bukan ayat (1) juga")


def test_two_violations_are_summed_with_note():
    pytest.skip("opsional: 'ga pakai helm dan ga bawa SIM' → 291(1) + 288(2), total Rp500.000, ada CATATAN_PENJUMLAHAN")


def test_penjara_rows_not_used_by_kalkulator():
    pytest.skip("opsional: 'tabrak lari' (312, penjara) tidak dihitung kalkulator, jatuh ke RAG")


def test_unverified_rows_skipped_in_strict_mode():
    pytest.skip("opsional: load_sanksi(strict=True) melewati baris terverifikasi=false")


def test_every_csv_pasal_exists_in_chunks():
    pytest.skip("opsional: setiap Sanksi.chunk_id dan pasal_kewajiban ada di hasil build_chunks()")
