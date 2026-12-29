backend/
├── app/                  # a API
│   ├── __init__.py
│   ├── main.py           # cria o app e registra as rotas
│   ├── database.py       # conexão com o Postgres
│   ├── schemas.py        # formato das respostas (Pydantic)
│   ├── routers/
│   │   └── deputados.py  # os endpoints
│   └── services/
│       └── alinhamento.py  # as contas
├── coleta/
│   └── load.py           # baixa e carrega o banco
├── dados/
├── .env                  # senha do banco (fora do git)
└── requirements.txt

Rota	Devolve
GET /api/deputados?nome=	busca
GET /api/deputados/{id}	perfil
GET /api/deputados/{id}/alinhamento	governo e partido
GET /api/deputados/{id}/votos?tema=	histórico