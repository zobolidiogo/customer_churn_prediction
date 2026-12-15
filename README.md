# API de Previsão de Churn (Telecom)

Projeto avaliativo de recuperação do Módulo 2 — Desenvolvimento de IA para Análise Preditiva (**Branch de Deploy / Produção**).

## 1. Objetivo e Resumo do Projeto

Uma empresa de internet e telefonia precisa identificar antecipadamente quais clientes apresentam risco de **cancelar o contrato (churn)** para que a equipe de retenção possa agir com campanhas preventivas.

Este sistema treina um pipeline de Machine Learning para prever esse risco e o disponibiliza em produção como uma **API RESTful com FastAPI**: ao receber os dados cadastrais e de consumo de um cliente, a API valida as informações e retorna a classificação (`cancela` ou `permanece`) junto com a probabilidade estimada.

## 2. Origem do Modelo e Decisões Técnicas

O modelo foi treinado e refinado offline (na branch `main`) a partir da base `dataset_recuperacao_telecom.csv` (7.068 registros, 21 colunas e variável alvo `cancelou`). Esta branch (`deploy`) contém exclusivamente os artefatos necessários para execução em servidor/VM.

### Resumo do Pipeline de Treinamento
1. **Análise Exploratória (EDA):** Identificação do desbalanceamento das classes (~73,5% permanecem vs. ~26,5% cancelam) e análise de correlação e comportamento por tipo de contrato e serviço.
2. **Limpeza e Tratamento:**
   - Remoção de 25 linhas duplicadas.
   - Tratamento de 11 outliers absurdos em `valor_mensal` (acima de R$ 570, marcados como nulos por erro de registro).
   - Aplicação da regra de negócio para `valor_total` nulo quando `meses_contrato == 0` (zerado, pois o cliente ainda não foi faturado).
   - Escolha da **mediana** (em vez da média) para imputação numérica devido à assimetria das distribuições.
3. **Divisão Estratificada:** Separação em **Treino (60%) / Validação (20%) / Teste (20%)** com `stratify`.
4. **Pré-processamento em Pipeline:** Uso de `ColumnTransformer` e `Pipeline` do scikit-learn (`SimpleImputer(strategy="median")` + `StandardScaler` nas numéricas e `OneHotEncoder(handle_unknown="ignore")` nas categóricas), evitando vazamento de dados (*data leakage*) e garantindo consistência na inferência da API.
5. **Treino e Validação:** Comparação entre Regressão Logística, Árvore de Decisão e Random Forest utilizando `class_weight="balanced"`.
6. **Avaliação Final e Serialização:** Validação no conjunto de teste cego e exportação do pipeline completo em `models/modelo_churn.joblib` e das métricas em `models/metricas.json`.

### Métricas do Modelo Escolhido (Random Forest)

| Conjunto | Acurácia | F1-Score | ROC-AUC |
|----------|----------|----------|---------|
| Validação | 0,7516 | 0,6285 | 0,8369 |
| Teste | 0,7509 | 0,6238 | 0,8397 |

*Baseline (sempre prever "não cancela"): 0,7346 de acurácia. No teste, o modelo atingiu 78% de recall na classe de cancelamento, priorizando identificar clientes em risco.*

## 3. Organização e Versionamento (GitFlow)

O desenvolvimento foi estruturado seguindo o fluxo **GitFlow**, isolando cada etapa em uma branch criada a partir da `develop` até o merge final na `main`, seguido pela branch enxuta de `deploy`:

- `feature/setup` e `feature/setup-modulo2`: Configuração inicial, estrutura de diretórios e dependências (`requirements.txt`).
- `feature/eda`: Análise exploratória e geração dos gráficos iniciais.
- `feature/data-prep`: Remoção de duplicados, tratamento de outliers e regras de imputação.
- `feature/pipeline-modelo`: Split treino/validação/teste, construção do `Pipeline` e comparação dos modelos.
- `feature/avaliacao-serializacao`: Avaliação final no teste, matriz de confusão, curva ROC e exportação do `.joblib`.
- `feature/api-fastapi`: Desenvolvimento modular da API REST (`schemas.py`, `services.py`, `routers.py` e `main.py`).
- `feature/readme`: Documentação final do projeto e links de entrega.
- `deploy`: Branch limpa para nuvem/VM com documentação interativa customizada na raiz (`/`) e dependências enxutas de runtime.

## 4. Tecnologias Utilizadas

| Tecnologia | Versão |
|-----------|--------|
| Python | 3.11+ |
| FastAPI | 0.115+ |
| Uvicorn / Gunicorn | 0.30+ / 22.0+ |
| Pydantic | 2.8+ |
| scikit-learn | 1.9.1 |
| pandas | 2.2+ |
| joblib | 1.4+ |

## 5. Instalação e Execução

### Execução Local (Windows PowerShell)

```powershell
# 1) Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2) Instalar as dependências de produção
python -m pip install -r requirements.txt

# 3) Iniciar o servidor da API
python -m uvicorn app.main:app --reload