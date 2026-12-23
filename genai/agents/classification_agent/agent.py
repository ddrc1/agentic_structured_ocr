from dotenv import load_dotenv
import os

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.messages import SystemMessage, HumanMessage, AnyMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.graph import END
from langgraph.types import Command

from genai.agents.classification_agent.schemas import ClassificationAgentSchema
from genai.middlewares.structured_response_retry import StructuredResponseRetryMiddleware
from genai.agents.classification_agent.prompt import prompt

load_dotenv()

MODEL_NAME: str = os.getenv("DEFAULT_MODEL_NAME", "gpt-6-luna")

model: ChatOpenAI = ChatOpenAI(
    model=MODEL_NAME,
    reasoning={"effort": "medium", "summary": "auto"},
    timeout=60,
    max_retries=3
)

agent: CompiledStateGraph = create_agent(
    name="classification_agent",
    model=model,
    middleware=[StructuredResponseRetryMiddleware(schema=ClassificationAgentSchema, max_retries=3)],
    response_format=ClassificationAgentSchema   
)

async def classification_agent(state: dict) -> Command:
    messages: list[AnyMessage] = [
        SystemMessage(content=prompt),
        HumanMessage(content=state["document_text"]),
    ]

    try:
        model_response: dict = await agent.ainvoke(input={"messages": messages})
        structured_response: ClassificationAgentSchema = model_response["structured_response"]
    except Exception as e:
        error_msg: str = f"Error occurred in file {state['current_filepath']} while invoking classification_agent: {e}"
        return Command(
            goto=END,
            graph=Command.PARENT,
            update={"errors": [error_msg]}
        )

    classification: str = structured_response.classification
    if classification == "other":
        return Command(
            goto=END,
            graph=Command.PARENT,
            update={"errors": [f"Arquivo {state['current_filepath']} sem tipo definido. Opções possíveis: Contrato, relatório e nota fiscal / recibo"]}
        )

    return Command(
        goto="extraction_agent",
        update={"classification": classification}
    )
