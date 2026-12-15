"""Ponto de entrada da API.

Rodar local: uvicorn app.main:app --reload
Documentação interativa: http://127.0.0.1:8000/
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import router
from app.services import ModeloService


@asynccontextmanager
async def lifespan(app: FastAPI):
    servico = ModeloService()
    try:
        servico.carregar()
    except FileNotFoundError:
        print("AVISO: models/modelo_churn.joblib não encontrado.")
    app.state.servico = servico
    yield
    servico.descarregar()


app = FastAPI(
    title="API de Previsão de Churn",
    description="Recebe dados de um cliente de telecom e prevê se ele tende a cancelar.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
)
app.include_router(router)