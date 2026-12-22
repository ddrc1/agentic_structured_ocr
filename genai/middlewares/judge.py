import logging
from typing import Awaitable, Callable, NotRequired

from langchain.agents.middleware import AgentMiddleware, AgentState
from langchain.agents.middleware.types import ModelRequest, ModelResponse
from langchain_core.messages import HumanMessage
from pydantic import BaseModel

from genai.agents.judge_agent.agent import judge_agent
from genai.agents.judge_agent.schemas import JudgeAgentSchema


class JudgeMiddleware(AgentMiddleware):
    """Submete a extração ao juiz e, se reprovada, pede uma nova com o feedback."""

    def __init__(self, max_retries: int = 3):
        super().__init__()
        self.max_retries: int = max_retries

    async def awrap_model_call(self, request: ModelRequest, handler: Callable[[ModelRequest], Awaitable[ModelResponse]]) -> ModelResponse:
        response: ModelResponse = await handler(request)
        if response.structured_response is None:
            return response

        document_text: str = request.state["document_text"]
        filename: str = request.state.get("filename", "arquivo não informado")

        for tentativa in range(self.max_retries + 1):
            # Uma falha do juiz ou da nova tentativa não descarta a extração já feita.
            try:
                veredito: JudgeAgentSchema = await judge_agent(document_text, response.structured_response)
            except Exception as e:
                logging.warning("Juiz não executado em %s: %s", filename, e)
                break

            if veredito.aprovado:
                break

            campos: str = ", ".join(p.campo for p in veredito.problemas) or "não informados"
            if tentativa == self.max_retries:
                logging.warning("Extração de %s reprovada pelo juiz após %d novas tentativas. Campos: %s", filename, tentativa, campos)
                break

            feedback: HumanMessage = self._feedback(veredito, response.structured_response)
            try:
                response = await handler(request.override(messages=[*request.messages, feedback]))
            except Exception as e:
                logging.warning("Extração de %s reprovada pelo juiz e a nova tentativa falhou (campos: %s): %s", filename, campos, e)
                break

        return response


    def _feedback(self, veredito: JudgeAgentSchema, extraction: BaseModel) -> HumanMessage:
        problemas: str = "\n".join(
            f"- {p.campo} = {p.valor_extraido}: {p.motivo}" for p in veredito.problemas
        )
        return HumanMessage(
            content=(
                "Um revisor reprovou sua extração.\n\n"
                f"Extração anterior:\n{extraction.model_dump_json()}\n\n"
                f"Problemas apontados:\n{problemas}\n\n"
                "Os apontamentos indicam o que conferir, não são fonte de valores. "
            ),
            name="judge_feedback",
        )
