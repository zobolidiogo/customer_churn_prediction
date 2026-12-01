from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.schemas import ClienteEntrada, HealthSaida, PredicaoSaida
from app.services import ModeloService

router = APIRouter()


def get_service(request: Request) -> ModeloService:
    # Recupera o serviço que foi iniciado no lifespan do main.py
    return request.app.state.servico


@router.get("/health", response_model=HealthSaida, tags=["Monitoramento"])
def health_check(servico: ModeloService = Depends(get_service)) -> HealthSaida:
    return HealthSaida(
        status="ok",
        modelo_carregado=servico.esta_carregado,
    )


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