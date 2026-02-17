from pathlib import Path
import pandas as pd
from src.extractor import read_file
from src.transformer import transform
from src.loader import save_parquet
from src.report import generate_pdf

import logging
from src.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

OUTPUT_PARQUET = Path("output/vendas.parquet")
OUTPUT_PDF = Path("output/resumo.pdf")

def process_file(file_path: Path):
    logger.info(f"Iniciando processamento: {file_path.name}")

    df_new = read_file(file_path)
    df_new = transform(df_new)

    if OUTPUT_PARQUET.exists():
        logger.info("Parquet existente encontrado. Consolidando dados.")
        df_existing = pd.read_parquet(OUTPUT_PARQUET)
        df_final = pd.concat([df_existing, df_new]).drop_duplicates()
    else:
        df_final = df_new

    save_parquet(df_final, OUTPUT_PARQUET)
    generate_pdf(df_final, OUTPUT_PDF)

    logger.info(f"Processamento finalizado: {file_path.name}")

if __name__ == "__main__":
    from src.watcher import start_watching
    start_watching(Path("input"))