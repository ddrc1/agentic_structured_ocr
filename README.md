## Agentic OCR

Aplicacao de OCR estruturado que classifica documentos PDF e extrai dados de
contratos, relatorios e notas fiscais usando agentes LangGraph e OpenAI.

### Requisitos

- `uv`
- Uma chave da API da OpenAI
- Credenciais do Langfuse, se quiser observabilidade

### Configuracao

Na raiz do projeto, execute:

```powershell
uv sync
```

Esse comando criará o ambiente virtual e instalará as dependencias, 

Crie um arquivo `.env`
Copie as variáveis do arquivo `.env.example` para o `.env` criado e preencha as chaves

Use `LANGFUSE_BASE_URL` correspondente ao seu projeto. Não versione o `.env`
nem compartilhe as chaves.

### Entrada

Coloque os arquivos PDF em `data/raw/`. O programa processa todos os arquivos
encontrados nessa pasta.

### OCR

Antes da classificação, o `ocr_agent` envia o PDF a um modelo da OpenAI, que o transcreve
para Markdown. A classificação e a extração recebem essa transcrição.

### Execucao

Execute a partir da raiz do projeto:

```powershell
uv run python main.py
```

O programa lê os arquivos presentes em `/data/raw` e grava os resultados em `data/processed/`:

- `contract_outputs.csv`
- `report_outputs.csv`
- `invoice_outputs.csv`

## Justificativa da arquitetura
![Graph](graph_image.png)

Para garantir uma execução rápida, utilizei a função Send para paralelizar as execuções e unificar tudo no final.

Precisei utilizar um subgrafo para manter associado o nome do arquivo e o conteudo do mesmo. Cada arquivo passa por ele em uma execução própria: o `ocr_agent` transcreve o PDF, o `classification_agent` define o tipo do documento e o `extraction_agent` extrai os campos.

Separei as responsabilidades entre os agentes. Poderia ter feito tudo em um só, mas como precisava manter custo baixo e ter mais segurança dos resultados, optei por essa arquitetura:

- **OCR**: Agente que lê o PDF. Os demais trabalham a partir da transcrição.
- **Classificador**: Modelo pequeno, que apenas define se o documento é contrato, relatório de manutenção ou nota fiscal.
- **Extrator**: um único agente para os três tipos. O tipo definido pelo classificador escolhe o prompt, o schema de saída e o CSV de destino, então um novo tipo de documento é uma nova entrada de configuração, sem um agente novo.

Utilizei também dois middlewares customizados para assegurar que as saidas estruturadas sejam utilizadas e que elas estejam corretas.
