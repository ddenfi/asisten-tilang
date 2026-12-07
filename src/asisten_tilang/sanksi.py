"""Opsional (di luar cakupan brief): kalkulator ancaman denda dari data/sanksi/sanksi_llaj.csv. Tidak memanggil LLM atau Qdrant."""
from dataclasses import dataclass
from pathlib import Path

KOLOM_WAJIB = {
    "id", "uu", "pasal", "ayat", "kategori_uu", "pelanggaran", "kata_kunci", "jenis_kendaraan",
    "pasal_kewajiban", "ancaman_asli_2009", "pidana_berlaku", "bentuk_ancaman", "denda_berlaku_teks",
    "denda_maks_rupiah", "dasar_berlaku", "halaman_uu22", "halaman_uu1_2026", "versi_data",
    "terverifikasi", "catatan",
}

CATATAN_MAKSIMAL = ("Angka di atas adalah ancaman denda paling banyak, bukan tarif tetap. "
                    "Besaran akhirnya diputus hakim.")
CATATAN_PENJUMLAHAN = ("Total adalah penjumlahan ancaman maksimal per pasal, "
                       "bukan perhitungan hukum untuk beberapa pelanggaran sekaligus.")
CATATAN_2026 = ("Sejak 2 Januari 2026, UU 1/2026 tentang Penyesuaian Pidana menghapus ancaman kurungan "
                "untuk pasal-pasal ini, sehingga yang tersisa hanya denda (Lampiran No. 67).")


@dataclass(frozen=True)
class Sanksi:
    id: str
    uu: str
    pasal: str
    ayat: str
    kategori_uu: str
    pelanggaran: str
    kata_kunci: tuple[str, ...]
    jenis_kendaraan: str
    pasal_kewajiban: tuple[str, ...]
    ancaman_asli_2009: str
    pidana_berlaku: str          # kosong = hanya denda
    bentuk_ancaman: str          # tunggal / atau / dan/atau
    denda_berlaku_teks: str
    denda_maks_rupiah: int
    dasar_berlaku: str
    halaman_uu22: str
    halaman_uu1_2026: str
    versi_data: str
    terverifikasi: bool
    catatan: str

    @property
    def untuk_kalkulator(self) -> bool:
        """Hanya denda tunggal yang punya kata kunci. Pasal berancaman penjara dijawab lewat RAG."""
        return bool(self.kata_kunci) and not self.pidana_berlaku and self.bentuk_ancaman == "tunggal"

    @property
    def chunk_id(self) -> str:
        """ID kutipan pasal sanksi, harus sama dengan skema di ingestion.make_chunk_id()."""
        return f"llaj/pasal-{self.pasal}" + (f"/ayat-{self.ayat}" if self.ayat else "")


def load_sanksi(path: Path, *, strict: bool = True) -> list[Sanksi]:
    """Baca CSV (encoding utf-8-sig), validasi KOLOM_WAJIB, parse kata_kunci & pasal_kewajiban (pisah '|').

    TODO opsional. Kalau strict=True, baris terverifikasi=false tidak ikut dimuat (catat id-nya di log),
    supaya aplikasi tetap jalan selama kamu memverifikasi bertahap.
    """
    raise NotImplementedError("opsional")


def match_pelanggaran(question: str, rows: list[Sanksi]) -> list[Sanksi]:
    """Cari baris yang kata_kunci-nya muncul di pertanyaan (case-insensitive, batas kata).

    TODO opsional:
    - hanya baris dengan untuk_kalkulator == True
    - cocokkan frasa terpanjang dulu, lalu tandai rentang teks yang sudah cocok supaya tidak dipakai lagi:
      'penumpang ga pakai helm' → 291 ayat (2) saja, bukan 291 ayat (1) juga
    - satu baris hanya muncul sekali walau beberapa kata kuncinya cocok
    """
    raise NotImplementedError("opsional")


def hitung_ancaman(rows: list[Sanksi]) -> dict:
    """Kembalikan {'rincian': [...], 'total_denda_maks': int, 'jumlah_pelanggaran': int}."""
    raise NotImplementedError("opsional")


def format_jawaban(hasil: dict) -> str:
    """Susun teks jawaban: rincian per pasal (sebut dasar_berlaku), total (kalau > 1), CATATAN_MAKSIMAL,
    CATATAN_PENJUMLAHAN (kalau > 1), CATATAN_2026. Format rupiah: Rp250.000."""
    raise NotImplementedError("opsional")
