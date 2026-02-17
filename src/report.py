from fpdf import FPDF
import pandas as pd

def generate_pdf(df: pd.DataFrame, output_path):
    total_vendas = df["valor"].sum()
    qtd_vendas = len(df)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(0, 10, "Relatório de Auditoria de Vendas", ln=True)
    pdf.ln(5)

    pdf.cell(0, 10, f"Total de vendas: R$ {total_vendas:,.2f}", ln=True)
    pdf.cell(0, 10, f"Quantidade de vendas: {qtd_vendas}", ln=True)

    pdf.output(output_path)