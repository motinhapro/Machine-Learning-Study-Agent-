"""Modelos ORM (docs/ARCHITECTURE.md, seção 6).

Mudou um modelo? Crie a migration correspondente e confira com `alembic check`.
"""

from datetime import datetime
from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Double,
    ForeignKey,
    Identity,
    Index,
    MetaData,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

DIMENSOES_EMBEDDING = 768

# Segue os nomes padrão do Postgres.
CONVENCAO_NOMES = {
    "pk": "%(table_name)s_pkey",
    "fk": "%(table_name)s_%(column_0_name)s_fkey",
    "uq": "%(table_name)s_%(column_0_N_name)s_key",
    "ck": "%(table_name)s_%(constraint_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=CONVENCAO_NOMES)
    type_annotation_map = {
        str: Text,
        float: Double,
        datetime: DateTime(timezone=True),
    }


def _unico_adiavel(*colunas: str) -> UniqueConstraint:
    """Unicidade verificada no commit, o que permite reordenar itens."""
    return UniqueConstraint(*colunas, deferrable=True, initially="DEFERRED")


def _probabilidade(coluna: str) -> CheckConstraint:
    return CheckConstraint(f"{coluna} BETWEEN 0 AND 1", name=f"{coluna}_check")


# Conteúdo --------------------------------------------------------------------


class Modulo(Base):
    __tablename__ = "modulos"
    __table_args__ = (_unico_adiavel("ordem"),)

    id: Mapped[str] = mapped_column(primary_key=True)
    nome: Mapped[str]
    ordem: Mapped[int]

    topicos: Mapped[list["Topico"]] = relationship(
        back_populates="modulo", order_by="Topico.ordem"
    )


class Topico(Base):
    __tablename__ = "topicos"
    __table_args__ = (_unico_adiavel("modulo_id", "ordem"),)

    id: Mapped[str] = mapped_column(primary_key=True)
    modulo_id: Mapped[str] = mapped_column(ForeignKey("modulos.id"))
    nome: Mapped[str]
    ordem: Mapped[int]

    modulo: Mapped[Modulo] = relationship(back_populates="topicos")
    subtopicos: Mapped[list["Subtopico"]] = relationship(
        back_populates="topico", order_by="Subtopico.ordem"
    )


class Subtopico(Base):
    __tablename__ = "subtopicos"
    __table_args__ = (
        _unico_adiavel("topico_id", "ordem"),
        CheckConstraint("pre_requisito_id <> id", name="check"),
    )

    id: Mapped[str] = mapped_column(primary_key=True)
    topico_id: Mapped[str] = mapped_column(ForeignKey("topicos.id"))
    nome: Mapped[str]
    ordem: Mapped[int]
    pre_requisito_id: Mapped[str | None] = mapped_column(
        ForeignKey("subtopicos.id", deferrable=True, initially="DEFERRED")
    )

    topico: Mapped[Topico] = relationship(back_populates="subtopicos")


class Fonte(Base):
    __tablename__ = "fontes"

    id: Mapped[str] = mapped_column(primary_key=True)
    titulo: Mapped[str]
    autor: Mapped[str]
    licenca: Mapped[str]
    url: Mapped[str]


class Chunk(Base):
    __tablename__ = "chunks"
    __table_args__ = (
        UniqueConstraint("hash"),
        Index("chunks_subtopico_idx", "subtopico_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    subtopico_id: Mapped[str] = mapped_column(ForeignKey("subtopicos.id"))
    fonte_id: Mapped[str] = mapped_column(ForeignKey("fontes.id"))
    pagina: Mapped[int | None]
    texto: Mapped[str]
    hash: Mapped[str]
    embedding: Mapped[list[float]] = mapped_column(Vector(DIMENSOES_EMBEDDING))


class Questao(Base):
    __tablename__ = "questoes"
    __table_args__ = (
        CheckConstraint("jsonb_typeof(alternativas) = 'array'", name="alternativas_check"),
        CheckConstraint(
            "gabarito >= 0 AND gabarito < jsonb_array_length(alternativas)", name="check"
        ),
        CheckConstraint("dificuldade IN ('facil', 'media', 'dificil')", name="dificuldade_check"),
        CheckConstraint(
            "dificuldade_origem IN ('llm', 'manual', 'empirica')",
            name="dificuldade_origem_check",
        ),
        Index("questoes_subtopico_idx", "subtopico_id", "dificuldade"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    subtopico_id: Mapped[str] = mapped_column(ForeignKey("subtopicos.id"))
    enunciado: Mapped[str]
    alternativas: Mapped[list[str]] = mapped_column(JSONB)
    gabarito: Mapped[int] = mapped_column(SmallInteger)  # índice, a partir de 0
    explicacao: Mapped[str]
    dificuldade: Mapped[str]
    dificuldade_origem: Mapped[str]
    nivel_bloom: Mapped[str | None]
    justificativa_dificuldade: Mapped[str | None]
    origem: Mapped[str]


# Alunos e BKT ----------------------------------------------------------------


class Aluno(Base):
    __tablename__ = "alunos"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    nome: Mapped[str]
    subtopico_atual_id: Mapped[str | None] = mapped_column(ForeignKey("subtopicos.id"))
    criado_em: Mapped[datetime] = mapped_column(server_default=func.now())


class Tentativa(Base):
    __tablename__ = "tentativas"
    __table_args__ = (
        CheckConstraint("tempo_resposta_ms >= 0", name="tempo_resposta_ms_check"),
        Index("tentativas_aluno_idx", "aluno_id", "questao_id", "criado_em"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    aluno_id: Mapped[UUID] = mapped_column(ForeignKey("alunos.id"))
    questao_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("questoes.id"))
    acertou: Mapped[bool]
    repetida: Mapped[bool]
    tempo_resposta_ms: Mapped[int | None]
    criado_em: Mapped[datetime] = mapped_column(server_default=func.now())


class BktParametros(Base):
    __tablename__ = "bkt_parametros"
    __table_args__ = (
        _probabilidade("p_inicial"),
        _probabilidade("p_transicao"),
        _probabilidade("p_chute"),
        _probabilidade("p_deslize"),
    )

    subtopico_id: Mapped[str] = mapped_column(ForeignKey("subtopicos.id"), primary_key=True)
    p_inicial: Mapped[float]
    p_transicao: Mapped[float]
    p_chute: Mapped[float]
    p_deslize: Mapped[float]


class BktEstado(Base):
    __tablename__ = "bkt_estado"
    __table_args__ = (_probabilidade("p_dominio"),)

    aluno_id: Mapped[UUID] = mapped_column(ForeignKey("alunos.id"), primary_key=True)
    subtopico_id: Mapped[str] = mapped_column(ForeignKey("subtopicos.id"), primary_key=True)
    p_dominio: Mapped[float]
    atualizado_em: Mapped[datetime] = mapped_column(server_default=func.now())
