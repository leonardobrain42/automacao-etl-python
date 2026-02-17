import pandas as pd
from pathlib import Path

def read_file(file_path: Path) -> pd.DataFrame:
    if file_path.suffix == ".csv":
        return pd.read_csv(file_path, sep=None, engine="python")
    elif file_path.suffix in [".xlsx", ".xls"]:
        return pd.read_excel(file_path)
    else:
        raise ValueError("Formato não suportado")
    