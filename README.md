<div align="center">

# 🎓 Agente de Estudos de Machine Learning

**Um tutor que explica com fontes reais e ajusta o ritmo ao que você já domina.**

![Status](https://img.shields.io/badge/status-em_desenvolvimento-orange)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-agente-1C3C3C?logo=langchain&logoColor=white)
![Postgres](https://img.shields.io/badge/Postgres-pgvector-4169E1?logo=postgresql&logoColor=white)

</div>

Um agente que ensina **fundamentos de Machine Learning** em português.
## Quickstart

Requer [Docker](https://docs.docker.com/get-docker/) e [uv](https://docs.astral.sh/uv/).

```bash
docker compose up -d --wait
uv sync
uv run alembic upgrade head
```

## O que ele vai fazer

- **Explicar** conceitos com RAG, citando a fonte.
- **Praticar** com questões de múltipla escolha e feedback na hora.
- **Adaptar** a dificuldade ao seu domínio, estimado com Bayesian Knowledge Tracing.

## Arquitetura

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/arquitetura-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/arquitetura-light.svg">
  <img alt="Arquitetura do agente: ingestão offline, agente LangGraph, dados no Postgres, learner e Langfuse" src="docs/arquitetura-light.svg" width="100%">
</picture>

O código decide o que é determinístico (correção, domínio, próxima questão); os modelos entram para entender a intenção e explicar o conteúdo.

## Documentação

- [Arquitetura](docs/ARCHITECTURE.md): decisões e motivos
- [Plano de ingestão](docs/PLANO_INGESTAO.md): etapas do RAG

---

## Créditos

- [Introduction to ML](https://developers.google.com/machine-learning/intro-to-ml) e [ML Crash Course](https://developers.google.com/machine-learning/crash-course), Google: texto [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), código [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)
- [Machine learning in Python with scikit-learn](https://inria.github.io/scikit-learn-mooc/), Inria: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Documentação do scikit-learn](https://scikit-learn.org/), desenvolvedores do scikit-learn: [BSD-3-Clause](https://opensource.org/license/bsd-3-clause)
- [handson-ml3](https://github.com/ageron/handson-ml3), Aurélien Géron: só referência de estrutura e código; o texto do livro não é usado
