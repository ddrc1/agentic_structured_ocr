from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path
import os

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent, AgentState
from langchain.messages import SystemMessage, HumanMessage, AnyMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.graph import END
from langgraph.types import Command
from pydantic import BaseModel

from genai.agents.extraction_agent.prompts import CONTRACT_PROMPT, REPORT_PROMPT, INVOICE_PROMPT
from genai.agents.extraction_agent.schemas import ContractAgentSchema, ReportAgentSchema, InvoiceAgentSchema
from genai.middlewares.judge import JudgeMiddleware
from genai.middlewares.structured_response_retry import StructuredResponseRetryMiddleware

load_dotenv()

MODEL_NAME: str = os.getenv("DEFAULT_MODEL_NAME", "gpt-6-luna")

model: ChatOpenAI = ChatOpenAI(
    model=MODEL_NAME,
    reasoning={"effort": None, "summary": "auto"},
    timeout=60,
    max_retries=3
)


class ExtractionAgentState(AgentState):
    document_text: str


@dataclass(frozen=True)
class DocumentType:
    """O que muda de um tipo de documento para outro: prompt, schema e chave de saída no estado pai."""
    prompt: str
    schema: type[BaseModel]
    output_key: str


# As chaves são os valores de `classification` produzidos pelo classificador.
DOCUMENT_TYPES: dict[str, DocumentType] = {
    "contract": DocumentType(CONTRACT_PROMPT, ContractAgentSchema, "contract_outputs"),
    "report": DocumentType(REPORT_PROMPT, ReportAgentSchema, "report_outputs"),
    "invoice": DocumentType(INVOICE_PROMPT, InvoiceAgentSchema, "invoice_outputs"),
}


def _build_agent(doc_type: str, schema: type[BaseModel]) -> CompiledStateGraph:
    # `response_format` e o schema do retry são fixados na criação, então há um agente por tipo.
    return create_agent(
        name=f"{doc_type}_extraction_agent",
        model=model,
        middleware=[
            JudgeMiddleware(),
            StructuredResponseRetryMiddleware(schema=schema, max_retries=3),
        ],
        response_format=schema,
        state_schema=ExtractionAgentState,
    )


agents: dict[str, CompiledStateGraph] = {
    doc_type: _build_agent(doc_type, spec.schema) for doc_type, spec in DOCUMENT_TYPES.items()
}


async def extraction_agent(state: dict) -> Command:
    doc_type: str = state["classification"]

    update: dict
    try:
        spec: DocumentType = DOCUMENT_TYPES[doc_type]
        messages: list[AnyMessage] = [
            SystemMessage(content=spec.prompt),
            HumanMessage(content=state["document_text"]),
        ]
        filename: str = Path(state["current_filepath"]).name

        model_response: dict = await agents[doc_type].ainvoke(input={
            "messages": messages,
            "document_text": state["document_text"],
            "filename": filename,
        })
        output: dict = model_response["structured_response"].model_dump()
        output["filename"] = filename

        update = {spec.output_key: [output]}
    except Exception as e:
        error_msg: str = f"Error occurred in file {state['current_filepath']} while invoking extraction_agent ({doc_type}): {e}"
        update = {"errors": [error_msg]}

    return Command(
        goto=END,
        graph=Command.PARENT,
        update=update
    )
