from pathlib import Path
import pandas as pd

import logging
logger = logging.getLogger(__name__)

def save_parquet(df: pd.DataFrame, output_path: Path):
    df.to_parquet(output_path, engine="pyarrow", index=False)
    logger.info(f"Parquet salvo em {output_path}")