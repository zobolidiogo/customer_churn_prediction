import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse

from app.schemas import ClienteEntrada, HealthSaida, PredicaoSaida
from app.services import ModeloService

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent
HTML_DOCS = BASE_DIR / "static" / "index.html"
CAMINHO_METRICAS = BASE_DIR.parent / "models" / "metricas.json"


def get_service(request: Request) -> ModeloService:
    return request.app.state.servico


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def docs_html() -> HTMLResponse:
    if not HTML_DOCS.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Arquivo app/static/index.html não encontrado.",
        )
    return HTMLResponse(content=HTML_DOCS.read_text(encoding="utf-8"))


@router.get("/health", response_model=HealthSaida, tags=["Monitoramento"])
def health_check(servico: ModeloService = Depends(get_service)) -> HealthSaida:
    return HealthSaida(
        status="ok",
        modelo_carregado=servico.esta_carregado,
    )


@router.get("/metrics", tags=["Monitoramento"])
def get_metrics() -> dict:
    if not CAMINHO_METRICAS.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Arquivo models/metricas.json não encontrado.",
        )
    return json.loads(CAMINHO_METRICAS.read_text(encoding="utf-8"))


@router.post("/predict", response_model=PredicaoSaida, tags=["Predição"])
def predict(
    cliente: ClienteEntrada,
    servico: ModeloService = Depends(get_service),
) -> PredicaoSaida:
    if not servico.esta_carregado:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Modelo não carregado na memória.",
        )

    previsao, probabilidade = servico.prever(cliente.model_dump())

    return PredicaoSaida(
        previsao=previsao,
        rotulo="cancela" if previsao == 1 else "permanece",
        probabilidade_cancelamento=round(probabilidade, 4),
    )