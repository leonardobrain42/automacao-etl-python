# Imagem base oficial e enxuta
FROM python:3.12-slim

# Evita prompts interativos
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Dependências de sistema (parquet + pdf)
RUN apt-get update && apt-get install -y \
    build-essential \
    libglib2.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Diretório da aplicação
WORKDIR /app

# Copia arquivos de dependência primeiro (cache eficiente)
COPY pyproject.toml uv.lock ./

# Instala uv
RUN pip install --no-cache-dir uv

# Cria ambiente virtual e instala deps
RUN uv venv && \
    . .venv/bin/activate && \
    uv sync --frozen

# Copia o código
COPY src ./src

# Cria pastas esperadas
RUN mkdir -p input output

# Define o Python do venv como padrão
ENV PATH="/app/.venv/bin:$PATH"

# Comando default
CMD ["python", "-m", "src.etl"]