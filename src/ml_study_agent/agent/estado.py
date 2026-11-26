"""Estado do agente (docs/ARCHITECTURE.md, seção 7.1)."""

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]  # histórico, acumula
    aluno_id: str
    subtopico_atual: str | None
    intencao: str | None  # explicar | praticar | responder | avancar | esclarecer
    questao_pendente: dict | None  # questão aplicada, aguardando resposta
    ultima_questao: dict | None  # questão recém-corrigida + resposta do aluno
    oferta_avanco: str | None  # próximo subtópico, oferecido ao aluno
