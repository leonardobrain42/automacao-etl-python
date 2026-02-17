from pathlib import Path
import pandas as pd

def save_parquet(df: pd.DataFrame, output_path: Path):
    df.to_parquet(output_path, engine="pyarrow", index=False)