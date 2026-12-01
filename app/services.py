"""Camada de serviço: carrega o modelo serializado e faz a inferência.

Esta camada não conhece HTTP nem FastAPI. Assim a regra de negócio
(prever) fica separada das rotas.
"""
from pathlib import Path

import joblib
import pandas as pd

CAMINHO_MODELO = Path(__file__).resolve().parent.parent / "models" / "modelo_churn.joblib"
LIMIAR = 0.5


class ModeloService:
    def __init__(self, caminho: Path = CAMINHO_MODELO):
        self.caminho = caminho
        self._modelo = None

    @property
    def esta_carregado(self) -> bool:
        return self._modelo is not None

    def carregar(self) -> None:
        self._modelo = joblib.load(self.caminho)

    def descarregar(self) -> None:
        self._modelo = None

    def prever(self, dados: dict) -> tuple[int, float]:
        if not self.esta_carregado:
            raise RuntimeError("Modelo não carregado")
        entrada = pd.DataFrame([dados])
        probabilidade = float(self._modelo.predict_proba(entrada)[0, 1])
        previsao = int(probabilidade >= LIMIAR)
        return previsao, probabilidade
