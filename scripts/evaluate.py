"""Tahap 10: evaluasi offline (Recall@k). Tambah --live untuk sitasi valid, sitasi tepat, dan abstain.

Jalankan: python scripts/evaluate.py [--live] [--k 5]
Tulis hasil ke reports/evaluation/hasil_<tanggal>.json.
"""
import argparse


def ref_dari_metadata(metadata: dict) -> str | None:
    """Ubah metadata kutipan menjadi format expected_refs: '22/2009:291:1', '22/2009:1:8', atau '22/2009:57'.

    Kutipan Penjelasan → None: yang dihitung adalah pasal yang menjawab, bukan penjelasannya.
    """
    if metadata.get("bagian") == "penjelasan":
        return None
    ref = f"{metadata['uu']}:{metadata['pasal']}"
    slot = metadata.get("ayat") or metadata.get("angka")
    return f"{ref}:{slot}" if slot else ref


def recall_hit(refs: list[str | None], expected: list[str]) -> bool:
    """Hit bila minimal satu expected_refs muncul di rujukan top-k."""
    return bool(set(refs) & set(expected))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="panggil OpenRouter untuk metrik abstain & sitasi")
    parser.add_argument("--k", type=int, default=5)
    parser.parse_args()
    raise NotImplementedError("Tahap 10")


if __name__ == "__main__":
    main()
