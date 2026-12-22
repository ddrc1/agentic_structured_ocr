from pydantic import BaseModel, Field


class ContractAgentSchema(BaseModel):
    contratante: str | None = Field(description="Tomador do serviço")
    contratado: str | None = Field(description="Fornecedor do serviço")
    objeto_contrato: str | None = Field(description="Descrição do serviço contratado")
    data_inicio: str | None = Field(description="Data de início do contrato. Formato: DD/MM/YYYY")
    data_final: str | None = Field(description="Data de término do contrato. Formato: DD/MM/YYYY")
    valor_mensal: float | None = Field(description="Valor mensal do contrato")