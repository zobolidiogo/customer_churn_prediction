# API de Previsão de Churn (Telecom)

Projeto avaliativo de recuperação do Módulo 2 — Desenvolvimento de IA para Análise Preditiva.

## 1. Objetivo e Resumo do Projeto

Uma empresa de internet e telefonia precisa identificar antecipadamente quais clientes apresentam risco de **cancelar o contrato (churn)** para que a equipe de retenção possa agir com campanhas preventivas.

Este sistema treina um pipeline de Machine Learning para prever esse risco e o disponibiliza em produção como uma **API RESTful com FastAPI**: ao receber os dados cadastrais e de consumo de um cliente, a API valida as informações e retorna a classificação (`cancela` ou `permanece`) junto com a probabilidade estimada.

## 2. Origem do Modelo e Decisões Técnicas

O modelo foi reaproveitado e refinado a partir do projeto de **Análise de Churn do Módulo 1** (utilizando a base `data/dataset_recuperacao_telecom.csv`, com 7.068 registros, 21 colunas e variável alvo `cancelou`).

### Pipeline Offline (`notebooks/churn.ipynb`)
1. **Análise Exploratória (EDA):** Identificação do desbalanceamento das classes (~73,5% permanecem vs. ~26,5% cancelam) e análise de correlação e comportamento por tipo de contrato e serviço.
2. **Limpeza e Tratamento:**
   - Remoção de 25 linhas duplicadas.
   - Tratamento de 11 outliers absurdos em `valor_mensal` (acima de R$ 570, marcados como nulos por erro de registro).
   - Aplicação da regra de negócio para `valor_total` nulo quando `meses_contrato == 0` (zerado, pois o cliente ainda não foi faturado).
   - Escolha da **mediana** (em vez da média) para imputação numérica devido à assimetria das distribuições.
3. **Divisão Estratificada:** Separação em **Treino (60%) / Validação (20%) / Teste (20%)** com `stratify`, evitando escolher o modelo olhando para o conjunto de teste.
4. **Pré-processamento em Pipeline:** Uso de `ColumnTransformer` e `Pipeline` do scikit-learn (`SimpleImputer(strategy="median")` + `StandardScaler` nas numéricas e `OneHotEncoder(handle_unknown="ignore")` nas categóricas). Isso evita vazamento de dados (*data leakage*) e garante que a API aplique exatamente as mesmas transformações.
5. **Treino e Validação:** Comparação entre Regressão Logística, Árvore de Decisão e Random Forest utilizando `class_weight="balanced"` para lidar com o desbalanceamento sem gerar dados sintéticos.
6. **Avaliação Final e Serialização:** Validação no conjunto de teste cego e exportação do pipeline completo em `models/modelo_churn.joblib` e das métricas em `models/metricas.json`.

### Métricas do Modelo Escolhido (Random Forest)

| Conjunto | Acurácia | F1-Score | ROC-AUC |
|----------|----------|----------|---------|
| Validação | 0,7516 | 0,6285 | 0,8369 |
| Teste | 0,7509 | 0,6238 | 0,8397 |

*Baseline (sempre prever "não cancela"): 0,7346 de acurácia. No teste, o modelo atingiu 78% de recall na classe de cancelamento, priorizando identificar clientes em risco.*

## 3. Organização e Versionamento (GitFlow)

O desenvolvimento foi estruturado seguindo o fluxo **GitFlow**, isolando cada etapa em uma branch criada a partir da `develop` (mantidas no repositório após os Pull Requests) até o merge final na `main`:

- `feature/setup` e `feature/setup-modulo2`: Configuração inicial, estrutura de diretórios e dependências (`requirements.txt`).
- `feature/eda`: Análise exploratória e geração dos gráficos iniciais.
- `feature/data-prep`: Remoção de duplicados, tratamento de outliers e regras de imputação.
- `feature/pipeline-modelo`: Split treino/validação/teste, construção do `Pipeline` e comparação dos modelos.
- `feature/avaliacao-serializacao`: Avaliação final no teste, matriz de confusão, curva ROC e exportação do `.joblib`.
- `feature/api-fastapi`: Desenvolvimento modular da API REST (`schemas.py`, `services.py`, `routers.py` e `main.py`).
- `feature/readme`: Documentação final do projeto e links de entrega.

