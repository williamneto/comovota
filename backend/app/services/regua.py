import json
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import text

from app.database import engine

ARQUIVO = Path(__file__).with_name("regua.json")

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


def calcular():
    """Roda no seu computador e grava o resultado em regua.json."""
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

    resultado = {
        "deputados": {str(d): round(float(x), 1) for d, x in posicao.items()},
        "partidos": [
            {"partido": p, "posicao": round(float(x), 1)}
            for p, x in partidos.sort_values().items()
        ],
    }
    ARQUIVO.write_text(json.dumps(resultado, ensure_ascii=False))
    print(f"Régua calculada para {len(resultado['deputados'])} deputados.")


def ver(deputado_id: int) -> dict:
    dados = json.loads(ARQUIVO.read_text())
    return {
        "deputado": dados["deputados"].get(str(deputado_id)),
        "partidos": dados["partidos"],
    }


if __name__ == "__main__":
    calcular()