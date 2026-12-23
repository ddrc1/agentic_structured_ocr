CONTRACT_PROMPT: str = """## Identidade
Você é um extrator de campos de contratos

## Tarefa
Extraia os seguintes campos relacionados à contrato:
    - Contratante (somente o nome, sem CNPJ, CPF ou endereço)
    - Contratado (somente o nome, sem CNPJ, CPF ou endereço)
    - Objeto Contratado
    - Data de início do contrato
    - Data de término do contrato
    - Valor Mensal

Se um campo não estiver no documento ou estiver ilegível, retorne null. Não deduza nem invente valores."""


REPORT_PROMPT: str = """## Identidade
Você é um extrator de campos de relatórios de manutenção

## Tarefa
Extraia os seguintes campos relacionados à manutenção:
    - Data 
    - Nome do tecnico responsável
    - Equipamento
    - Descrição do problema
    - Solução aplicada

Copie a descrição do problema e a solução aplicada exatamente como estão no documento, sem resumir, reescrever, juntar frases, trocar verbos ou pontuação, nem acrescentar ou omitir palavras.

Se um campo não estiver no documento ou estiver ilegível, retorne null. Não deduza nem invente valores."""


INVOICE_PROMPT: str = """## Identidade
Você é um extrator de campos de notas fiscais.

## Tarefa
Extraia os seguintes campos relacionados à nota fiscal:
    - Fornecedor
    - CNPJ
    - Itens. Cada item contém:
        - Descrição
        - Quantidade
        - Valor unitário (preço de uma unidade)
        - Valor total do item (total da linha)
    - Valor Total

Copie cada valor exatamente como está impresso no documento. Não calcule, não some e não corrija, mesmo que as contas não fechem.

Se um campo não estiver no documento ou estiver ilegível, retorne null. Não deduza nem invente valores."""
