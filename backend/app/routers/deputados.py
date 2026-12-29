from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import text

from app.database import engine
from app.schemas import Deputado
from app.services import alinhamento
from app.services import alinhamento, votos
from app.services import alinhamento, ranking, votos
from fastapi import APIRouter, HTTPException, Query
from app.services import alinhamento, ranking, regua, votos

router = APIRouter(prefix="/api/deputados")

BUSCA = text("""
    SELECT DISTINCT ON (deputado_id)
        deputado_id AS id,
        deputado_nome AS nome,
        "deputado_siglaPartido" AS partido,
        "deputado_siglaUf" AS uf,
        "deputado_urlFoto" AS foto
    FROM votos
    WHERE deputado_nome ILIKE :nome
    ORDER BY deputado_id, "dataHoraVoto" DESC
""")


@router.get("")
def buscar(nome: Annotated[str, Query(min_length=3)]) -> list[Deputado]:
    with engine.connect() as conexao:
        linhas = conexao.execute(BUSCA, {"nome": f"%{nome}%"}).mappings()
        return [dict(linha) for linha in linhas]

@router.get("/{deputado_id}/alinhamento")
def ver_alinhamento(deputado_id: int):
    return {
        "governo": alinhamento.governo(deputado_id),
        "partidos": alinhamento.partidos(deputado_id),
    }

@router.get("/{deputado_id}/votos")
def ver_votos(deputado_id: int, tema: str | None = None):
    return votos.listar(deputado_id, tema)

@router.get("/{deputado_id}/temas")
def ver_temas(deputado_id: int):
    return ranking.top_temas(deputado_id)

PERFIL = text("""
    SELECT
        deputado_id AS id,
        deputado_nome AS nome,
        "deputado_siglaPartido" AS partido,
        "deputado_siglaUf" AS uf,
        "deputado_urlFoto" AS foto
    FROM votos
    WHERE deputado_id = :id
    ORDER BY "dataHoraVoto" DESC
    LIMIT 1
""")


@router.get("/{deputado_id}")
def ver_perfil(deputado_id: int) -> Deputado:
    with engine.connect() as conexao:
        linha = conexao.execute(PERFIL, {"id": str(deputado_id)}).mappings().first()
    if linha is None:
        raise HTTPException(status_code=404, detail="Deputado não encontrado")
    return dict(linha)

@router.get("/{deputado_id}/regua")
def ver_regua(deputado_id: int):
    return regua.ver(deputado_id)