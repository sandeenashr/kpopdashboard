import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).parent / "kpop_sales_sample.csv"


def load_sales_data(csv_path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Load K-pop sales data and normalize columns."""
    df = pd.read_csv(csv_path)
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df["sales_millions"] = pd.to_numeric(df["sales_millions"], errors="coerce")
    return df