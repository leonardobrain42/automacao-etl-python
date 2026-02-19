# ETL Vendas

Um sistema robusto de ETL (Extract, Transform, Load) para processar e consolidar dados de vendas de múltiplas fontes, com geração automática de relatórios em PDF.

## 🎯 Visão Geral

O **ETL Vendas** é uma aplicação Python que automatiza o processo de:
- **Extração**: Leitura de dados de vendas de arquivos CSV e XLSX
- **Transformação**: Normalização, limpeza e validação de dados
- **Carregamento**: Armazenamento em formato Parquet com deduplicação
- **Relatórios**: Geração automática de PDF com resumo de vendas

## ✨ Características

- ✅ Suporte a múltiplos formatos de entrada (CSV, XLSX, XLS)
- ✅ Normalização automática de nomes de colunas
- ✅ Limpeza inteligente de valores monetários (formato brasileiro e internacional)
- ✅ Validação de schema com colunas obrigatórias
- ✅ Deduplicação de registros
- ✅ Consolidação contínua de dados
- ✅ Monitoramento de diretório para processamento automático
- ✅ Geração de relatórios PDF
- ✅ Logging detalhado de operações
- ✅ Containerização com Docker

## 📋 Pré-requisitos

- Python 3.12+
- pip ou poetry
- Docker e Docker Compose (opcional)

## 🚀 Instalação

### Instalação Local

1. **Clone o repositório** (se aplicável) ou navegue até o diretório do projeto:
```bash
cd etl_vendas
```

2. **Crie um ambiente virtual**:
```bash
python -m venv .venv
source .venv/bin/activate  # No Linux/Mac
# ou
.venv\Scripts\activate  # No Windows
```

3. **Instale as dependências**:
```bash
pip install -r requirements.txt
# ou com poetry
poetry install
```

### Instalação com Docker

```bash
docker-compose up -d
```

## 📁 Estrutura do Projeto

```
etl_vendas/
├── src/
│   ├── __init__.py
│   ├── etl.py              # Orquestração principal do processo
│   ├── extractor.py        # Leitura de arquivos
│   ├── transformer.py      # Transformação e limpeza de dados
│   ├── loader.py           # Salvamento em Parquet
│   ├── report.py           # Geração de relatórios PDF
│   ├── schema.py           # Mapeamento de colunas e validação
│   ├── logging_config.py   # Configuração de logs
│   └── watcher.py          # Monitoramento de diretório
│
├── input/                  # Diretório de entrada para arquivos
├── output/                 # Arquivos de saída (Parquet e PDF)
├── logs/                   # Arquivos de log
│
├── docker-compose.yml      # Configuração Docker
├── Dockerfile              # Imagem Docker
├── pyproject.toml          # Metadados do projeto
└── README.md              # Esta documentação
```

## 💻 Uso

### Execução Manual

```bash
python -m src.etl
```

Isto inicia o watcher que monitora o diretório `input/` continuamente.

### Processamento de Arquivo Específico

Você pode importar e usar o módulo ETL diretamente em seu código:

```python
from pathlib import Path
from src.etl import process_file

# Processar um arquivo específico
process_file(Path("input/vendas_legado_a.csv"))
```

### Com Docker

```bash
# Build da imagem
docker-compose build

# Execução
docker-compose up

# Logs
docker-compose logs -f
```

## 📊 Formato de Dados

### Entrada Esperada

O sistema aceita dados de vendas com as seguintes colunas (flexíveis em nome):

| Coluna | Alias Aceitos | Tipo | Descrição |
|--------|-------------------|------|-----------|
| Data | `Data`, `dt_venda`, `data` | Data | Data da venda (YYYY-MM-DD) |
| Valor | `Valor`, `vl_venda`, `preco` | Float | Valor da venda |
| Produto | `Produto`, `item` | String | Nome do produto |

**Exemplo CSV:**
```csv
Data,Valor,Produto
2026-02-01,150.50,Produto A
2026-02-02,R$ 200,00,Produto B
2026-02-03,1.005,50,Produto C
```

**Exemplo XLSX:**
Mesmas colunas em formato Excel com suporte a múltiplas abas.

### Saída

- **Parquet**: `output/vendas.parquet` - Dados consolidados em formato colunnar
- **PDF**: `output/resumo.pdf` - Relatório com totais e quantidade de vendas

## 🔧 Configuração

### Schema de Colunas

Edite `src/schema.py` para personalizar o mapeamento de colunas:

```python
COLUMN_MAPPING = {
    "Nome_Customizado": "data_venda",  # Mapeia coluna customizada
    # ...
}

REQUIRED_COLUMNS = {"data_venda", "valor", "produto"}  # Colunas obrigatórias
```

### Logging