## 4. Tecnologias Utilizadas

| Tecnologia | Versão mínima |
|-----------|---------------|
| Python | 3.11+ |
| FastAPI | 0.110 |
| Uvicorn | 0.29 |
| Pydantic | 2.6 |
| scikit-learn | 1.4 |
| pandas | 2.2 |
| numpy | 1.26 |
| joblib | 1.3 |
| matplotlib / seaborn | 3.8 / 0.13 |

## 5. Instalação e Execução

No PowerShell (Windows), dentro da pasta raiz do projeto:

```powershell
# 1) Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2) Instalar as dependências
python -m pip install -r requirements.txt

# 3) (Opcional) Gerar o artefato do modelo:
#    Abra notebooks/churn.ipynb e clique em "Run All" para gerar models/modelo_churn.joblib

# 4) Iniciar o servidor da API
python -m uvicorn app.main:app --reload
```

A API estará disponível em `http://127.0.0.1:8000` e a documentação interativa em `http://127.0.0.1:8000/docs`.

### Arquitetura Modular da Aplicação

```text
customer_churn_prediction/
├── app/
│   ├── main.py        # Ponto de entrada da API e ciclo de vida (lifespan carrega o modelo 1x na RAM)
│   ├── routers.py     # Endpoints REST (/health e /predict) via APIRouter
│   ├── schemas.py     # Contratos Pydantic de entrada e saída com validações (Field e Literal)
│   └── services.py    # Camada de serviço desacoplada de HTTP (carrega o .joblib e faz a inferência)
├── data/              # Base de dados (dataset_recuperacao_telecom.csv)
├── images/graficos/   # Gráficos gerados pela análise e avaliação
├── models/            # Pipeline serializado (modelo_churn.joblib) e métricas (metricas.json)
├── notebooks/
│   └── churn.ipynb    # Pipeline completo de Ciência de Dados
├── requirements.txt
└── README.md
```

## 6. Documentação da API

Acesse o Swagger UI pelo navegador: **http://127.0.0.1:8000/docs**

### `GET /health`
Verifica a saúde operacional do serviço e confirma se o modelo está carregado na memória RAM.

Resposta (`200 OK`):
```json
{
  "status": "ok",
  "modelo_carregado": true
}
```

### `POST /predict`
Recebe os dados de um cliente, valida os tipos/faixas via Pydantic e retorna a previsão de churn.

Exemplo de Payload:
```json
{
  "genero": "Female",
  "idoso": 0,
  "tem_parceiro": "Yes",
  "tem_dependentes": "No",
  "meses_contrato": 2,
  "servico_telefone": "Yes",
  "linhas_multiplas": "No",
  "servico_internet": "Fiber optic",
  "seguranca_online": "No",
  "backup_online": "No",
  "protecao_dispositivo": "No",
  "suporte_tecnico": "No",
  "streaming_tv": "No",
  "streaming_filmes": "No",
  "tipo_contrato": "Month-to-month",
  "fatura_digital": "Yes",
  "metodo_pagamento": "Electronic check",
  "valor_mensal": 70.35,
  "valor_total": 140.7
}
```

Resposta (`200 OK`):
```json
{
  "previsao": 1,
  "rotulo": "cancela",
  "probabilidade_cancelamento": 0.8209
}
```

*Dados inválidos (ex.: texto em campo numérico, valores fora do intervalo permitido ou categoria inexistente) são interceptados automaticamente pelo Pydantic e retornam erro HTTP `422 Unprocessable Entity`.*

## 7. Melhorias Futuras

- Otimização de hiperparâmetros com `GridSearchCV` ou `RandomizedSearchCV`.
- Calibração do limiar de decisão (*threshold*) de acordo com o custo financeiro de retenção vs. perda do cliente.
- Implementação de testes automatizados de unidade e integração para os endpoints utilizando `pytest`.

## 8. Links das Evidências

- **Vídeo de Apresentação (Google Drive):** [https://drive.google.com/file/d/1Z-U0S6z8RSR7RNWBfZecRqANVIwEgI1W/view?usp=sharing](https://drive.google.com/file/d/1Z-U0S6z8RSR7RNWBfZecRqANVIwEgI1W/view?usp=sharing)