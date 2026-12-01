"""Contratos de dados da API (Pydantic).

modelos de entrada e de saída. o Pydantic valida o JSON
automaticamente e,,  se vier texto em campo numérico, valor fora da faixa ou
categoria inexistente, o FastAPI responde 422 antes de chamar o modelo .
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SimNao = Literal["Yes", "No"]
SimNaoSemInternet = Literal["Yes", "No", "No internet service"]


class ClienteEntrada(BaseModel):
    """Dados de um cliente (as mesmas colunas usadas no treino do modelo)."""

    genero: Literal["Male", "Female"] = Field(description="Gênero do cliente")
    idoso: int = Field(ge=0, le=1, description="1 se o cliente é idoso, 0 caso contrário")
    tem_parceiro: SimNao = Field(description="Cliente tem parceiro(a)")
    tem_dependentes: SimNao = Field(description="Cliente tem dependentes")
    meses_contrato: float = Field(ge=0, le=120, description="Meses de permanência do cliente")
    servico_telefone: SimNao = Field(description="Cliente contratou telefone")
    linhas_multiplas: Literal["Yes", "No", "No phone service"] = Field(
        description="Cliente tem múltiplas linhas")
    servico_internet: Literal["DSL", "Fiber optic", "No"] = Field(description="Tipo de internet")
    seguranca_online: SimNaoSemInternet = Field(description="Segurança online")
    backup_online: SimNaoSemInternet = Field(description="Backup online")
    protecao_dispositivo: SimNaoSemInternet = Field(description="Proteção de dispositivo")
    suporte_tecnico: SimNaoSemInternet = Field(description="Suporte técnico")
    streaming_tv: SimNaoSemInternet = Field(description="Streaming de TV")
    streaming_filmes: SimNaoSemInternet = Field(description="Streaming de filmes")
    tipo_contrato: Literal["Month-to-month", "One year", "Two year"] = Field(
        description="Tipo de contrato")
    fatura_digital: SimNao = Field(description="Fatura digital")
    metodo_pagamento: Literal[
        "Electronic check", "Mailed check",
        "Bank transfer (automatic)", "Credit card (automatic)",
    ] = Field(description="Método de pagamento")
    valor_mensal: float = Field(gt=0, le=500, description="Valor da mensalidade (R$)")
    valor_total: float = Field(ge=0, le=20000, description="Valor total já pago (R$)")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "genero": "Female", "idoso": 0, "tem_parceiro": "Yes", "tem_dependentes": "No",
            "meses_contrato": 2, "servico_telefone": "Yes", "linhas_multiplas": "No",
            "servico_internet": "Fiber optic", "seguranca_online": "No", "backup_online": "No",
            "protecao_dispositivo": "No", "suporte_tecnico": "No", "streaming_tv": "No",
            "streaming_filmes": "No", "tipo_contrato": "Month-to-month", "fatura_digital": "Yes",
            "metodo_pagamento": "Electronic check", "valor_mensal": 70.35, "valor_total": 140.7,
        }
    })


class PredicaoSaida(BaseModel):
    """Resposta do endpoint /predict."""

    previsao: int = Field(ge=0, le=1, description="1 = tende a cancelar, 0 = tende a permanecer")
    rotulo: Literal["cancela", "permanece"] = Field(description="Previsão em texto")
    probabilidade_cancelamento: float = Field(
        ge=0, le=1, description="Probabilidade estimada de o cliente cancelar")


class HealthSaida(BaseModel):
    """Resposta do endpoint /health."""

    status: str = Field(description="Estado do serviço")
    modelo_carregado: bool = Field(description="True se o modelo está na memória RAM")
