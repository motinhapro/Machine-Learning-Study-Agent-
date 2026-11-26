"""Conexão com o banco, compartilhada pela aplicação, pelo seed e pelas migrations."""

import os

from sqlalchemy import Engine, create_engine

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg://estudos:estudos@127.0.0.1:5432/estudos"
)


def criar_engine(**opcoes) -> Engine:
    return create_engine(DATABASE_URL, **opcoes)
