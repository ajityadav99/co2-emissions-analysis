"""Download Our World in Data's CO2 and greenhouse-gas dataset.

The file is updated by OWID about once a year, so no checksum is pinned;
the download is size-checked and the columns we need are validated instead.

Run:  python -m src.download_data
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
DATA_PATH = RAW / "owid-co2-data.csv"
REQUIRED = {"country", "year", "iso_code", "population", "gdp", "co2", "co2_per_capita",
            "coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2",
            "other_industry_co2", "cumulative_co2"}


def main() -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    if not DATA_PATH.exists():
        print(f"Downloading {URL}")
        urllib.request.urlretrieve(URL, DATA_PATH)
    if DATA_PATH.stat().st_size < 5_000_000:
        raise RuntimeError("Downloaded file is unexpectedly small; check the URL.")
    cols = set(pd.read_csv(DATA_PATH, nrows=0).columns)
    missing = REQUIRED - cols
    if missing:
        raise RuntimeError(f"Dataset is missing expected columns: {sorted(missing)}")
    print(f"Data ready at {DATA_PATH.relative_to(ROOT)}")
    return DATA_PATH


if __name__ == "__main__":
    main()
