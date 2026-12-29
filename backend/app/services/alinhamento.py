from sqlalchemy import text

from app.database import engine

GOVERNO = text("""
    SELECT
        COUNT(*) FILTER (WHERE v.voto = o.orientacao) AS iguais,
        COUNT(*) AS total
    FROM votos v
    JOIN votacoes vt ON vt.id = v."idVotacao"
    JOIN orientacoes o ON o."idVotacao" = v."idVotacao"
    WHERE v.deputado_id = :id
      AND vt."siglaOrgao" = 'PLEN'
      AND o."siglaBancada" = 'Governo'
      AND v.voto IN ('Sim', 'Não')
      AND o.orientacao IN ('Sim', 'Não')
""")


def governo(deputado_id: int) -> dict:
    with engine.connect() as conexao:
        linha = conexao.execute(GOVERNO, {"id": str(deputado_id)}).mappings().one()
        return dict(linha)

PARTIDOS = text("""
    WITH meus AS (
        SELECT v."idVotacao", v.voto
        FROM votos v
        JOIN votacoes vt ON vt.id = v."idVotacao"
        WHERE v.deputado_id = :id
          AND vt."siglaOrgao" = 'PLEN'
          AND v.voto IN ('Sim', 'Não')
    ),
    placar AS (
        SELECT
            o."deputado_siglaPartido" AS partido,
            m.voto,
            COUNT(*) FILTER (WHERE o.voto = 'Sim') AS sim,
            COUNT(*) FILTER (WHERE o.voto = 'Não') AS nao
        FROM meus m
        JOIN votos o ON o."idVotacao" = m."idVotacao"
                    AND o.deputado_id <> :id
        GROUP BY m."idVotacao", m.voto, o."deputado_siglaPartido"
    ),
    comparacao AS (
        SELECT
            partido,
            (voto = 'Sim' AND sim > nao) OR (voto = 'Não' AND nao > sim) AS igual
        FROM placar
        WHERE sim <> nao
    )
    SELECT
        partido,
        COUNT(*) FILTER (WHERE igual) AS iguais,
        COUNT(*) AS total,
        ROUND(100.0 * COUNT(*) FILTER (WHERE igual) / COUNT(*))::int AS percentual
    FROM comparacao
    GROUP BY partido
    ORDER BY percentual DESC
""")


def partidos(deputado_id: int) -> list[dict]:
    with engine.connect() as conexao:
        linhas = conexao.execute(PARTIDOS, {"id": str(deputado_id)}).mappings()
        return [dict(linha) for linha in linhas]