from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain.messages import SystemMessage, HumanMessage, AnyMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.graph import END
from langgraph.types import Command

from genai.agents.contract_agent.schemas import ContractAgentSchema
from genai.agents.contract_agent.prompt import prompt
from genai.middlewares.judge import JudgeMiddleware
from genai.middlewares.structured_response_retry import StructuredResponseRetryMiddleware

load_dotenv()


# model: ChatGoogleGenerativeAI = ChatGoogleGenerativeAI(
#     model="gemma-4-31b-it",
#     temperature=0
# )

model: ChatOpenAI = ChatOpenAI(
    model="gpt-5.6-luna",
    reasoning={"effort": None, "summary": "auto"},
    timeout=60,
    max_retries=3
)

agent: CompiledStateGraph = create_agent(
    name="contract_agent",
    model=model,
    middleware=[
        JudgeMiddleware(),
        StructuredResponseRetryMiddleware(schema=ContractAgentSchema, max_retries=3),
    ],
    response_format=ContractAgentSchema   
)


async def contract_agent(state: dict) -> Command:
    
    messages: list[AnyMessage] = [
        SystemMessage(content=prompt),
        HumanMessage(content=state["document_text"]),
    ]

    update: dict
    try:
        model_response: dict = await agent.ainvoke(input={
            "messages": messages,
            "document_text": state["document_text"],
            "filename": Path(state["current_filepath"]).name,
        })
        structured_response: ContractAgentSchema = model_response["structured_response"]
        output: dict = structured_response.model_dump()
        output["filename"] = Path(state["current_filepath"]).name
        update = {
            "contract_outputs": [output]
        }
    except Exception as e:
        error_msg: str = f"Error occurred in file {state['current_filepath']} while invoking contract_agent: {e}"
        update={"errors": [error_msg]}
        
    return Command(
        goto=END,
        graph=Command.PARENT,
        update=update
    )