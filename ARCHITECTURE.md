# Arquitetura e Fluxo de Dados

## 🏗️ Arquitetura do Sistema

O ETL Vendas segue um padrão pipeline clássico com três estágios principais:

```
┌─────────────┐      ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Entrada   │ ───→ │  Extração    │ ───→ │ Transformação│ ───→ │ Carregamento │
│  (CSV/XLSX) │      │              │      │              │      │  (Parquet)   │
└─────────────┘      └──────────────┘      └──────────────┘      └──────────────┘
                                                    │
                                                    ↓
                                          ┌──────────────────┐
                                          │ Geração Relatório│
                                          │      (PDF)       │
                                          └──────────────────┘
```

## 📊 Fluxo de Dados Detalhado

### 1. **Extração (Extract)**

**Arquivo**: `src/extractor.py`

```
Arquivo de Entrada (CSV/XLSX)
        ↓
   Detectar Tipo
        ↓
    pd.read_csv() OU pd.read_excel()
        ↓
   DataFrame Bruto
```

- Suporta CSV com separadores automáticos
- Suporta XLSX/XLS com múltiplas abas
- Retorna pandas DataFrame

### 2. **Transformação (Transform)**

**Arquivo**: `src/transformer.py`

O pipeline de transformação executa as seguintes etapas:

```
DataFrame Bruto
        ↓
┌─────────────────────────────────┐
│ 1. Normalizar Colunas           │  → Mapeia nomes variados para padrão
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│ 2. Validar Schema               │  → Verifica colunas obrigatórias
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│ 3. Remover Duplicatas           │  → drop_duplicates()
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│ 4. Limpar Valores Monetários    │  → Converte R$ e formatos diversos
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│ 5. Remover Nulos                │  → Elimina registros incompletos
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│ 6. Converter Data               │  → Formata como YYYY-MM-DD
└─────────────────────────────────┘
        ↓
   DataFrame Transformado
```

#### Exemplos de Normalização

| Entrada Original | Coluna Normalizada | Valor Convertido |
|------------------|-------------------|------------------|
| `Data` | `data_venda` | 2026-02-19 |
| `vl_venda` | `valor` | 1234.56 |
| `item` | `produto` | "Produto A" |

#### Exemplo de Limpeza de Valores Monetários

| Entrada | Saída |
|---------|-------|
| `"R$ 1.234,56"` | `1234.56` |
| `"1,234.56"` | `1234.56` |
| `"150.50"` | `150.50` |

### 3. **Carregamento (Load)**

**Arquivo**: `src/loader.py`

```
DataFrame Transformado
        ↓
┌──────────────────────────────┐
│ Consolida com dados existentes │  → Concat + drop_duplicates
└──────────────────────────────┘  (se output/vendas.parquet existe)
        ↓
┌──────────────────────────────┐
│ Salva em Formato Parquet     │  → Eficiente, colunnar, compactado
└──────────────────────────────┘
        ↓
   output/vendas.parquet
```

**Vantagens do Parquet**:
- Compressão eficiente
- Leitura colunnar (rápida para análises)
- Preserva tipos de dados
- Linguagem agnóstica

### 4. **Geração de Relatório**

**Arquivo**: `src/report.py`

```
DataFrame Final
        ↓
┌─────────────────────────┐
│ Calcula Totalizações   │
│ - Total de Vendas      │
│ - Quantidade de Vendas │
└─────────────────────────┘
        ↓
┌─────────────────────────┐
│ Gera PDF com FPDF2     │
└─────────────────────────┘
        ↓
   output/resumo.pdf
```

## 📁 Estrutura de Dados Internas

### DataFrame Antes da Transformação
```
Data         Valor      Produto
0  2026-02-01  "150,50"   Produto A
1  2026-02-02  "R$ 200"   Produto B
```

### DataFrame Depois da Transformação
```
data_venda   valor    produto
0  2026-02-01  150.50  Produto A
1  2026-02-02  200.00  Produto B
```

**Tipos de Dados**:
- `data_venda`: datetime64[ns]
- `valor`: float64
- `produto`: object (string)

## 🔄 Consolidação de Dados

Quando um novo arquivo é processado:

```
┌─────────────────────────────────────┐
│ 1. Arquivo Novo Transformado        │
│    ├─ preco_1, valor_1              │
│    └─ produto_1, data_1             │
└─────────────────────────────────────┘
                  ↓
         ┌────────────────┐
         │ Existe Parquet?│
         └────────────────┘
          /             \
        SIM              NÃO
        ↓                ↓
   ┌─────────┐     ┌──────────┐
   │  Usar   │     │ Usar     │
   │Existente│     │ Novo     │
   └─────────┘     └──────────┘
        │                │
        └────────┬───────┘
                 ↓
        ┌──────────────────────┐
        │ Concatenar DataFrames│
        └──────────────────────┘
                 ↓
        ┌──────────────────────┐
        │ Remover Duplicatas   │
        └──────────────────────┘
                 ↓
        ┌──────────────────────┐
        │ Salvar em Parquet    │
        └──────────────────────┘
```

