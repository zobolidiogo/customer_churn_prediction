"""Ponto de entrada da API.

Rodar com:  uvicorn app.main:app --reload ou python -m uvicorn app.main:app --reload
Documentação Swagger: http://127.0.0.1:8000/docs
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
        print("AVISO: models/modelo_churn.joblib não encontrado. Rode o notebook (Fase 7).")
    app.state.servico = servico
    yield
    # Shutdown: libera o modelo da memória
    servico.descarregar()


app = FastAPI(
    title="API de Previsão de Churn",
    description="Recebe dados de um cliente de telecom e prevê se ele tende a cancelar.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)
