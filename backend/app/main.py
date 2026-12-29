from typing import Annotated
from fastapi import FastAPI, Query
from pydantic import BaseModel

app = FastAPI()

class Parlamentar(BaseModel):
    id: int
    nome: str
    partido: str
    uf: str

FALSOS = [Parlamentar(id=1, nome="Pessoa Exemplo", partido="ABC", uf="RJ")]

@app.get("/api/parlamentares")
def buscar(nome: Annotated[str, Query(min_length=3)]) -> list[Parlamentar]:
    return [p for p in FALSOS if nome.lower() in p.nome.lower()]