Esta abordagem permite:
- Evitar reprocessamento
- Consolidar histórico
- Eficiência incremental

## 🔔 Sistema de Monitoramento

**Arquivo**: `src/watcher.py`

O sistema usa `watchdog` para monitorar alterações em tempo real:

```
Diretório input/
        ↓
    Arquivo Novo?
        ↓ SIM
    Acionar Evento
        ↓
    Aguardar Estabilidade
    (evitar processamento parcial)
        ↓
    Chamar process_file()
        ↓
    Log de Sucesso/Erro
```

## 📋 Schema e Validação

**Arquivo**: `src/schema.py`

### Mapeamento de Colunas (COLUMN_MAPPING)

```python
COLUMN_MAPPING = {
    "Data": "data_venda",
    "dt_venda": "data_venda",
    "data": "data_venda",
    
    "Valor": "valor",
    "vl_venda": "valor",
    "preco": "valor",
    
    "Produto": "produto",
    "item": "produto"
}
```

**Lógica**:
1. Recebe nomes de colunas variados
2. Mapeia para nomes padronizados
3. Colunas não mapeadas são ignoradas

### Validação de Schema

```python
REQUIRED_COLUMNS = {"data_venda", "valor", "produto"}
```

**Verificações**:
1. Todas as colunas obrigatórias existem
2. Sem valores nulos em colunas obrigatórias
3. Tipos de dados corretos

## 🎯 Tratamento de Erros

O sistema implementa tratamento robusto de erros em cada estágio:

### Estágio: Extração
- ❌ Arquivo não encontrado → Log de erro, skip
- ❌ Formato inválido → ValueError com mensagem clara

### Estágio: Transformação
- ⚠️ Colunas faltantes → ValueError, interrompe
- ⚠️ Valor monetário inválido → Warning, converte para None
- ⚠️ Data inválida → ValueError com detalhes

### Estágio: Carregamento
- ❌ Permissão negada → Log de erro
- ❌ Espaço em disco insuficiente → Erro ao salvar

Todos os eventos são registrados com:
- Timestamp
- Nível (INFO, WARNING, ERROR)
- Mensagem descritiva
- Stack trace (quando aplicável)

## 🔍 Logging

**Arquivo**: `src/logging_config.py`

Configuração centralizada com:
- Saída em console (INFO+)
- Arquivo de log (DEBUG+)
- Formato padronizado
- Rastreabilidade completa

```
[2026-02-19 10:30:45,123] INFO - Iniciando processamento: vendas.csv
[2026-02-19 10:30:45,500] DEBUG - Lendo arquivo: input/vendas.csv
[2026-02-19 10:30:46,200] INFO - Parquet existente encontrado. Consolidando dados.
[2026-02-19 10:30:47,100] INFO - Parquet salvo em output/vendas.parquet
[2026-02-19 10:30:47,500] INFO - Processamento finalizado: vendas.csv
```

## 💾 Armazenamento e Saídas

### Arquivos de Saída

```
output/
├── vendas.parquet      # Dados consolidados (binário)
└── resumo.pdf          # Relatório de auditoria
```

### Arquivo Parquet

- **Formato**: Apache Parquet v2
- **Engine**: PyArrow
- **Compressão**: Snappy (padrão)
- **Index**: Nenhum (para melhor compressão)

### Arquivo PDF

```
┌────────────────────────────────┐
│ Relatório de Auditoria de     │
│           Vendas              │
├────────────────────────────────┤
│                                │
│ Total de vendas: R$ X,XXX.XX  │
│ Quantidade de vendas: XXXX    │
│                                │
└────────────────────────────────┘
```

## 🔐 Considerações de Segurança

- ✅ Validação de entrada em todos os estágios
- ✅ Tratamento de caracteres especiais em valores monetários
- ✅ Prevenção de injeção através de pandas
- ✅ Logging de todas as operações para auditoria
- ✅ Sem exposição de caminhos sensíveis em logs públicos

---

**Diagrama Geral do Pipeline**

```
          ┌──────────────────────────────────────────────────┐
          │         SISTEMA ETL VENDAS                      │
          └──────────────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        ↓             ↓             ↓
    CSV Files    XLSX Files   Histórico
        │             │        Parquet
        └─────────────┼─────────────┘
                      ↓
              ┌──────────────┐
              │  EXTRACTOR   │
              │ (read_file)  │
              └──────────────┘
                      ↓
              DataFrame Bruto
                      ↓
              ┌──────────────┐
              │ TRANSFORMER  │
              │ (transform)  │
              └──────────────┘
                      ↓
            DataFrame Limpo e
            Normalizado
                      ↓
         ┌────────────┴────────────┐
         ↓                         ↓
    ┌─────────┐           ┌─────────────┐
    │ LOADER  │           │   REPORT    │
    │(Parquet)│           │    (PDF)    │
    └─────────┘           └─────────────┘
         ↓                         ↓
   vendas.parquet            resumo.pdf
```

---

**Última atualização**: 19 de fevereiro de 2026
