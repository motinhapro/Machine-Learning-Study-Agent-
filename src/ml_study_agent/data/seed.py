"""Grava módulos, tópicos e subtópicos no banco a partir dos YAMLs confirmados.

Uso: uv run python -m ml_study_agent.data.seed [arquivo.yaml ...]
Sem argumentos, lê todos os data/seeds/*.yaml, exceto os *.draft.yaml.
"""

import sys
from pathlib import Path

import yaml
from sqlalchemy.orm import Session

from ml_study_agent.data.db import criar_engine
from ml_study_agent.data.repositorios.conteudo import gravar_modulo

SEEDS = Path(__file__).parent / "seeds"


def main(argumentos: list[str]) -> None:
    arquivos = [Path(a) for a in argumentos] or sorted(SEEDS.glob("*.yaml"))
    rascunhos = [a for a in arquivos if a.name.endswith(".draft.yaml")]
    if argumentos and rascunhos:
        sys.exit(f"Rascunho não vai para o banco: {rascunhos[0].name}")
    arquivos = [a for a in arquivos if a not in rascunhos]
    if not arquivos:
        sys.exit("Nenhum seed confirmado. Revise o rascunho e salve como <modulo>.yaml.")

    # Uma transação para todos os arquivos: ou grava tudo, ou nada.
    with Session(criar_engine()) as session, session.begin():
        for arquivo in arquivos:
            total = gravar_modulo(session, yaml.safe_load(arquivo.read_text(encoding="utf-8")))
            print(f"{arquivo.name}: {total} subtópicos")


if __name__ == "__main__":
    main(sys.argv[1:])
