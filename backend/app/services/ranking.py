from sqlalchemy import text

from app.database import engine

TOP_TEMAS = text("""
    SELECT
        t.tema,
        COUNT(DISTINCT a."uriProposicao") AS projetos
    FROM autores a
    JOIN temas t ON t."uriProposicao" = a."uriProposicao"
    WHERE a."idDeputadoAutor" = :id
      AND a.proponente = '1'
      AND t."siglaTipo" IN ('PL', 'PLP', 'PEC')
    GROUP BY t.tema
    ORDER BY projetos DESC, t.tema
    LIMIT 5
""")


def top_temas(deputado_id: int) -> list[dict]:
    with engine.connect() as conexao:
        linhas = conexao.execute(TOP_TEMAS, {"id": str(deputado_id)}).mappings()
        return [dict(linha) for linha in linhas]