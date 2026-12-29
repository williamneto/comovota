from pydantic import BaseModel


class Deputado(BaseModel):
    id: int
    nome: str
    partido: str
    uf: str
    foto: str