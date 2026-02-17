import pandas as pd
from pathlib import Path

import logging
logger = logging.getLogger(__name__)

def read_file(file_path: Path) -> pd.DataFrame:
    logger.info(f"Lendo arquivo: {file_path}")
    if file_path.suffix == ".csv":
        return pd.read_csv(file_path, sep=None, engine="python")
    elif file_path.suffix in [".xlsx", ".xls"]:
        return pd.read_excel(file_path)
    else:
        raise ValueError("Formato não suportado")
    