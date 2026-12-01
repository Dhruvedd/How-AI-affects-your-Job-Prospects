"""Load and clean the Global AI Layoffs & Job Market dataset.

If KAGGLE_USERNAME and KAGGLE_KEY are set (as environment variables, in a
local .env file, or in Streamlit Cloud secrets), the latest version of the
dataset is downloaded from Kaggle. Otherwise, or if the download fails, the
snapshot bundled in ./data is used so the app always runs.
"""

import os
import tempfile
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()  # reads a local .env file if one exists; never committed

KAGGLE_DATASET = "belbino/global-ai-layoffs-and-job-market-2020-present"
BUNDLED_DIR = Path(__file__).parent / "data"
DOWNLOAD_DIR = Path(tempfile.gettempdir()) / "ai_job_prospects_data"

# layoffs.fyi truncates some long labels with an ellipsis; restore them.
LABEL_FIXES = {
    "Transportat…": "Transportation",
    "Infrastructu…": "Infrastructure",
    "Manufactur…": "Manufacturing",
    "United Kingdo…": "United Kingdom",
}


def _kaggle_credentials_present() -> bool:
    return bool(os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"))


def _download_from_kaggle() -> Path | None:
    """Download the dataset with the Kaggle API. Returns the folder or None."""
    if not _kaggle_credentials_present():
        return None
    try:
        # Imported lazily: the kaggle package tries to authenticate on import.
        from kaggle.api.kaggle_api_extended import KaggleApi

        api = KaggleApi()
        api.authenticate()  # reads KAGGLE_USERNAME / KAGGLE_KEY from the env
        DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        api.dataset_download_files(KAGGLE_DATASET, path=str(DOWNLOAD_DIR), unzip=True, quiet=True)
        if (DOWNLOAD_DIR / "layoffs_events.csv").exists():
            return DOWNLOAD_DIR
    except Exception as exc:  # network, auth, or API errors -> fall back
        print(f"[data_loader] Kaggle download failed, using bundled data: {exc}")
    return None


def get_data_dir() -> tuple[Path, str]:
    """Return (folder with the CSVs, human-readable source label)."""
    downloaded = _download_from_kaggle()
    if downloaded:
        return downloaded, "Kaggle API (latest version)"
    return BUNDLED_DIR, "bundled snapshot (data/ folder)"


def load_layoffs(data_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(data_dir / "layoffs_events.csv")
    df["industry"] = df["industry"].replace(LABEL_FIXES).fillna("Other")
    df["country"] = df["country"].replace(LABEL_FIXES)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["layoff_count"] = pd.to_numeric(df["layoff_count"], errors="coerce")
    df["is_ai_company"] = df["is_ai_company"].astype(str).str.lower().eq("true")
    return df.dropna(subset=["date"])


def load_us_labor(data_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(data_dir / "us_labor_indicators.csv", parse_dates=["date"])
    # Mixed weekly/monthly rows: keep one value per month.
    return df.set_index("date").resample("MS").last().reset_index()
