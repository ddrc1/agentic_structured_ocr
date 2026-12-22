from pydantic import BaseModel, Field


class ReportAgentSchema(BaseModel):
    date: str | None = Field(description="Data do serviço. Formato DD/MM/YYYY")
    responsible_technician: str | None = Field(description="Nome do técnico responsável")
    equipment: str | None = Field(description="Equipamento")
    problem_description: str | None = Field(description="Descrição da ocorrência")
    applied_solution: str | None = Field(description="Solução aplicada")