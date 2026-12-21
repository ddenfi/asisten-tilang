"""Tahap 5: baca dan validasi .env. Pola mengikuti main() di example-asisten-hr/frontend/hr_policy.py."""
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_LIVE = ("QDRANT_HOST", "QDRANT_API_KEY", "LLM_MODEL", "OPENROUTER_API_KEY")


@dataclass(frozen=True)
class Settings:
    uu22_pdf: Path
    sanksi_csv: Path
    sanksi_strict: bool
    llm_model: str
    openrouter_api_key: str
    qdrant_host: str
    qdrant_api_key: str
    collection_prefix: str
    max_llm_calls: int
    run_live: bool


def _env(name: str, default: str = "") -> str:
    # `docker run --env-file` tidak membuang tanda kutip seperti python-dotenv.
    return os.getenv(name, default).strip().strip("\"'")


def _path(name: str, default: str) -> Path:
    path = (ROOT / _env(name, default)).resolve()
    if not path.is_file():
        raise ValueError(f"File untuk {name} tidak ditemukan.")
    return path


def load_settings(*, require_live: bool = True) -> Settings:
    """Baca .env dari folder proyek, resolve path relatif, dan sebutkan variabel yang kosong.

    Nilai key tidak pernah dicetak; pesan error hanya menyebut nama variabel.
    """
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env", override=False)
    run_live = _env("RUN_LIVE").lower() == "true"
    if require_live:
        missing = [name for name in REQUIRED_LIVE if not _env(name)]
        if missing:
            raise ValueError("Variabel .env kosong: " + ", ".join(missing))
        if not run_live:
            raise ValueError("Set RUN_LIVE=true di .env untuk memanggil layanan live.")
    return Settings(
        uu22_pdf=_path("UU22_PDF", "data/raw/UU Nomor 22 Tahun 2009.pdf"),
        sanksi_csv=_path("SANKSI_CSV", "data/sanksi/sanksi_llaj.csv"),
        sanksi_strict=_env("SANKSI_STRICT", "true").lower() == "true",
        llm_model=_env("LLM_MODEL"),
        openrouter_api_key=_env("OPENROUTER_API_KEY"),
        qdrant_host=_env("QDRANT_HOST"),
        qdrant_api_key=_env("QDRANT_API_KEY"),
        collection_prefix=_env("QDRANT_COLLECTION_PREFIX", "tilang_"),
        max_llm_calls=int(_env("MAX_LLM_CALLS", "12")),
        run_live=run_live,
    )
