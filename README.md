# Datathon — Fase 5 (Advanced Generative AI Deployment)

**Copilot de Suporte**: triagem de chamados com modelo clássico, detecção de drift e uma API `/chat` com RAG sobre o manual do roteador Aurora AX1, com guardrails.

Dupla: André Abreu e Elizandra Monteiro.

Prazo: **29/01/2027, 23h59**.

## O que a API faz

- `POST /predict` classifica o chamado em `technical`, `billing` ou `general`.
- `POST /chat` bloqueia prompt inseguro, classifica o chamado e, se for técnico, responde só com base no PDF.
- O texto do chamado precisa ter de 1 a 1000 caracteres.
- E-mail, CPF, telefone, cartão e IP são mascarados antes da chamada ao LLM.
- O log registra a categoria e o tamanho do texto mascarado. O texto do chamado não entra no log.

## Métricas do classificador

Treino no dataset público `Tobi-Bueck/customer-support-tickets`, revisão `ddf1c81a5475992c4fa6752bf1e8b4e31f07bbeb`, só tickets em inglês e nas filas mapeadas para as três classes. Licença CC-BY-NC-4.0, uso acadêmico.

| Modelo | Acurácia | F1 macro |
|---|---|---|
| LinearSVC | 0.826 | 0.803 |
| LogisticRegression | 0.762 | 0.737 |

O modelo salvo é o LinearSVC. As duas runs ficam no experimento `triage` do MLflow local.

## Como rodar

```bash
uv sync --dev
cp .env.example .env
PYTHONPATH=src uv run python scripts/make_manual.py
PYTHONPATH=src uv run python scripts/train.py
PYTHONPATH=src uv run python scripts/drift_report.py
PYTHONPATH=src uv run uvicorn copilot.asgi:app --reload --port 8000
```

Preencha no `.env` o endpoint e os deployments do Azure OpenAI, ou `LLM_PROVIDER=openai` com `OPENAI_API_KEY`. Sem essa configuração, `/predict` responde e `/chat` devolve 503 nos chamados técnicos.

MLflow:

```bash
uv run mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
```

Relatório de drift: `reports/drift_report.html`. O script degrada os textos de referência (gíria, erro de digitação e corte) e o Evidently compara `chars`, `words`, `oov_ratio` e `category`.

## Docker

O build copia `models/triage.joblib` e o PDF. Rode o treino antes.

```bash
docker build -t copilot .
docker run --env-file .env -p 8000:8000 copilot
```

## Nuvem

Desenho de referência na Azure:

- A API sobe em Azure Container Apps, com autoscale pela quantidade de requisições.
- A chave do Azure OpenAI fica no Key Vault. O container recebe a identidade gerenciada, sem chave na imagem.
- O índice do manual pode sair da memória e ir para o Azure AI Search quando houver mais de um manual.
- Logs de categoria, latência e bloqueio de guardrail vão para o Azure Monitor. O texto do chamado fica de fora.
- O recurso do Azure OpenAI fica numa região definida pela dupla, e o README da entrega registra essa região quando o deployment existir.

## LGPD

- Finalidade: triagem do chamado e resposta técnica com base no manual.
- Minimização: o classificador usa só o texto. Nome, documento e contato não são campos da API.
- Mascaramento: e-mail, CPF, telefone, cartão e IP são trocados por marcadores antes do LLM.
- Log: não grava o texto do chamado.
- Retenção: o protótipo não persiste chamados. Em produção, a retenção seria o prazo do atendimento e depois o descarte.
- Limite: o mascaramento é regex. Nome próprio e endereço sem padrão fixo podem passar.
- Transferência: se o deployment do Azure OpenAI ficar fora do Brasil, o texto mascarado sai do país. A base legal e o aviso ao titular precisam cobrir essa transferência.

## Entregáveis

- [x] Código-fonte: treino, API, RAG e script de drift
- [x] Relatório Evidently em `reports/drift_report.html`
- [x] `Dockerfile` e `requirements.txt`
- [x] README com nuvem e LGPD
- [x] Vídeo de 5 minutos

## Vídeo STAR

O vídeo (até 5 minutos) mostra o Copilot de Suporte: Swagger com `/predict` e `/chat`, o bloqueio do guardrail, o painel do MLflow e o relatório de drift do Evidently.

Link: https://youtu.be/644xqftOnwU

## Critérios

| Critério | Peso |
|---|---|
| RAG e Guardrails | 30% |
| Modelagem e Tracking | 20% |
| Observabilidade e Validação | 20% |
| Nuvem e Governança | 15% |
| Engenharia e Apresentação | 15% |
