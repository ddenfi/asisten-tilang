"""Tahap 5: baca dan validasi .env. Pola mengikuti main() di example-asisten-hr/frontend/hr_policy.py."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_LIVE = ("QDRANT_HOST", "QDRANT_API_KEY", "LLM_MODEL", "OPENROUTER_API_KEY")


@dataclass(frozen=True)
class Settings:
    pdfs: list[Path]
    sanksi_csv: Path
    sanksi_strict: bool
    llm_model: str
    openrouter_api_key: str
    qdrant_host: str
    qdrant_api_key: str
    collection_prefix: str
    max_llm_calls: int
    run_live: bool


def load_settings(*, require_live: bool = True) -> Settings:
    """Baca .env dari folder proyek, resolve path relatif, dan sebutkan variabel yang kosong.

    TODO Tahap 5:
    - load_dotenv(ROOT / ".env", override=False)
    - pecah TILANG_PDFS dengan "|", resolve relatif ke ROOT, pastikan file ada
    - kalau require_live, pastikan semua REQUIRED_LIVE terisi dan RUN_LIVE=true
    - jangan pernah print nilai key, cukup nama variabelnya
    """
    raise NotImplementedError("Tahap 5")
