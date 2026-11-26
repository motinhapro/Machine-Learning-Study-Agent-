"""Schema inicial (docs/ARCHITECTURE.md, seção 6).

Revision ID: 0001
Revises:
"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE EXTENSION IF NOT EXISTS vector;

        -- Conteúdo ------------------------------------------------------------------

        CREATE TABLE modulos (
            id     text PRIMARY KEY,
            nome   text NOT NULL,
            ordem  integer NOT NULL,
            UNIQUE (ordem) DEFERRABLE INITIALLY DEFERRED
        );

        CREATE TABLE topicos (
            id         text PRIMARY KEY,
            modulo_id  text NOT NULL REFERENCES modulos,
            nome       text NOT NULL,
            ordem      integer NOT NULL,
            UNIQUE (modulo_id, ordem) DEFERRABLE INITIALLY DEFERRED
        );

        CREATE TABLE subtopicos (
            id                text PRIMARY KEY,
            topico_id         text NOT NULL REFERENCES topicos,
            nome              text NOT NULL,
            ordem             integer NOT NULL,
            pre_requisito_id  text REFERENCES subtopicos DEFERRABLE INITIALLY DEFERRED,
            UNIQUE (topico_id, ordem) DEFERRABLE INITIALLY DEFERRED,
            CHECK (pre_requisito_id <> id)
        );

        CREATE TABLE fontes (
            id       text PRIMARY KEY,
            titulo   text NOT NULL,
            autor    text NOT NULL,
            licenca  text NOT NULL,
            url      text NOT NULL
        );

        CREATE TABLE chunks (
            id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            subtopico_id  text NOT NULL REFERENCES subtopicos,
            fonte_id      text NOT NULL REFERENCES fontes,
            pagina        integer,
            texto         text NOT NULL,
            hash          text NOT NULL UNIQUE,
            embedding     vector(768) NOT NULL
        );

        CREATE INDEX chunks_subtopico_idx ON chunks (subtopico_id);

        CREATE TABLE questoes (
            id                         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            subtopico_id               text NOT NULL REFERENCES subtopicos,
            enunciado                  text NOT NULL,
            alternativas               jsonb NOT NULL CHECK (jsonb_typeof(alternativas) = 'array'),
            gabarito                   smallint NOT NULL,  -- índice em alternativas, a partir de 0
            explicacao                 text NOT NULL,
            dificuldade                text NOT NULL CHECK (dificuldade IN ('facil', 'media', 'dificil')),
            dificuldade_origem         text NOT NULL CHECK (dificuldade_origem IN ('llm', 'manual', 'empirica')),
            nivel_bloom                text,
            justificativa_dificuldade  text,
            origem                     text NOT NULL,
            CHECK (gabarito >= 0 AND gabarito < jsonb_array_length(alternativas))
        );

        CREATE INDEX questoes_subtopico_idx ON questoes (subtopico_id, dificuldade);

        -- Alunos e BKT --------------------------------------------------------------

        CREATE TABLE alunos (
            id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            nome                text NOT NULL,
            subtopico_atual_id  text REFERENCES subtopicos,
            criado_em           timestamptz NOT NULL DEFAULT now()
        );

        CREATE TABLE tentativas (
            id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            aluno_id           uuid NOT NULL REFERENCES alunos,
            questao_id         bigint NOT NULL REFERENCES questoes,
            acertou            boolean NOT NULL,
            repetida           boolean NOT NULL,
            tempo_resposta_ms  integer CHECK (tempo_resposta_ms >= 0),
            criado_em          timestamptz NOT NULL DEFAULT now()
        );

        CREATE INDEX tentativas_aluno_idx ON tentativas (aluno_id, questao_id, criado_em);

        CREATE TABLE bkt_parametros (
            subtopico_id  text PRIMARY KEY REFERENCES subtopicos,
            p_inicial     double precision NOT NULL CHECK (p_inicial BETWEEN 0 AND 1),
            p_transicao   double precision NOT NULL CHECK (p_transicao BETWEEN 0 AND 1),
            p_chute       double precision NOT NULL CHECK (p_chute BETWEEN 0 AND 1),
            p_deslize     double precision NOT NULL CHECK (p_deslize BETWEEN 0 AND 1)
        );

        CREATE TABLE bkt_estado (
            aluno_id       uuid NOT NULL REFERENCES alunos,
            subtopico_id   text NOT NULL REFERENCES subtopicos,
            p_dominio      double precision NOT NULL CHECK (p_dominio BETWEEN 0 AND 1),
            atualizado_em  timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (aluno_id, subtopico_id)
        );
        """
    )


def downgrade() -> None:
    # A extensão vector é mantida: outros objetos do banco podem usá-la.
    op.execute(
        """
        DROP TABLE bkt_estado, bkt_parametros, tentativas, alunos,
                   questoes, chunks, fontes, subtopicos, topicos, modulos;
        """
    )
