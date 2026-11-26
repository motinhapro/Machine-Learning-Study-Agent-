"""Ambiente do Alembic."""

from alembic import context
from sqlalchemy.pool import NullPool

from ml_study_agent.data.db import criar_engine
from ml_study_agent.data.models import Base


def incluir(nome: str | None, tipo: str, _pais: dict) -> bool:
    # As tabelas do checkpointer do LangGraph são criadas pela própria biblioteca.
    return not (tipo == "table" and nome and nome.startswith("checkpoint"))


if context.is_offline_mode():
    raise SystemExit("Modo offline (--sql) não é suportado.")

with criar_engine(poolclass=NullPool).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, include_name=incluir)
    with context.begin_transaction():
        context.run_migrations()
