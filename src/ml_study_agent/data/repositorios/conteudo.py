"""Módulos, tópicos e subtópicos."""

from sqlalchemy.orm import Session

from ml_study_agent.data.models import Modulo, Subtopico, Topico


def gravar_modulo(session: Session, dados: dict) -> int:
    """Insere ou atualiza um módulo a partir do seed. Retorna o número de subtópicos."""
    modulo = dados["modulo"]
    session.merge(Modulo(id=modulo["id"], nome=modulo["nome"], ordem=modulo["ordem"]))
    total = 0
    for ordem_topico, topico in enumerate(dados["topicos"], start=1):
        session.merge(
            Topico(
                id=topico["id"], modulo_id=modulo["id"], nome=topico["nome"], ordem=ordem_topico
            )
        )
        for ordem, sub in enumerate(topico["subtopicos"], start=1):
            session.merge(
                Subtopico(
                    id=sub["id"],
                    topico_id=topico["id"],
                    nome=sub["nome"],
                    ordem=ordem,
                    pre_requisito_id=sub.get("pre_requisito"),
                )
            )
            total += 1
    return total
