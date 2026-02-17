from pathlib import Path
import pandas as pd
from extractor import read_file
from transformer import transform
from loader import save_parquet
from report import generate_pdf

OUTPUT_PARQUET = Path("output/vendas.parquet")
OUTPUT_PDF = Path("output/resumo.pdf")

def process_file(file_path: Path):
    df_new = read_file(file_path)
    df_new = transform(df_new)

    if OUTPUT_PARQUET.exists():
        df_existing = pd.read_parquet(OUTPUT_PARQUET)
        df_final = pd.concat([df_existing, df_new]).drop_duplicates()
    else:
        df_final = df_new

    save_parquet(df_final, OUTPUT_PARQUET)
    generate_pdf(df_final, OUTPUT_PDF)

if __name__ == "__main__":
    from watcher import start_watching
    start_watching(Path("input"))