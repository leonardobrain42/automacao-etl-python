import pandas as pd
import re
from src.schema import COLUMN_MAPPING, REQUIRED_COLUMNS

import logging
logger = logging.getLogger(__name__)

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=lambda c: COLUMN_MAPPING.get(c, c))
    return df

def clean_currency(value):
    if pd.isna(value):
        logger.warning("Valor monetário nulo encontrado")
        return None
    value = re.sub(r"[R$\s]", "", str(value))
    # Caso brasileiro: 1.234,56
    if "," in value and "." in value:
        value = value.replace(".", "").replace(",", ".")
    # Caso americano: 1,234.56
    elif "," in value and value.count(",") == 1:
        value = value.replace(",", ".")
    try:
        return float(value)
    except ValueError:
        logger.error(f"Falha ao converter valor monetário: {value}")
        return None

def transform(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_columns(df)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")

    df = df.drop_duplicates()
    df["valor"] = df["valor"].apply(clean_currency)
    df = df.dropna(subset=REQUIRED_COLUMNS)

    df["data_venda"] = pd.to_datetime(df["data_venda"], format="%Y-%m-%d")

    return df