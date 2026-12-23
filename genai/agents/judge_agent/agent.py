import os
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.messages import SystemMessage, HumanMessage, AnyMessage
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel

from genai.agents.judge_agent.prompt import prompt
from genai.agents.judge_agent.schemas import JudgeAgentSchema
from genai.middlewares.structured_response_retry import StructuredResponseRetryMiddleware

load_dotenv()

MODEL_NAME: str = os.getenv("DEFAULT_MODEL_NAME", "gpt-6-luna")

model: ChatOpenAI = ChatOpenAI(
    model=MODEL_NAME,
    reasoning={"effort": "low", "summary": "auto"},
    timeout=60,
    max_retries=3
)

agent: CompiledStateGraph = create_agent(
    name="judge_agent",
    model=model,
    middleware=[StructuredResponseRetryMiddleware(schema=JudgeAgentSchema, max_retries=3)],
    response_format=JudgeAgentSchema
)


async def judge_agent(document_text: str, extraction: BaseModel) -> JudgeAgentSchema:
    messages: list[AnyMessage] = [
        SystemMessage(content=prompt),
        HumanMessage(content=f"Texto transcrito:\n{document_text}\n\nExtração:\n{extraction.model_dump_json()}"),
    ]

    model_response: dict = await agent.ainvoke(input={"messages": messages})
    return model_response["structured_response"]
