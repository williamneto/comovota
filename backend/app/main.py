from fastapi import FastAPI

from app.routers import deputados

app = FastAPI()
app.include_router(deputados.router)