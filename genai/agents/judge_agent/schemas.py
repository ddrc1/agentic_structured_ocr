from pydantic import BaseModel, Field


class Problema(BaseModel):
    campo: str = Field(description="Caminho do campo errado, por exemplo: items[1].valor_total_item")
    valor_extraido: str = Field(description="Valor que foi extraído")
    motivo: str = Field(description="Por que o valor extraído está errado, sem citar o que está no documento")


class JudgeAgentSchema(BaseModel):
    aprovado: bool = Field(description="True se todos os campos conferem com o texto")
    problemas: list[Problema] = Field(description="Campos errados. Lista vazia quando aprovado")
