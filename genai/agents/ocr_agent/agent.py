from dotenv import load_dotenv
import base64
from pathlib import Path
import os

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.messages import SystemMessage, HumanMessage, AnyMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.graph import END
from langgraph.types import Command

from genai.agents.ocr_agent.prompt import prompt

load_dotenv()

MODEL_NAME: str = os.getenv("DEFAULT_MODEL_NAME", "gpt-6-luna")

model: ChatOpenAI = ChatOpenAI(
    model=MODEL_NAME,
    reasoning={"effort": "medium", "summary": "auto"},
    timeout=60,
    max_retries=3
)

agent: CompiledStateGraph = create_agent(
    name="ocr_agent",
    model=model,
)


async def ocr_agent(state: dict) -> Command:

    with open(file=state["current_filepath"], mode="rb") as f:
        encoded_content: str = base64.b64encode(f.read()).decode("ascii")

    content: dict = {
        "type": "file",
        "file": {
            "filename": Path(state["current_filepath"]).name,
            "file_data": f"data:application/pdf;base64,{encoded_content}",
        },
    }

    try:
        messages: list[AnyMessage] = [
            SystemMessage(content=prompt),
            HumanMessage(content=[content]),
        ]

        model_response: dict = await agent.ainvoke(input={"messages": messages})
        document_text: str = str(model_response["messages"][-1].text)
        if not document_text.strip():
            raise ValueError("nenhum texto reconhecido")
    except Exception as e:
        error_msg: str = f"Error occurred in file {state['current_filepath']} while invoking ocr_agent: {e}"
        return Command(
            goto=END,
            graph=Command.PARENT,
            update={"errors": [error_msg]}
        )

    return Command(goto="classification_agent", update={"document_text": document_text})
