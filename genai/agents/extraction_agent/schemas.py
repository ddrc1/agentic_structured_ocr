from pydantic import BaseModel, Field


class ContractAgentSchema(BaseModel):
    contratante: str | None = Field(description="Nome do tomador do serviço")
    contratado: str | None = Field(description="Nome do fornecedor do serviço")
    objeto_contrato: str | None = Field(description="Descrição do serviço contratado")
    data_inicio: str | None = Field(description="Data de início do contrato. Formato: DD/MqueroM/YYYY")
    data_final: str | None = Field(description="Data de término do contrato. Formato: DD/MM/YYYY")
    valor_mensal: float | None = Field(description="Valor mensal do contrato")


class ReportAgentSchema(BaseModel):
    date: str | None = Field(description="Data do serviço. Formato DD/MM/YYYY")
    responsible_technician: str | None = Field(description="Nome do técnico responsável")
    equipment: str | None = Field(description="Equipamento")
    problem_description: str | None = Field(description="Descrição da ocorrência")
    applied_solution: str | None = Field(description="Solução aplicada")


class Item(BaseModel):
    descricao: str | None = Field(description="Descrição do item")
    quantidade: int | None = Field(description="Quantidade do item")
    valor_unitario: float | None = Field(description="Preço de uma unidade do item, como impresso no documento")
    valor_total_item: float | None = Field(description="Total da linha do item (quantidade vezes preço unitário), como impresso no documento")


class InvoiceAgentSchema(BaseModel):
    fornecedor: str | None = Field(description="Fornecedor da nota fiscal")
    cnpj: str | None = Field(description="CNPJ do fornecedor")
    items: list[Item] = Field(description="Lista de itens da nota fiscal")
    valor_total: float | None = Field(description="Valor total da nota fiscal, como impresso no documento")
