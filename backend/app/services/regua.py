from functools import lru_cache

import numpy as np
import pandas as pd
from sqlalchemy import text

from app.database import engine

VOTOS = text("""
    SELECT
        v.deputado_id,
        v."idVotacao" AS votacao,
        v.voto,
        v."deputado_siglaPartido" AS partido,
        v."dataHoraVoto" AS data
    FROM votos v
    JOIN votacoes vt ON vt.id = v."idVotacao"
    WHERE vt."siglaOrgao" = 'PLEN'
      AND v.voto IN ('Sim', 'Não')
""")


@lru_cache(maxsize=1)
def calcular():
    with engine.connect() as conexao:
        votos = pd.read_sql(VOTOS, conexao)

    # uma linha por deputado, uma coluna por votação: Sim = 1, Não = -1
    votos["valor"] = np.where(votos["voto"] == "Sim", 1.0, -1.0)
    matriz = votos.pivot_table(index="deputado_id", columns="votacao", values="valor")
    matriz = matriz[matriz.count(axis=1) >= 100]

    # a linha que melhor separa os deputados pelo jeito de votar
    centrada = (matriz - matriz.mean()).fillna(0).to_numpy()
    u, s, _ = np.linalg.svd(centrada, full_matrices=False)
    posicao = pd.Series(u[:, 0] * s[0], index=matriz.index)

    partido = votos.sort_values("data").groupby("deputado_id")["partido"].last()
    partido = partido.loc[posicao.index]

    # o PL fica do lado direito
    if posicao[partido == "PL"].mean() < 0:
        posicao = -posicao

    # escala de 0 (esquerda) a 10 (direita)
    posicao = 10 * (posicao - posicao.min()) / (posicao.max() - posicao.min())
    partidos = posicao.groupby(partido).median()
    return posicao, partidos


def ver(deputado_id: int) -> dict:
    posicao, partidos = calcular()
    valor = posicao.get(str(deputado_id))
    return {
        "deputado": None if valor is None else round(float(valor), 1),
        "partidos": [
            {"partido": p, "posicao": round(float(x), 1)}
            for p, x in partidos.sort_values().items()
        ],
    }