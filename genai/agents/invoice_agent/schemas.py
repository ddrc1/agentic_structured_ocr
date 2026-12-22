from pydantic import BaseModel, Field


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