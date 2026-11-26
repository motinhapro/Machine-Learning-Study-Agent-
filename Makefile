# Requer GNU Make. No Windows: winget install ezwinports.make
# As receitas são comandos simples, para funcionar no cmd e no sh.

# Se o .env existir, o uv passa as variáveis dele para os comandos.
ifneq (,$(wildcard .env))
export UV_ENV_FILE := .env
endif
export LANGGRAPH_CLI_NO_ANALYTICS := 1

.DEFAULT_GOAL := help
.PHONY: help setup up down migrate seed ingest eval test studio

help:
	@echo make setup    - instala as dependencias
	@echo make up       - sobe o Postgres
	@echo make down     - para o Postgres, mantendo os dados
	@echo make migrate  - aplica as migrations
	@echo make seed     - grava modulos e subtopicos confirmados
	@echo make ingest   - baixa, extrai e gera os rascunhos de mapeamento
	@echo make eval     - roda as avaliacoes
	@echo make test     - roda os testes
	@echo make studio   - abre o agente no LangGraph Studio

setup:
	uv sync

up:
	docker compose up -d --wait

down:
	docker compose down

migrate:
	uv run alembic upgrade head

seed:
	uv run python -m ml_study_agent.data.seed

# Para na revisao humana. Sobrescreve os *.draft.yaml, nunca os confirmados.
# Chunking, embeddings e gravacao entram aqui quando existirem.
ingest:
	uv run python -m ml_study_agent.ingestion.baixar
	uv run python -m ml_study_agent.ingestion.extrair
	uv run python -m ml_study_agent.ingestion.mapear

# Falha de proposito ate existir um eval.
eval:
	@echo Evals ainda nao implementados. Ver docs/PROXIMOS_PASSOS.md, etapa 1.7.
	@exit 1

test:
	uv run pytest

studio: .env
	uv run langgraph dev

# Sem dependencias de proposito: um .env existente nunca e sobrescrito.
.env:
	uv run python -c "import shutil; shutil.copy('.env.example', '.env')"
