from pathlib import Path
import pandas as pd
from extractor import read_file
from transformer import transform
from loader import save_parquet
from report import generate_pdf

OUTPUT_PARQUET = Path("output/vendas.parquet")
OUTPUT_PDF = Path("output/resumo.pdf")

def process_file(file_path: Path):
    df = read_file(file_path)
    df = transform(df)

    if OUTPUT_PARQUET.exists():
        existing = pd.read_parquet(OUTPUT_PARQUET)
        df = pd.concat([existing, df]).drop_duplicates()

    save_parquet(df, OUTPUT_PARQUET)
    generate_pdf(df, OUTPUT_PDF)

if __name__ == "__main__":
    from watcher import start_watching
    start_watching(Path("input"))