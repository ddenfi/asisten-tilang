"""Tahap 10: evaluasi offline (Recall@k). Tambah --live untuk sitasi valid, sitasi tepat, dan abstain.

Jalankan: python scripts/evaluate.py [--live] [--k 5]
Tulis hasil ke reports/evaluation/hasil_<tanggal>.json.
"""
import argparse


def ref_dari_metadata(metadata: dict) -> str:
    """Ubah metadata kutipan menjadi format expected_refs: '22/2009:291:1' atau '22/2009:57'."""
    ref = f"{metadata['uu']}:{metadata['pasal']}"
    return f"{ref}:{metadata['ayat']}" if metadata.get("ayat") else ref


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="panggil OpenRouter untuk metrik abstain & sitasi")
    parser.add_argument("--k", type=int, default=5)
    parser.parse_args()
    raise NotImplementedError("Tahap 10")


if __name__ == "__main__":
    main()