A configuração de logs está em `src/logging_config.py`. Os logs são salvos em `logs/`.

## 📝 Exemplos de Uso

### Exemplo 1: Processar arquivo CSV único

```bash
# Coloque seu arquivo em input/
cp vendas.csv input/

# Execute o ETL
python -m src.etl
```

### Exemplo 2: Consolidar múltiplos arquivos

```bash
# Coloque vários arquivos no diretório input/
cp vendas_jan.csv input/
cp vendas_fev.csv input/

# O sistema consolidará automaticamente
python -m src.etl
```

### Exemplo 3: Usar em um script Python

```python
from pathlib import Path
from src.etl import process_file
from src.report import generate_pdf
import pandas as pd

# Processar arquivo
file_path = Path("input/vendas.csv")
process_file(file_path)

# Ler dados consolidados
df = pd.read_parquet("output/vendas.parquet")
print(f"Total de vendas: {df['valor'].sum()}")
print(f"Quantidade: {len(df)}")
```

## 🔍 Tratamento de Dados

### Normalização de Colunas
- Mapeia nomes variados de colunas para padrão único
- Ignora colunas não mapeadas automaticamente

### Limpeza de Valores Monetários
- Remove caracteres como `R$`, espaços e símbolos
- Detecta automaticamente formato brasileiro (1.234,56) ou internacional (1,234.56)
- Converte para float

### Validação
- Verifica presença de colunas obrigatórias
- Remove duplicatas
- Elimina registros com valores faltantes em colunas críticas
- Valida formato de data (YYYY-MM-DD)

## 📊 Monitoramento

O sistema monitora continuamente o diretório `input/` e processa automaticamente:
- Novos arquivos adicionados
- Mudanças em arquivos existentes

Logs são gravados em tempo real em `logs/`.

## 🛠️ Desenvolvimento

### Estrutura de Módulos

**etl.py** - Orquestrador principal
- `process_file()`: Processa um arquivo e consolida com dados existentes

**extractor.py** - Extração
- `read_file()`: Lê CSV, XLSX ou XLS

**transformer.py** - Transformação
- `normalize_columns()`: Mapeia colunas
- `clean_currency()`: Limpa valores monetários
- `transform()`: Pipeline completo de transformação

**loader.py** - Carregamento
- `save_parquet()`: Salva em Parquet

**report.py** - Relatórios
- `generate_pdf()`: Gera PDF com resumo

**schema.py** - Validação
- `COLUMN_MAPPING`: Mapeamento de colunas
- `REQUIRED_COLUMNS`: Colunas obrigatórias

**watcher.py** - Monitoramento
- `start_watching()`: Inicia o monitoramento de diretório

### Adicionando Novos Formatos

Para suportar novo formato de arquivo, edite `src/extractor.py`:

```python
def read_file(file_path: Path) -> pd.DataFrame:
    # ... código existente ...
    elif file_path.suffix == ".seu_formato":
        return pd.read_seu_formato(file_path)
    # ...
```

### Estendendo a Transformação

Adicione novas regras em `src/transformer.py`:

```python
def sua_transformacao(df: pd.DataFrame) -> pd.DataFrame:
    # sua lógica
    return df

def transform(df: pd.DataFrame) -> pd.DataFrame:
    # ... transformações existentes ...
    df = sua_transformacao(df)
    return df
```

## 🐛 Troubleshooting

### Erro: "Formato não suportado"
**Solução**: Verifique se o arquivo está em CSV, XLSX ou XLS.

### Erro: "Colunas obrigatórias ausentes"
**Solução**: Adicione o mapeamento das colunas em `src/schema.py`.

### Erro: "Falha ao converter valor monetário"
**Solução**: Verifique o formato do valor. O sistema suporta:
- `150.50` ou `150,50`
- `R$ 150,50`
- `R$ 1.234,56`

### Logs não aparecem
**Solução**: Verifique se o diretório `logs/` existe e tem permissões de escrita.

### Docker não inicia
**Solução**:
```bash
# Verificar logs
docker-compose logs

# Recriar containers
docker-compose down
docker-compose up --build
```

## 📦 Dependências

```
fpdf2>=2.8.5        # Geração de PDF
openpyxl>=3.1.5     # Leitura de Excel
pandas>=3.0.0       # Manipulação de dados
pyarrow>=23.0.1     # Formato Parquet
watchdog>=6.0.0     # Monitoramento de arquivos
```

## 📝 Licença

Este projeto está disponível para uso sob licença apropriada.

## 👨‍💻 Autor

Desenvolvido como uma solução de ETL para consolidação de dados de vendas.

## 📞 Suporte

Para questões ou problemas, consulte os logs em `logs/` para detalhes de erro.

---

**Última atualização**: 19 de fevereiro de 2026
