"""Fluxo do agente (docs/ARCHITECTURE.md, seção 7.3).

ESQUELETO: os nós ainda não usam modelos nem banco. Serve para abrir o grafo no
LangGraph Studio e implementar um nó de cada vez.
"""

from langchain_core.messages import AIMessage
from langgraph.graph import END, START, StateGraph

from ml_study_agent.agent.estado import AgentState

# Intenção -> nó que a atende.
ROTAS = {
    "explicar": "explicar",
    "praticar": "escolher_questao",
    "responder": "corrigir_resposta",
    "avancar": "avancar_subtopico",
    "esclarecer": "responder",
}


def classificar_intencao(state: AgentState) -> dict:
    # TODO: classificador (Clef) e regra de confiança abaixo de 0,7.
    return {"intencao": "esclarecer"}


def explicar(state: AgentState) -> None:
    """TODO: buscar_conteudo e explicação com fonte, seção e link."""


def escolher_questao(state: AgentState) -> None:
    """TODO: política da seção 7.4."""


def corrigir_resposta(state: AgentState) -> None:
    """TODO: gabarito, tentativas e BKT."""


def avancar_subtopico(state: AgentState) -> None:
    """TODO: gravar o novo subtópico atual."""


def responder(state: AgentState) -> dict:
    # TODO: mensagem final escrita pelo LLM.
    return {"messages": [AIMessage("O agente ainda não foi implementado.")]}


def rotear(state: AgentState) -> str:
    return state["intencao"]


construtor = StateGraph(AgentState)
for no in (
    classificar_intencao,
    explicar,
    escolher_questao,
    corrigir_resposta,
    avancar_subtopico,
    responder,
):
    construtor.add_node(no.__name__, no)

construtor.add_edge(START, "classificar_intencao")
construtor.add_conditional_edges("classificar_intencao", rotear, ROTAS)
for no in ("explicar", "escolher_questao", "corrigir_resposta", "avancar_subtopico"):
    construtor.add_edge(no, "responder")
construtor.add_edge("responder", END)

# Sem checkpointer: o servidor do `langgraph dev` fornece a persistência dele.
grafo = construtor.compile()
