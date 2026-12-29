from sqlalchemy import text

from app.database import engine

VOTOS = text("""
    SELECT
        v."idVotacao" AS votacao_id,
        v."dataHoraVoto" AS data,
        v.voto,
        vt.descricao,
        string_agg(DISTINCT p.proposicao_titulo, '; ') AS proposicao,
        string_agg(DISTINCT p.proposicao_ementa, ' | ') AS ementa,
        array_remove(array_agg(DISTINCT t.tema), NULL) AS temas
    FROM votos v
    JOIN votacoes vt ON vt.id = v."idVotacao"
    LEFT JOIN votacoes_proposicoes p ON p."idVotacao" = v."idVotacao"
    LEFT JOIN temas t
           ON split_part(t."uriProposicao", '/proposicoes/', 2) = p.proposicao_id
    WHERE v.deputado_id = :id
      AND vt."siglaOrgao" = 'PLEN'
    GROUP BY v."idVotacao", v."dataHoraVoto", v.voto, vt.descricao
    HAVING CAST(:tema AS text) IS NULL
        OR bool_or(t.tema ILIKE :tema)
    ORDER BY v."dataHoraVoto" DESC
""")


def listar(deputado_id: int, tema: str | None = None) -> list[dict]:
    parametros = {"id": str(deputado_id), "tema": f"%{tema}%" if tema else None}
    with engine.connect() as conexao:
        linhas = conexao.execute(VOTOS, parametros).mappings()
        return [dict(linha) for linha in linhas]