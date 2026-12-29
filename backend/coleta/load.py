import os

import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(os.environ["DATABASE_URL"])

arquivos = {
    "votacoes": "dados/votacoes-2025.csv",
    "votos": "dados/votacoesVotos-2025.csv",
    "orientacoes": "dados/votacoesOrientacoes-2025.csv",
}

for tabela, caminho in arquivos.items():
    dados = pd.read_csv(caminho, sep=";", encoding="utf-8-sig", dtype=str)
    dados.to_sql(tabela, engine, if_exists="replace", index=False, chunksize=5000)
    print(tabela, len(dados))

from glob import glob

def ler(caminho):
    return pd.read_csv(caminho, sep=";", encoding="utf-8-sig", dtype=str)

proposicoes = ler("dados/votacoesProposicoes-2025.csv")
proposicoes.to_sql("votacoes_proposicoes", engine, if_exists="replace", index=False, chunksize=5000)
print("votacoes_proposicoes", len(proposicoes))

temas = pd.concat([ler(c) for c in glob("dados/proposicoesTemas-*.csv")])
temas.to_sql("temas", engine, if_exists="replace", index=False, chunksize=5000)
print("temas", len(temas))

autores = ler("dados/proposicoesAutores-2025.csv")
autores.to_sql("autores", engine, if_exists="replace", index=False, chunksize=5000)
print("autores", len(autores))